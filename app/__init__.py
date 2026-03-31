"""Flask应用工厂"""
from flask import Flask
from flask_login import LoginManager
from config.settings import Config
from models import db, Worker
import os

# 创建LoginManager实例
login_manager = LoginManager()

def create_app(config_class=Config):
    """
    创建并配置Flask应用

    参数:
        config_class: 配置类，默认为Config

    返回:
        配置好的Flask应用实例
    """
    import os
    # 获取项目根目录
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

    app = Flask(__name__, 
                template_folder=os.path.join(basedir, 'templates'),
                static_folder=os.path.join(basedir, 'static'))
    app.config.from_object(config_class)

    # 初始化数据库
    db.init_app(app)

    # 初始化登录管理器
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # 注册蓝图
    from app.routes import auth_bp, drugs_bp, sales_bp, analysis_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(drugs_bp)
    app.register_blueprint(sales_bp)
    app.register_blueprint(analysis_bp)

    # 确保目录存在
    os.makedirs('static/visualizations', exist_ok=True)

    # 用户加载器
    @login_manager.user_loader
    def load_user(user_id):
        from models import Worker
        return Worker.query.get(int(user_id))

    # 初始化数据库和默认数据
    with app.app_context():
        db.create_all()
        print("数据库表已创建")

        # 创建默认用户角色
        from app.services.sales_service import create_default_roles
        create_default_roles()

        # 创建默认管理员用户
        from app.services.sales_service import create_default_admin
        create_default_admin()

        # 只在数据库为空时才执行初始化操作
        from models import SalesData
        import services.sales_analysis_db as sales_analysis_db
        if SalesData.query.count() == 0:
            print("数据库为空，执行初始化...")
            # 导入Excel数据到数据库
            success = sales_analysis_db.import_excel_to_db()
            if success:
                print("Excel数据导入成功")
                # 只在有数据时才执行后续操作
                from app.services.sales_service import remove_test_drugs, update_sales_dates_to_2024, fill_missing_drug_shelf_life_ai
                remove_test_drugs()  # 只清理测试药品
                update_sales_dates_to_2024()
                fill_missing_drug_shelf_life_ai()
            else:
                print("Excel数据导入失败")
        else:
            print("数据库已有数据，跳过初始化")

    return app
