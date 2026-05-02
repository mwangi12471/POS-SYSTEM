from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date, datetime
from app import db
from app.models.day_session import DaySession
from app.models.credit_sale import CreditSale

credits = Blueprint('credits', __name__)

@credits.route('/credits')
@login_required
def index():
    today        = date.today()
    session      = DaySession.query.filter_by(date=today).first()
    unpaid       = CreditSale.query.filter_by(is_paid=False).order_by(CreditSale.created_at.desc()).all()
    paid_today   = CreditSale.query.filter(
                        CreditSale.is_paid == True,
                        CreditSale.paid_at >= datetime.combine(today, datetime.min.time())
                   ).all()
    return render_template('credits/index.html',
        session=session,
        unpaid=unpaid,
        paid_today=paid_today,
        today=today
    )

@credits.route('/credits/add', methods=['POST'])
@login_required
def add():
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()
    if not session:
        flash('No active session for today.', 'danger')
        return redirect(url_for('credits.index'))

    name        = request.form.get('customer_name', '').strip()
    amount      = float(request.form.get('amount', 0) or 0)
    description = request.form.get('description', '').strip()

    if not name or amount <= 0:
        flash('Customer name and amount are required.', 'danger')
        return redirect(url_for('credits.index'))

    credit = CreditSale(
        session_id    = session.id,
        customer_name = name,
        amount        = amount,
        description   = description,
        created_by    = current_user.id
    )
    db.session.add(credit)
    db.session.commit()
    flash('Credit sale recorded for {}.'.format(name), 'success')
    return redirect(url_for('credits.index'))

@credits.route('/credits/pay/<int:id>', methods=['POST'])
@login_required
def mark_paid(id):
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()
    credit  = CreditSale.query.get_or_404(id)
    credit.is_paid        = True
    credit.paid_at        = datetime.utcnow()
    credit.paid_session_id= session.id if session else None
    db.session.commit()
    flash('{} marked as paid.'.format(credit.customer_name), 'success')
    return redirect(url_for('credits.index'))

@credits.route('/credits/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    credit = CreditSale.query.get_or_404(id)
    db.session.delete(credit)
    db.session.commit()
    flash('Credit record deleted.', 'warning')
    return redirect(url_for('credits.index'))