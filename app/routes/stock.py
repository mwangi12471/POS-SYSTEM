from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models.product import Product
from app.models.day_session import DaySession
from app.models.stock_entry import StockEntry
from datetime import datetime, date, timedelta

stock = Blueprint('stock', __name__)

def stocktaker_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_stocktaker:
            flash('Stocktaker access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated

def create_session_for_date(target_date, prev_session=None):
    session = DaySession(date=target_date, opened_by=current_user.id)
    db.session.add(session)
    db.session.flush()
    products = Product.query.order_by(Product.department_id, Product.name).all()
    for product in products:
        opening = 0.0
        if prev_session:
            prev_entry = StockEntry.query.filter_by(
                session_id=prev_session.id,
                product_id=product.id
            ).first()
            if prev_entry:
                opening = prev_entry.closing_stock
        entry = StockEntry(
            session_id     = session.id,
            product_id     = product.id,
            opening_stock  = opening,
            price_per_unit = product.price
        )
        entry.calculate()
        db.session.add(entry)
    db.session.commit()
    return session

@stock.route('/stock/daily')
@login_required
@stocktaker_required
def daily():
    today       = date.today()
    # support ?date=YYYY-MM-DD for historical view
    date_str    = request.args.get('date')
    view_date   = today
    if date_str:
        try:
            view_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            view_date = today

    session = DaySession.query.filter_by(date=view_date).first()

    # if viewing today and no session exists, show no_session page
    if not session and view_date == today:
        return render_template('stock/no_session.html', today=today)

    # if viewing a past date with no session, show empty message
    if not session:
        return render_template('stock/no_sheet.html', view_date=view_date, today=today)

    entries = StockEntry.query.filter_by(session_id=session.id)\
                .join(Product).order_by(Product.department_id, Product.name).all()

    # prev and next dates for navigation
    prev_date = view_date - timedelta(days=1)
    next_date = view_date + timedelta(days=1)
    has_prev  = DaySession.query.filter_by(date=prev_date).first() is not None
    has_next  = next_date <= today

    return render_template('stock/daily.html',
        session=session,
        entries=entries,
        today=today,
        view_date=view_date,
        prev_date=prev_date,
        next_date=next_date,
        has_prev=has_prev,
        has_next=has_next,
        is_today=(view_date == today)
    )

@stock.route('/stock/start', methods=['POST'])
@login_required
@stocktaker_required
def start_day():
    today = date.today()
    session = DaySession.query.filter_by(date=today).first()
    if not session:
        prev = DaySession.query.filter(DaySession.date < today)\
                .order_by(DaySession.date.desc()).first()
        create_session_for_date(today, prev_session=prev)
        flash('Stock sheet for today has been created.', 'success')
    return redirect(url_for('stock.daily'))

@stock.route('/stock/start_next_day', methods=['POST'])
@login_required
@stocktaker_required
def start_next_day():
    today    = date.today()
    tomorrow = today + timedelta(days=1)
    existing = DaySession.query.filter_by(date=tomorrow).first()
    if existing:
        flash('Tomorrow sheet already exists.', 'info')
        return redirect(url_for('stock.daily'))
    today_session = DaySession.query.filter_by(date=today).first()
    create_session_for_date(tomorrow, prev_session=today_session)
    flash('Tomorrow stock sheet created! Opening stock carried over from today.', 'success')
    return redirect(url_for('stock.daily', date=str(tomorrow)))

@stock.route('/stock/reopen', methods=['POST'])
@login_required
def reopen_day():
    if not current_user.is_admin:
        flash('Only admin can reopen a closed day.', 'danger')
        return redirect(url_for('stock.daily'))
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()
    if session:
        session.is_closed = False
        session.closed_at = None
        session.closed_by = None
        db.session.commit()
        flash('Day reopened successfully.', 'success')
    return redirect(url_for('stock.daily'))

@stock.route('/stock/save', methods=['POST'])
@login_required
@stocktaker_required
def save():
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()
    if not session:
        session = DaySession.query.filter(DaySession.date >= today)\
                    .order_by(DaySession.date).first()
    if not session:
        flash('No active session found.', 'danger')
        return redirect(url_for('stock.daily'))
    if session.is_closed:
        flash('This day is closed. Ask admin to reopen it.', 'warning')
        return redirect(url_for('stock.daily'))
    entries = StockEntry.query.filter_by(session_id=session.id).all()
    for entry in entries:
        try:
            entry.added_stock    = float(request.form.get('added_{}'.format(entry.id), 0) or 0)
            entry.tots_converted = float(request.form.get('tots_{}'.format(entry.id), 0) or 0)
            entry.cocktails_used = float(request.form.get('cocktails_{}'.format(entry.id), 0) or 0)
            entry.total_sold     = float(request.form.get('sold_{}'.format(entry.id), 0) or 0)
            entry.price_per_unit = float(request.form.get('price_{}'.format(entry.id), entry.price_per_unit) or 0)
            entry.calculate()
        except:
            continue
    db.session.commit()
    flash('Stock sheet saved successfully.', 'success')
    return redirect(url_for('stock.daily'))

@stock.route('/stock/verify', methods=['GET', 'POST'])
@login_required
@stocktaker_required
def verify():
    today   = date.today()
    session = DaySession.query.filter(DaySession.date <= today, DaySession.is_closed == False)\
                .order_by(DaySession.date.desc()).first()
    if not session:
        flash('No open session found.', 'danger')
        return redirect(url_for('stock.daily'))
    entries = StockEntry.query.filter_by(session_id=session.id)\
                .join(Product).order_by(Product.department_id, Product.name).all()
    if request.method == 'POST':
        for entry in entries:
            physical = request.form.get('physical_{}'.format(entry.id), '')
            if physical != '':
                try:
                    entry.physical_count = float(physical)
                    entry.calculate_variance()
                except:
                    pass
        db.session.commit()
        flash('Physical count saved.', 'info')
        return redirect(url_for('stock.variance'))
    return render_template('stock/verify.html', session=session, entries=entries)

@stock.route('/stock/variance', methods=['GET', 'POST'])
@login_required
@stocktaker_required
def variance():
    today   = date.today()
    session = DaySession.query.filter(DaySession.date <= today, DaySession.is_closed == False)\
                .order_by(DaySession.date.desc()).first()
    if not session:
        flash('No open session found.', 'danger')
        return redirect(url_for('stock.daily'))
    entries = StockEntry.query.filter_by(session_id=session.id)\
                .join(Product).filter(StockEntry.variance != None, StockEntry.variance != 0)\
                .order_by(Product.name).all()
    if request.method == 'POST':
        for entry in entries:
            reason = request.form.get('reason_{}'.format(entry.id), '').strip()
            if reason:
                entry.variance_reason = reason
        db.session.commit()
        flash('Variance reasons saved.', 'success')
        return redirect(url_for('stock.close_day'))
    return render_template('stock/variance.html', session=session, entries=entries)

@stock.route('/stock/close', methods=['GET', 'POST'])
@login_required
@stocktaker_required
def close_day():
    today   = date.today()
    session = DaySession.query.filter(DaySession.date <= today, DaySession.is_closed == False)\
                .order_by(DaySession.date.desc()).first()
    if not session:
        flash('No open session to close.', 'danger')
        return redirect(url_for('stock.daily'))
    unresolved = StockEntry.query.filter_by(session_id=session.id)\
        .filter(StockEntry.variance != None, StockEntry.variance != 0,
                StockEntry.variance_reason == None).count()
    if unresolved > 0:
        flash('{} variance(s) still need a reason before closing.'.format(unresolved), 'danger')
        return redirect(url_for('stock.variance'))
    if request.method == 'POST':
        session.is_closed = True
        session.closed_at = datetime.utcnow()
        session.closed_by = current_user.id
        db.session.commit()
        flash('Day closed successfully.', 'success')
        return redirect(url_for('dashboard.index'))
    entries     = StockEntry.query.filter_by(session_id=session.id)\
                    .join(Product).order_by(Product.name).all()
    total_sales = sum(e.total_amount for e in entries)
    return render_template('stock/close.html', session=session, entries=entries, total_sales=total_sales)