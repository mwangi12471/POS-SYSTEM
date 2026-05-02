from flask import Blueprint, render_template
from flask_login import login_required
from app.models.stock_entry import StockEntry
from app.models.day_session import DaySession
from app.models.product import Product
from app import db
from datetime import date

sales = Blueprint('sales', __name__)

@sales.route('/sales')
@login_required
def index():
    today   = date.today()
    session = DaySession.query.filter_by(date=today).first()
    if not session:
        session = DaySession.query.order_by(DaySession.date.desc()).first()

    entries        = []
    total_revenue  = 0
    total_units    = 0
    total_tots     = 0
    total_variance = 0

    if session:
        entries = StockEntry.query.filter_by(session_id=session.id)\
                    .join(Product, StockEntry.product_id == Product.id)\
                    .order_by(Product.name).all()
        for e in entries:
            total_revenue  += e.total_amount   or 0
            total_units    += e.total_sold     or 0
            total_tots     += e.tots_converted or 0
            if e.variance is not None:
                total_variance += e.variance

    return render_template('sales/index.html',
        session        = session,
        entries        = entries,
        total_revenue  = total_revenue,
        total_units    = int(total_units),
        total_tots     = int(total_tots),
        total_variance = round(total_variance, 2)
    )