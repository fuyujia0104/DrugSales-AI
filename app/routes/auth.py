
"""认证相关路由"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user
from models import db, Worker
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    """登录页面"""
    # 不自动跳转到分析页，每次都显示登录表单
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        print(f"登录尝试 - 用户名: {username}")

        user = Worker.query.filter_by(username=username).first()

        if not user:
            print(f"用户不存在: {username}")
            flash('用户名或密码错误', 'danger')
        elif not password:
            print(f"密码为空: {username}")
            flash('用户名或密码错误', 'danger')
        elif not check_password_hash(user.password_hash, password):
            print(f"密码验证失败: {username}")
            flash('用户名或密码错误', 'danger')
        elif not user.is_active:
            print(f"用户被禁用: {username}")
            flash('用户账户已被禁用', 'danger')
        else:
            print(f"登录成功: {username}")
            login_user(user)
            session['role'] = user.role  # 保存角色到session
            return redirect(url_for('drugs.drugs'))

    return render_template('index.html', now=datetime.now().strftime("%Y"))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """注册页面"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        if not username or not password or not confirm:
            flash('请填写所有必填项', 'warning')
        elif len(password) < 6:
            flash('密码长度不能少于6位', 'warning')
        elif password != confirm:
            flash('两次输入的密码不一致', 'warning')
        elif Worker.query.filter_by(username=username).first():
            flash('用户名已存在', 'warning')
        else:
            pw_hash = generate_password_hash(password)
            user = Worker(username=username, password_hash=pw_hash, role='staff', is_active=True)
            db.session.add(user)
            db.session.commit()
            flash('注册成功，请登录', 'success')
            return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    """退出登录"""
    logout_user()
    flash('已退出登录', 'info')
    return redirect(url_for('auth.login'))
