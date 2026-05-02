from flask import Blueprint, render_template, request
from flask_login import login_required
from app import db
from app.models.day_session import DaySession
from app.models.stock_entry import StockEntry
from app.models.product import Product
from app.models.department import Department
from app.models.day_collection import DayCollection
from app.models.credit_sale import CreditSale
from datetime import date, timedelta, datetime
from sqlalchemy import func

reports = Blueprint('reports', __name__)

@reports.route('/reports', methods=['GET', 'POST'])
@login_required
def index():
    today     = date.today()
    date_from = request.args.get('date_from', (today - timedelta(days=29)).strftime('%Y-%m-%d'))
    date_to   = request.args.get('date_to',   today.strftime('%Y-%m-%d'))

    try:
        from_dt = datetime.strptime(date_from, '%Y-%m-%d').date()
        to_dt   = datetime.strptime(date_to,   '%Y-%m-%d').date()
    except:
        from_dt = today - timedelta(days=29)
        to_dt   = today

    # All sessions in range
    sessions = DaySession.query.filter(
        DaySession.date >= from_dt,
        DaySession.date <= to_dt
    ).order_by(DaySession.date).all()

    session_ids = [s.id for s in sessions]

    # Total sales
    total_sales = db.session.query(func.sum(StockEntry.total_amount))\
        .filter(StockEntry.session_id.in_(session_ids)).scalar() or 0

    # Total banked
    total_banked = db.session.query(func.sum(DayCollection.total_banked))\
        .filter(DayCollection.session_id.in_(session_ids)).scalar() or 0

    # Total variance
    total_variance = db.session.query(func.sum(DayCollection.variance))\
        .filter(DayCollection.session_id.in_(session_ids)).scalar() or 0

    # Credits in range
    total_credit = db.session.query(func.sum(CreditSale.amount))\
        .filter(CreditSale.session_id.in_(session_ids)).scalar() or 0

    # Daily breakdown
    daily_rows = []
    for s in sessions:
        entries    = StockEntry.query.filter_by(session_id=s.id).all()
        day_sales  = sum(e.total_amount or 0 for e in entries)
        day_units  = sum(int(e.total_sold or 0) for e in entries)
        coll       = DayCollection.query.filter_by(session_id=s.id).first()
        daily_rows.append({
            'date':      s.date,
            'sales':     day_sales,
            'units':     day_units,
            'cash':      coll.cash    if coll else 0,
            'mpesa':     coll.mpesa   if coll else 0,
            'pdq':       coll.pdq     if coll else 0,
            'credit':    coll.credit  if coll else 0,
            'variance':  coll.variance if coll else 0,
            'closed':    s.is_closed,
        })

    # Department breakdown for range
    depts = Department.query.all()
    dept_breakdown = []
    for dept in depts:
        dept_products = [p.id for p in Product.query.filter_by(department_id=dept.id).all()]
        if not dept_products:
            continue
        dept_entries = StockEntry.query.filter(
            StockEntry.session_id.in_(session_ids),
            StockEntry.product_id.in_(dept_products)
        ).all()
        dept_total = sum(e.total_amount or 0 for e in dept_entries)
        dept_units = sum(int(e.total_sold or 0) for e in dept_entries)
        if dept_total > 0:
            dept_breakdown.append({
                'name':  dept.name,
                'total': dept_total,
                'units': dept_units,
            })
    dept_breakdown.sort(key=lambda x: x['total'], reverse=True)

    # Chart data
    chart_labels = [r['date'].strftime('%d %b') for r in daily_rows]
    chart_sales  = [round(r['sales'], 2) for r in daily_rows]
    chart_cash   = [round(r['cash'],  2) for r in daily_rows]
    chart_mpesa  = [round(r['mpesa'], 2) for r in daily_rows]

    return render_template('reports/index.html',
        date_from=date_from,
        date_to=date_to,
        total_sales=total_sales,
        total_banked=total_banked,
        total_variance=total_variance,
        total_credit=total_credit,
        daily_rows=daily_rows,
        dept_breakdown=dept_breakdown,
        chart_labels=chart_labels,
        chart_sales=chart_sales,
        chart_cash=chart_cash,
        chart_mpesa=chart_mpesa,
        sessions_count=len(sessions),
    )