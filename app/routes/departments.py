from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models.department import Department

departments = Blueprint('departments', __name__)

@departments.route('/departments')
@login_required
def index():
    all_departments = Department.query.order_by(Department.name).all()
    return render_template('departments/index.html', departments=all_departments)

@departments.route('/departments/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        name        = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if Department.query.filter_by(name=name).first():
            flash('Department already exists.', 'danger')
            return redirect(url_for('departments.add'))
        dept = Department(name=name, description=description)
        db.session.add(dept)
        db.session.commit()
        flash(f'Department \"{name}\" added successfully.', 'success')
        return redirect(url_for('departments.index'))
    return render_template('departments/add.html')

@departments.route('/departments/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    dept = Department.query.get_or_404(id)
    if request.method == 'POST':
        dept.name        = request.form.get('name', '').strip()
        dept.description = request.form.get('description', '').strip()
        db.session.commit()
        flash('Department updated.', 'success')
        return redirect(url_for('departments.index'))
    return render_template('departments/edit.html', dept=dept)

@departments.route('/departments/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    dept = Department.query.get_or_404(id)
    if dept.products:
        flash('Cannot delete department with products assigned to it.', 'danger')
        return redirect(url_for('departments.index'))
    db.session.delete(dept)
    db.session.commit()
    flash('Department deleted.', 'warning')
    return redirect(url_for('departments.index'))
