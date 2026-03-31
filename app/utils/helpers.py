
"""工具函数模块"""
from functools import wraps
from flask import flash, redirect, url_for, session

def role_required(*roles):
    """
    权限装饰器，用于限制只有特定角色的用户才能访问某些路由

    参数:
        *roles: 允许访问的角色列表

    返回:
        装饰器函数
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] not in roles:
                flash('无权限访问该页面', 'danger')
                return redirect(url_for('drugs.drugs'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def format_date(date_obj, format_str='%Y-%m-%d'):
    """
    格式化日期对象为字符串

    参数:
        date_obj: 日期对象
        format_str: 格式字符串，默认为'%Y-%m-%d'

    返回:
        格式化后的日期字符串
    """
    if date_obj is None:
        return ''
    return date_obj.strftime(format_str)

def format_currency(amount, precision=2):
    """
    格式化金额为货币字符串

    参数:
        amount: 金额
        precision: 小数位数，默认为2

    返回:
        格式化后的货币字符串
    """
    if amount is None:
        return '0.00'
    return f"{float(amount):.{precision}f}"
