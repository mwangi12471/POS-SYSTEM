from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func
from datetime import date, timedelta
from app import db
from app.models.product import Product
from app.models.department import Department
from app.models.day_session import DaySession
from app.models.stock_entry import StockEntry
from app.models.day_collection import DayCollection
from app.models.credit_sale import CreditSale

dashboard = Blueprint('dashboard', __name__)

@dashboard.route('/dashboard', methods=['GET', 'POST'])
@login_required
def index():
    today = date.today()

    # Today session
    session       = DaySession.query.filter_by(date=today).first()
    today_entries = []
    today_sales   = 0.0
    today_units   = 0
    collection    = None

    if session:
        today_entries = StockEntry.query.filter_by(session_id=session.id).all()
        today_sales   = sum(e.total_amount or 0 for e in today_entries)
        today_units   = sum(int(e.total_sold or 0) for e in today_entries)
        collection    = DayCollection.query.filter_by(session_id=session.id).first()

    # Outstanding credits
    outstanding_credits = CreditSale.query.filter_by(is_paid=False).count()
    outstanding_amount  = db.session.query(func.sum(CreditSale.amount))\
                            .filter_by(is_paid=False).scalar() or 0.0

    # Low stock
    low_stock = Product.query.filter(Product.stock <= Product.low_stock_threshold).count()

    # Last 7 days trend
    trend_labels = []
    trend_values = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        s = DaySession.query.filter_by(date=d).first()
        total = 0.0
        if s:
            entries = StockEntry.query.filter_by(session_id=s.id).all()
            total   = sum(e.total_amount or 0 for e in entries)
        trend_labels.append(d.strftime('%a %d'))
        trend_values.append(round(total, 2))

    # Today by department
    dept_labels = []
    dept_values = []
    if session:
        for dept in Department.query.all():
            dept_ids   = [p.id for p in Product.query.filter_by(department_id=dept.id).all()]
            dept_total = sum((e.total_amount or 0) for e in today_entries if e.product_id in dept_ids)
            if dept_total > 0:
                dept_labels.append(dept.name)
                dept_values.append(round(dept_total, 2))

    today_variance = collection.variance if collection else 0.0

    return render_template('dashboard/index.html',
        today=today,
        session=session,
        today_sales=today_sales,
        today_units=today_units,
        today_variance=today_variance,
        collection=collection,
        outstanding_credits=outstanding_credits,
        outstanding_amount=outstanding_amount,
        low_stock=low_stock,
        trend_labels=trend_labels,
        trend_values=trend_values,
        dept_labels=dept_labels,
        dept_values=dept_values,
    )

@dashboard.app_context_processor
def inject_date_helpers():
    today = date.today()
    def today_minus(days):
        return (today - timedelta(days=days)).strftime('%Y-%m-%d')
    return dict(
        today_str=today.strftime('%Y-%m-%d'),
        today_minus=today_minus
    )