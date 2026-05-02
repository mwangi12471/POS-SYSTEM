from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models.product import Product
from app.models.department import Department
import pandas as pd
import os

products = Blueprint('products', __name__)

@products.route('/products')
@login_required
def index():
    all_products = Product.query.order_by(Product.name).all()
    departments = Department.query.order_by(Department.name).all()
    return render_template('products/index.html', products=all_products, departments=departments)

@products.route('/products/add', methods=['GET', 'POST'])
@login_required
def add():
    departments = Department.query.order_by(Department.name).all()
    if request.method == 'POST':
        name          = request.form.get('name')
        sku           = request.form.get('sku')
        price         = float(request.form.get('price', 0))
        cost_price    = float(request.form.get('cost_price', 0))
        stock         = int(request.form.get('stock', 0))
        threshold     = int(request.form.get('low_stock_threshold', 10))
        department_id = request.form.get('department_id') or None
        description   = request.form.get('description', '')

        if Product.query.filter_by(sku=sku).first():
            flash('SKU already exists.', 'danger')
            return redirect(url_for('products.add'))

        product = Product(
            name=name, sku=sku, price=price, cost_price=cost_price,
            stock=stock, low_stock_threshold=threshold,
            department_id=department_id, description=description
        )
        db.session.add(product)
        db.session.commit()
        flash(f'Product \"{name}\" added successfully.', 'success')
        return redirect(url_for('products.index'))

    return render_template('products/add.html', departments=departments)

@products.route('/products/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    product     = Product.query.get_or_404(id)
    departments = Department.query.order_by(Department.name).all()
    if request.method == 'POST':
        product.name                = request.form.get('name')
        product.sku                 = request.form.get('sku')
        product.price               = float(request.form.get('price', 0))
        product.cost_price          = float(request.form.get('cost_price', 0))
        product.stock               = int(request.form.get('stock', 0))
        product.low_stock_threshold = int(request.form.get('low_stock_threshold', 10))
        product.department_id       = request.form.get('department_id') or None
        product.description         = request.form.get('description', '')
        db.session.commit()
        flash('Product updated successfully.', 'success')
        return redirect(url_for('products.index'))
    return render_template('products/edit.html', product=product, departments=departments)

@products.route('/products/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted.', 'warning')
    return redirect(url_for('products.index'))

@products.route('/products/import', methods=['GET', 'POST'])
@login_required
def import_products():
    departments = Department.query.order_by(Department.name).all()
    if request.method == 'POST':
        file = request.files.get('file')
        if not file or file.filename == '':
            flash('No file selected.', 'danger')
            return redirect(url_for('products.import_products'))

        filename = file.filename.lower()
        try:
            if filename.endswith('.xlsx') or filename.endswith('.xls'):
                df = pd.read_excel(file, engine='openpyxl')
            elif filename.endswith('.csv'):
                df = pd.read_csv(file)
            else:
                flash('Unsupported file type. Please upload .xlsx or .csv', 'danger')
                return redirect(url_for('products.import_products'))

            # Normalize column names: lowercase, strip spaces
            df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

            # Column name mappings (flexible)
            col_map = {
                'name':       ['name', 'product_name', 'product', 'item', 'item_name'],
                'sku':        ['sku', 'code', 'product_code', 'barcode', 'id'],
                'price':      ['price', 'selling_price', 'sell_price', 'sale_price'],
                'cost_price': ['cost_price', 'buying_price', 'buy_price', 'cost', 'purchase_price'],
                'stock':      ['stock', 'quantity', 'qty', 'units', 'stock_quantity'],
                'department': ['department', 'dept', 'category', 'section'],
                'description':['description', 'desc', 'details', 'notes'],
            }

            def get_col(field):
                for alias in col_map[field]:
                    if alias in df.columns:
                        return alias
                return None

            name_col  = get_col('name')
            sku_col   = get_col('sku')
            price_col = get_col('price')
            cost_col  = get_col('cost_price')
            stock_col = get_col('stock')
            dept_col  = get_col('department')
            desc_col  = get_col('description')

            if not name_col:
                flash('Could not find a Name column in your file.', 'danger')
                return redirect(url_for('products.import_products'))

            added = 0
            skipped = 0
            errors = []

            for i, row in df.iterrows():
                try:
                    name = str(row[name_col]).strip() if name_col else ''
                    if not name or name.lower() == 'nan':
                        continue

                    # Auto-generate SKU if missing
                    if sku_col and str(row[sku_col]).strip().lower() != 'nan':
                        sku = str(row[sku_col]).strip()
                    else:
                        base = name.upper().replace(' ', '-')[:8]
                        sku  = f"{base}-{i+1}"

                    # Skip duplicate SKUs
                    if Product.query.filter_by(sku=sku).first():
                        skipped += 1
                        continue

                    price      = float(row[price_col]) if price_col and str(row[price_col]).lower() != 'nan' else 0.0
                    cost_price = float(row[cost_col])  if cost_col  and str(row[cost_col]).lower()  != 'nan' else 0.0
                    stock      = int(float(row[stock_col])) if stock_col and str(row[stock_col]).lower() != 'nan' else 0
                    description= str(row[desc_col]).strip() if desc_col and str(row[desc_col]).lower() != 'nan' else ''

                    # Match department by name
                    department_id = None
                    if dept_col and str(row[dept_col]).lower() != 'nan':
                        dept_name = str(row[dept_col]).strip()
                        dept = Department.query.filter(Department.name.ilike(dept_name)).first()
                        if not dept:
                            dept = Department(name=dept_name)
                            db.session.add(dept)
                            db.session.flush()
                        department_id = dept.id

                    product = Product(
                        name=name, sku=sku, price=price, cost_price=cost_price,
                        stock=stock, department_id=department_id, description=description
                    )
                    db.session.add(product)
                    added += 1

                except Exception as e:
                    errors.append(f'Row {i+2}: {str(e)}')

            db.session.commit()

            if added:
                flash(f'Successfully imported {added} product(s).', 'success')
            if skipped:
                flash(f'{skipped} product(s) skipped (duplicate SKU).', 'warning')
            for err in errors:
                flash(err, 'danger')

            return redirect(url_for('products.index'))

        except Exception as e:
            flash(f'Error reading file: {str(e)}', 'danger')
            return redirect(url_for('products.import_products'))

    return render_template('products/import.html', departments=departments)
