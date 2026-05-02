from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.product import Product
from app.models.day_session import DaySession
from app.models.stock_entry import StockEntry
from app.models.goods_received import GoodsReceived, GoodsReceivedItem
from datetime import date, datetime

grn = Blueprint('grn', __name__)

@grn.route('/grn', methods=['GET'])
@login_required
def index():
    products  = Product.query.order_by(Product.name).all()
    history   = GoodsReceived.query.order_by(GoodsReceived.received_at.desc()).limit(20).all()
    today     = date.today()
    session   = DaySession.query.filter_by(date=today).first()
    return render_template('grn/index.html',
        products=products,
        history=history,
        session=session,
        today=today
    )

@grn.route('/grn/submit', methods=['POST'])
@login_required
def submit():
    today      = date.today()
    session    = DaySession.query.filter_by(date=today).first()
    notes      = request.form.get('notes', '').strip()
    product_ids = request.form.getlist('product_id[]')
    quantities  = request.form.getlist('quantity[]')
    cost_prices = request.form.getlist('cost_price[]')

    # filter out empty rows
    items = []
    for pid, qty, cost in zip(product_ids, quantities, cost_prices):
        try:
            qty  = float(qty)
            cost = float(cost)
            pid  = int(pid)
            if qty > 0:
                items.append((pid, qty, cost))
        except:
            continue

    if not items:
        flash('Please enter at least one product with a quantity.', 'danger')
        return redirect(url_for('grn.index'))

    # create GRN record
    record = GoodsReceived(
        session_id  = session.id if session else None,
        received_by = current_user.id,
        received_at = datetime.utcnow(),
        notes       = notes
    )
    db.session.add(record)
    db.session.flush()

    updated = 0
    for pid, qty, cost in items:
        # save GRN item
        item = GoodsReceivedItem(
            grn_id     = record.id,
            product_id = pid,
            quantity   = qty,
            cost_price = cost
        )
        db.session.add(item)

        # auto-update stock entry added_stock if session exists
        if session:
            entry = StockEntry.query.filter_by(
                session_id = session.id,
                product_id = pid
            ).first()
            if entry:
                entry.added_stock = (entry.added_stock or 0) + qty
                entry.calculate()
                updated += 1

        # always update product cost price
        product = Product.query.get(pid)
        if product and cost > 0:
            product.cost_price = cost

    db.session.commit()

    if session and updated > 0:
        flash(f'Goods received! {updated} product(s) updated on today\'s stock sheet.', 'success')
    elif session and updated == 0:
        flash('GRN saved but no matching stock entries found for today.', 'warning')
    else:
        flash('GRN saved. No active session today so stock sheet was not updated.', 'info')

    return redirect(url_for('grn.index'))

@grn.route('/grn/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_admin:
        flash('Only admin can delete GRN records.', 'danger')
        return redirect(url_for('grn.index'))
    record = GoodsReceived.query.get_or_404(id)
    db.session.delete(record)
    db.session.commit()
    flash('GRN record deleted.', 'warning')
    return redirect(url_for('grn.index'))