from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from app import db
from app.models.day_session import DaySession
from app.models.day_collection import DayCollection
from app.models.stock_entry import StockEntry
from app.models.credit_sale import CreditSale

collections = Blueprint('collections', __name__)

@collections.route('/collections', methods=['GET', 'POST'])
@login_required
def index():
    today      = date.today()
    session    = DaySession.query.filter_by(date=today).first()
    collection = DayCollection.query.filter_by(session_id=session.id).first() if session else None

    # Calculate expected from stock entries
    expected = 0.0
    if session:
        entries  = StockEntry.query.filter_by(session_id=session.id).all()
        expected = sum(e.total_amount or 0 for e in entries)

    if request.method == 'POST':
        if not session:
            flash('No active session for today.', 'danger')
            return redirect(url_for('collections.index'))

        cash  = float(request.form.get('cash', 0) or 0)
        mpesa = float(request.form.get('mpesa', 0) or 0)
        pdq   = float(request.form.get('pdq', 0) or 0)
        notes = request.form.get('notes', '').strip()

        # credit = sum of unpaid credit sales for today
        credit_total = sum(
            c.amount for c in CreditSale.query.filter_by(session_id=session.id, is_paid=False).all()
        )

        if not collection:
            collection = DayCollection(session_id=session.id)
            db.session.add(collection)

        collection.cash     = cash
        collection.mpesa    = mpesa
        collection.pdq      = pdq
        collection.credit   = credit_total
        collection.expected = expected
        collection.notes    = notes
        collection.calculate()
        db.session.commit()

        flash('Collection saved. Variance: KSh {:,.2f}'.format(collection.variance), 
              'success' if collection.variance == 0 else 'warning')
        return redirect(url_for('collections.index'))

    # Today credit sales
    credit_sales = CreditSale.query.filter_by(session_id=session.id).all() if session else []
    credit_total = sum(c.amount for c in credit_sales if not c.is_paid)

    return render_template('collections/index.html',
        session=session,
        collection=collection,
        expected=expected,
        credit_total=credit_total,
        credit_sales=credit_sales,
        today=today
    )