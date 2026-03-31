"""应用路由蓝图"""
from app.routes.auth import auth_bp
from app.routes.drugs import drugs_bp
from app.routes.sales import sales_bp
from app.routes.analysis import analysis_bp

__all__ = ['auth_bp', 'drugs_bp', 'sales_bp', 'analysis_bp']
