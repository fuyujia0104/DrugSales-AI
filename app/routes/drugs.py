
"""药品管理相关路由"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from datetime import datetime
from dateutil.relativedelta import relativedelta
from models import db, Drug
from functools import wraps

drugs_bp = Blueprint('drugs', __name__)

# 权限装饰器
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import session
            if 'role' not in session or session['role'] not in roles:
                flash('无权限访问该页面', 'danger')
                return redirect(url_for('drugs.drugs'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@drugs_bp.route('/drugs')
@login_required
def drugs():
    """药品列表页面"""
    drug_list = Drug.query.order_by(Drug.id.desc()).all()
    today = datetime.now().date()
    soon_days = 30  # 即将过期天数
    expired_drugs = []
    soon_expired_drugs = []
    normal_drugs = []
    for drug in drug_list:
        if drug.expiry_date:
            if drug.expiry_date < today:
                expired_drugs.append(drug)
            elif (drug.expiry_date - today).days <= soon_days:
                soon_expired_drugs.append(drug)
            else:
                normal_drugs.append(drug)
        else:
            normal_drugs.append(drug)
    return render_template(
        'drugs.html',
        expired_drugs=expired_drugs,
        soon_expired_drugs=soon_expired_drugs,
        normal_drugs=normal_drugs,
        today=today,
        soon_days=soon_days
    )

@drugs_bp.route('/drugs/add', methods=['GET', 'POST'])
@login_required
def add_drug():
    """添加药品"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        specification = request.form.get('specification', '').strip()
        manufacturer = request.form.get('manufacturer', '').strip()
        batch_number = request.form.get('batch_number', '').strip()
        expiry_date = request.form.get('expiry_date', '').strip()
        production_date = request.form.get('production_date', '').strip()
        shelf_life_months = request.form.get('shelf_life_months', '').strip()
        stock = request.form.get('stock', 0, type=int)
        min_stock = request.form.get('min_stock', 0, type=int)
        purchase_price = request.form.get('purchase_price', None)
        if purchase_price is not None and purchase_price != '':
            try:
                purchase_price = float(purchase_price)
            except Exception:
                purchase_price = 0
        else:
            purchase_price = 0
        description = request.form.get('description', '').strip()

        if not name:
            flash('药品名称不能为空', 'warning')
        else:
            # 自动推算有效期
            if (not expiry_date or expiry_date == '') and production_date and shelf_life_months:
                try:
                    prod_date_obj = datetime.strptime(production_date, '%Y-%m-%d').date() if isinstance(production_date, str) else production_date
                    expiry_date_obj = prod_date_obj + relativedelta(months=int(shelf_life_months))
                    expiry_date = expiry_date_obj.strftime('%Y-%m-%d')
                except Exception as e:
                    pass  # 若推算失败则跳过

            # 若未填写保质期，自动AI补全
            if not shelf_life_months:
                try:
                    from app.services.drug_service import get_drug_shelf_life
                    shelf_life_months = get_drug_shelf_life(name)
                except Exception as e:
                    flash(f'AI补全保质期失败：{e}', 'danger')
                    return render_template('drug_form.html', action='add')

            kwargs = dict(
                name=name,
                category=category if category else None,
                specification=specification if specification else None,
                manufacturer=manufacturer if manufacturer else None,
                batch_number=batch_number if batch_number else None,
                expiry_date=datetime.strptime(expiry_date, '%Y-%m-%d').date() if expiry_date else None,
                production_date=datetime.strptime(production_date, '%Y-%m-%d').date() if production_date else None,
                shelf_life_months=int(shelf_life_months) if shelf_life_months else None,
                stock=stock,
                min_stock=min_stock,
                purchase_price=purchase_price,
                description=description if description else None
            )
            drug = Drug(**kwargs)
            db.session.add(drug)
            db.session.commit()
            flash('药品添加成功', 'success')
            return redirect(url_for('drugs.drugs'))

    return render_template('drug_form.html', action='add')

@drugs_bp.route('/drugs/edit/<int:drug_id>', methods=['GET', 'POST'])
@login_required
def edit_drug(drug_id):
    """编辑药品"""
    drug = Drug.query.get_or_404(drug_id)
    if request.method == 'POST':
        drug.name = request.form.get('name', '').strip()
        drug.category = request.form.get('category', '').strip()
        drug.specification = request.form.get('specification', '').strip()
        drug.manufacturer = request.form.get('manufacturer', '').strip()
        drug.batch_number = request.form.get('batch_number', '').strip()
        drug.expiry_date = request.form.get('expiry_date', '').strip() or None
        drug.production_date = request.form.get('production_date', '').strip() or None
        drug.shelf_life_months = request.form.get('shelf_life_months', '').strip() or None
        drug.stock = request.form.get('stock', 0, type=int)
        drug.min_stock = request.form.get('min_stock', 0, type=int)
        purchase_price = request.form.get('purchase_price', None)
        if purchase_price is not None and purchase_price != '':
            try:
                drug.purchase_price = float(purchase_price)
            except Exception:
                drug.purchase_price = 0
        else:
            drug.purchase_price = 0
        drug.description = request.form.get('description', '').strip()

        if drug.expiry_date:
            drug.expiry_date = datetime.strptime(drug.expiry_date, '%Y-%m-%d').date()
        else:
            drug.expiry_date = None

        if drug.production_date:
            drug.production_date = datetime.strptime(drug.production_date, '%Y-%m-%d').date()
        else:
            drug.production_date = None

        # 自动推算有效期
        if (not drug.expiry_date or drug.expiry_date == '') and drug.production_date and drug.shelf_life_months:
            try:
                prod_date_obj = drug.production_date if isinstance(drug.production_date, date) else datetime.strptime(drug.production_date, '%Y-%m-%d').date()
                expiry_date_obj = prod_date_obj + relativedelta(months=int(drug.shelf_life_months))
                drug.expiry_date = expiry_date_obj
            except Exception as e:
                pass  # 若推算失败则跳过

        # 若未填写保质期，自动AI补全
        if not drug.shelf_life_months:
            try:
                from app.services.drug_service import get_drug_shelf_life
                drug.shelf_life_months = get_drug_shelf_life(drug.name)
            except Exception as e:
                flash(f'AI补全保质期失败：{e}', 'danger')
                return render_template('drug_form.html', action='edit', drug=drug)
        else:
            drug.shelf_life_months = int(drug.shelf_life_months)

        db.session.commit()
        flash('药品信息已更新', 'success')
        return redirect(url_for('drugs.drugs'))

    return render_template('drug_form.html', action='edit', drug=drug)

@drugs_bp.route('/drugs/delete/<int:drug_id>', methods=['POST'])
@login_required
def delete_drug(drug_id):
    """删除药品"""
    drug = Drug.query.get_or_404(drug_id)
    db.session.delete(drug)
    db.session.commit()
    flash('药品已删除', 'info')
    return redirect(url_for('drugs.drugs'))

@drugs_bp.route('/drugs/inventory/<int:drug_id>', methods=['GET', 'POST'])
@login_required
def inventory_drug(drug_id):
    """药品库存管理"""
    drug = Drug.query.get_or_404(drug_id)
    if request.method == 'POST':
        action = request.form.get('action')  # 'in' or 'out'
        amount = request.form.get('amount', type=int)
        if amount is None or amount <= 0:
            flash('数量必须为正整数', 'warning')
            return redirect(url_for('drugs.inventory_drug', drug_id=drug_id))
        if action == 'in':
            drug.stock = (drug.stock or 0) + amount
            db.session.commit()
            flash(f'已成功入库 {amount} 件', 'success')
        elif action == 'out':
            if drug.stock is None or drug.stock < amount:
                flash('库存不足，无法出库', 'danger')
            else:
                drug.stock -= amount
                db.session.commit()
                flash(f'已成功出库 {amount} 件', 'success')
        return redirect(url_for('drugs.drugs'))
    return render_template('inventory_form.html', drug=drug)
