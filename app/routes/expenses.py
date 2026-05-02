from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models.expense import Expense
from app.models.day_session import DaySession
from datetime import date

expenses_bp = Blueprint('expenses', __name__)

def stocktaker_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_stocktaker:
            flash('Access denied.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated

@expenses_bp.route('/expenses', methods=['GET', 'POST'])
@login_required
@stocktaker_required
def index():
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add_expense':
            if not session:
                flash('No active session today.', 'danger')
                return redirect(url_for('expenses.index'))
            if session.is_closed:
                flash('Session is closed.', 'danger')
                return redirect(url_for('expenses.index'))
            try:
                item   = request.form.get('item', '').strip()
                amount = float(request.form.get('amount', 0))
                dept   = request.form.get('department', 'bar')
                if not item:
                    flash('Please enter what was purchased.', 'danger')
                    return redirect(url_for('expenses.index'))
                exp = Expense(
                    session_id  = session.id,
                    department  = dept,
                    item        = item,
                    amount      = amount,
                    recorded_by = current_user.id
                )
                db.session.add(exp)
                db.session.commit()
                flash(f'Expense added: {item} — KSh {amount:,.0f}', 'success')
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            return redirect(url_for('expenses.index'))

        if action == 'delete_expense':
            exp = Expense.query.get(int(request.form.get('expense_id')))
            if exp and (current_user.is_admin or exp.recorded_by == current_user.id):
                db.session.delete(exp)
                db.session.commit()
                flash('Expense removed.', 'info')
            return redirect(url_for('expenses.index'))

    today_expenses = []
    bar_expenses   = []
    kitchen_expenses = []
    bar_total      = 0.0
    kitchen_total  = 0.0
    grand_total    = 0.0

    if session:
        today_expenses   = Expense.query.filter_by(session_id=session.id)\
            .order_by(Expense.created_at.desc()).all()
        bar_expenses     = [e for e in today_expenses if e.department == 'bar']
        kitchen_expenses = [e for e in today_expenses if e.department == 'kitchen']
        bar_total        = sum(e.amount for e in bar_expenses)
        kitchen_total    = sum(e.amount for e in kitchen_expenses)
        grand_total      = bar_total + kitchen_total

    return render_template('expenses/index.html',
        session=session,
        today=today,
        bar_expenses=bar_expenses,
        kitchen_expenses=kitchen_expenses,
        bar_total=bar_total,
        kitchen_total=kitchen_total,
        grand_total=grand_total,
    )