from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.day_session import DaySession
from app.models.stock_entry import StockEntry
from app.models.day_collection import DayCollection
from app.models.expense import Expense
from app.models.reconciliation import Reconciliation
from datetime import date, datetime

recon_bp = Blueprint('recon', __name__)

def get_recon_data(session):
    entries        = StockEntry.query.filter_by(session_id=session.id).all()
    expected_sales = sum(e.total_amount or 0 for e in entries)
    collection     = DayCollection.query.filter_by(session_id=session.id).first()
    total_banked   = collection.total_banked if collection else 0.0
    total_credit   = collection.credit       if collection else 0.0
    cash           = collection.cash         if collection else 0.0
    mpesa          = collection.mpesa        if collection else 0.0
    pdq            = collection.pdq          if collection else 0.0
    expenses       = Expense.query.filter_by(session_id=session.id).all()
    bar_expenses   = [e for e in expenses if e.department == 'bar']
    kit_expenses   = [e for e in expenses if e.department == 'kitchen']
    total_expenses = sum(e.amount for e in expenses)
    bar_total      = sum(e.amount for e in bar_expenses)
    kit_total      = sum(e.amount for e in kit_expenses)
    net_variance   = total_banked - expected_sales - total_expenses
    return dict(
        expected_sales = expected_sales,
        total_banked   = total_banked,
        total_credit   = total_credit,
        cash           = cash,
        mpesa          = mpesa,
        pdq            = pdq,
        total_expenses = total_expenses,
        bar_total      = bar_total,
        kit_total      = kit_total,
        bar_expenses   = bar_expenses,
        kit_expenses   = kit_expenses,
        net_variance   = net_variance,
        expenses       = expenses,
        collection     = collection,
        entries        = entries,
    )

@recon_bp.route('/reconciliation', methods=['GET', 'POST'])
@login_required
def index():
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()
    if not session:
        flash('No active session for today. Please start the day first.', 'warning')
        return render_template('reconciliation/index.html',
            session=None, today=today, recon=None,
            expected_sales=0, total_banked=0, total_expenses=0,
            total_credit=0, net_variance=0, cash=0, mpesa=0, pdq=0,
            bar_total=0, kit_total=0, bar_expenses=[], kit_expenses=[],
            expenses=[], collection=None, entries=[])

    data  = get_recon_data(session)
    recon = Reconciliation.query.filter_by(session_id=session.id).first()
    if not recon:
        recon = Reconciliation(
            session_id     = session.id,
            expected_sales = data['expected_sales'],
            total_banked   = data['total_banked'],
            total_expenses = data['total_expenses'],
            total_credit   = data['total_credit'],
            net_variance   = data['net_variance'],
        )
        db.session.add(recon)
        db.session.commit()
    else:
        recon.expected_sales = data['expected_sales']
        recon.total_banked   = data['total_banked']
        recon.total_expenses = data['total_expenses']
        recon.total_credit   = data['total_credit']
        recon.net_variance   = data['net_variance']
        db.session.commit()

    if request.method == 'POST' and current_user.is_admin:
        if request.form.get('action') == 'approve':
            recon.is_approved = True
            recon.approved_by = current_user.id
            recon.approved_at = datetime.utcnow()
            recon.notes       = request.form.get('notes', '').strip()
            session.is_closed = True
            session.closed_at = datetime.utcnow()
            session.closed_by = current_user.id
            db.session.commit()
            flash('Day approved and locked.', 'success')
            return redirect(url_for('recon.report', session_id=session.id))

    return render_template('reconciliation/index.html',
        session=session, today=today, recon=recon, **data)

@recon_bp.route('/reconciliation/report/<int:session_id>')
@login_required
def report(session_id):
    session = DaySession.query.get_or_404(session_id)
    recon   = Reconciliation.query.filter_by(session_id=session_id).first_or_404()
    data    = get_recon_data(session)
    from app.models.department import Department
    from app.models.product import Product
    depts          = Department.query.all()
    dept_breakdown = []
    for dept in depts:
        dept_products = [p.id for p in Product.query.filter_by(department_id=dept.id).all()]
        dept_entries  = [e for e in data['entries'] if e.product_id in dept_products]
        dept_total    = sum(e.total_amount or 0 for e in dept_entries)
        if dept_total > 0:
            dept_breakdown.append({'name': dept.name, 'total': dept_total})
    return render_template('reconciliation/report.html',
        session=session, recon=recon, dept_breakdown=dept_breakdown, **data)