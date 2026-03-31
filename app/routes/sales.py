
"""销售管理相关路由"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from datetime import datetime
from decimal import Decimal
from models import db, SalesData

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/sales')
@login_required
def sales():
    """销售数据管理页面"""
    sales_list = SalesData.query.order_by(SalesData.purchase_time.desc()).limit(100).all()
    return render_template('sales.html', sales=sales_list)

@sales_bp.route('/sales/add', methods=['GET', 'POST'])
@login_required
def add_sales():
    """添加销售记录"""
    if request.method == 'POST':
        purchase_time = request.form.get('purchase_time', '').strip()
        social_security = request.form.get('social_security', '').strip()
        product_code = request.form.get('product_code', '').strip()
        product_name = request.form.get('product_name', '').strip()
        quantity = request.form.get('quantity', 0, type=float)
        amount_receivable = request.form.get('amount_receivable', 0, type=float)
        amount_received = request.form.get('amount_received', 0, type=float)

        if not purchase_time or not social_security or not product_name:
            flash('购药时间、社保卡号、商品名称不能为空', 'warning')
        else:
            try:
                purchase_date = datetime.strptime(purchase_time, '%Y-%m-%d').date()
                sales_record = SalesData(
                    purchase_time=purchase_date,
                    social_security=social_security,
                    product_code=product_code if product_code else None,
                    product_name=product_name,
                    quantity=Decimal(str(quantity)),
                    amount_receivable=Decimal(str(amount_receivable)),
                    amount_received=Decimal(str(amount_received))
                )
                db.session.add(sales_record)
                db.session.commit()
                flash('销售记录添加成功', 'success')
                return redirect(url_for('sales.sales'))
            except ValueError:
                flash('日期格式错误，请使用YYYY-MM-DD格式', 'warning')
    return render_template('sales_form.html', action='add')

@sales_bp.route('/sales/edit/<int:sales_id>', methods=['GET', 'POST'])
@login_required
def edit_sales(sales_id):
    """编辑销售记录"""
    sales_record = SalesData.query.get_or_404(sales_id)
    if request.method == 'POST':
        sales_record.purchase_time = datetime.strptime(request.form.get('purchase_time', ''), '%Y-%m-%d').date()
        sales_record.social_security = request.form.get('social_security', '').strip()
        sales_record.product_code = request.form.get('product_code', '').strip()
        sales_record.product_name = request.form.get('product_name', '').strip()
        sales_record.quantity = request.form.get('quantity', 0, type=float)
        sales_record.amount_receivable = request.form.get('amount_receivable', 0, type=float)
        sales_record.amount_received = request.form.get('amount_received', 0, type=float)

        db.session.commit()
        flash('销售记录已更新', 'success')
        return redirect(url_for('sales.sales'))
    return render_template('sales_form.html', action='edit', sales=sales_record)

@sales_bp.route('/sales/delete/<int:sales_id>', methods=['POST'])
@login_required
def delete_sales(sales_id):
    """删除销售记录"""
    sales_record = SalesData.query.get_or_404(sales_id)
    db.session.delete(sales_record)
    db.session.commit()
    flash('销售记录已删除', 'info')
    return redirect(url_for('sales.sales'))
