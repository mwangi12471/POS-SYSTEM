from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models.product import Product
from app.models.department import Department
from app.models.product_conversion import ProductConversion
from app.models.cocktail_recipe import CocktailRecipe, CocktailIngredient

admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated

# Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬ Conversion Settings Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬

@admin.route('/admin/conversions')
@login_required
@admin_required
def conversions():
    products    = Product.query.order_by(Product.name).all()
    departments = Department.query.order_by(Department.name).all()
    return render_template('admin/conversions.html', products=products, departments=departments)

@admin.route('/admin/conversions/save', methods=['POST'])
@login_required
@admin_required
def save_conversions():
    products = Product.query.all()
    for product in products:
        can_convert  = request.form.get(f'convert_{product.id}') == 'on'
        tots_per_bottle = request.form.get(f'tots_{product.id}', 24)
        try:
            tots_per_bottle = float(tots_per_bottle)
        except:
            tots_per_bottle = 24.0

        conv = ProductConversion.query.filter_by(product_id=product.id).first()
        if conv:
            conv.can_convert_to_tots = can_convert
            conv.tots_per_bottle     = tots_per_bottle
        else:
            conv = ProductConversion(
                product_id=product.id,
                can_convert_to_tots=can_convert,
                tots_per_bottle=tots_per_bottle
            )
            db.session.add(conv)
    db.session.commit()
    flash('Conversion settings saved.', 'success')
    return redirect(url_for('admin.conversions'))

# Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬ Cocktail Recipes Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬

@admin.route('/admin/cocktails')
@login_required
@admin_required
def cocktails():
    recipes  = CocktailRecipe.query.order_by(CocktailRecipe.name).all()
    products = Product.query.join(ProductConversion).filter(
        ProductConversion.can_convert_to_tots == True
    ).order_by(Product.name).all()
    return render_template('admin/cocktails.html', recipes=recipes, products=products)

@admin.route('/admin/cocktails/add', methods=['POST'])
@login_required
@admin_required
def add_cocktail():
    name        = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    product_ids = request.form.getlist('product_id[]')
    tots_list   = request.form.getlist('tots_used[]')

    if not name:
        flash('Cocktail name is required.', 'danger')
        return redirect(url_for('admin.cocktails'))

    if CocktailRecipe.query.filter_by(name=name).first():
        flash('Cocktail recipe already exists.', 'danger')
        return redirect(url_for('admin.cocktails'))

    recipe = CocktailRecipe(name=name, description=description)
    db.session.add(recipe)
    db.session.flush()

    for pid, tots in zip(product_ids, tots_list):
        try:
            ingredient = CocktailIngredient(
                recipe_id=recipe.id,
                product_id=int(pid),
                tots_used=float(tots)
            )
            db.session.add(ingredient)
        except:
            continue

    db.session.commit()
    flash(f'Cocktail recipe "{name}" saved.', 'success')
    return redirect(url_for('admin.cocktails'))

@admin.route('/admin/cocktails/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_cocktail(id):
    recipe = CocktailRecipe.query.get_or_404(id)
    db.session.delete(recipe)
    db.session.commit()
    flash('Cocktail recipe deleted.', 'warning')
    return redirect(url_for('admin.cocktails'))

# Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬ User Management Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬

@admin.route('/admin/users')
@login_required
@admin_required
def users():
    from app.models.user import User
    all_users = User.query.order_by(User.username).all()
    return render_template('admin/users.html', users=all_users)

@admin.route('/admin/users/add', methods=['POST'])
@login_required
@admin_required
def add_user():
    from app.models.user import User
    from werkzeug.security import generate_password_hash
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    role     = request.form.get('role', 'cashier')

    if User.query.filter_by(username=username).first():
        flash('Username already exists.', 'danger')
        return redirect(url_for('admin.users'))

    user = User(username=username, password=generate_password_hash(password), role=role)
    db.session.add(user)
    db.session.commit()
    flash(f'User "{username}" created.', 'success')
    return redirect(url_for('admin.users'))

@admin.route('/admin/users/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_user(id):
    from app.models.user import User
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('You cannot delete yourself.', 'danger')
        return redirect(url_for('admin.users'))
    db.session.delete(user)
    db.session.commit()
    flash('User deleted.', 'warning')
    return redirect(url_for('admin.users'))
from app.models.session_settings import SessionSettings

@admin.route('/admin/session-settings', methods=['GET', 'POST'])
@login_required
@admin_required
def session_settings():
    s = SessionSettings.get()
    if request.method == 'POST':
        s.auto_lock   = request.form.get('auto_lock') == 'on'
        s.auto_open   = request.form.get('auto_open') == 'on'

        # Convert AM/PM to 24hr
        s.open_hour   = SessionSettings.to_24hr(
            request.form.get('open_hour', 7),
            request.form.get('open_ampm', 'AM')
        )
        s.open_minute = int(request.form.get('open_minute', 0))

        s.lock_hour   = SessionSettings.to_24hr(
            request.form.get('lock_hour', 7),
            request.form.get('lock_ampm', 'AM')
        )
        s.lock_minute = int(request.form.get('lock_minute', 0))

        db.session.commit()

        # Reschedule jobs with new times
        try:
            from app.scheduler import scheduler, auto_open_session, auto_lock_session
            scheduler.reschedule_job('auto_open', trigger='cron',
                hour=s.open_hour, minute=s.open_minute)
            scheduler.reschedule_job('auto_lock', trigger='cron',
                hour=s.lock_hour, minute=s.lock_minute)
            print(f'[Scheduler] Rescheduled — open {s.open_hour}:{s.open_minute:02d}, lock {s.lock_hour}:{s.lock_minute:02d}')
        except Exception as e:
            print(f'[Scheduler] Reschedule error: {e}')

        flash('Session settings updated.', 'success')
        return redirect(url_for('admin.session_settings'))
    return render_template('admin/session_settings.html', s=s)