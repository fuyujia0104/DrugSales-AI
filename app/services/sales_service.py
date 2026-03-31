
"""销售业务逻辑服务"""
import random
from datetime import date, timedelta
from models import db, Drug, SalesData, Worker
from app.services.drug_service import get_drug_shelf_life_and_desc

def remove_test_drugs():
    """删除测试药品数据"""
    # 删除药品表中所有"测试药品"
    test_drugs = Drug.query.filter(Drug.name.like("%测试药品%"))
    test_drugs = test_drugs.all()
    for drug in test_drugs:
        db.session.delete(drug)
    db.session.commit()
    # 删除销售数据表中所有"测试药品"
    test_sales = SalesData.query.filter(SalesData.product_name.like("%测试药品%"))
    test_sales = test_sales.all()
    for sale in test_sales:
        db.session.delete(sale)
    db.session.commit()

def complete_drugs_info():
    """
    自动补全药品表：
    - 只将销售数据中出现过的药品补全到drugs表（不插入"测试药品"）
    - 为所有药品强制补全生产日期/过期日期/保质期/说明书/库存
    """
    # 1. 补全药品表（只保留真实药品）
    sales_names = {r.product_name for r in SalesData.query.all() if "测试药品" not in r.product_name}
    for name in sales_names:
        drug = Drug.query.filter_by(name=name).first()
        if not drug:
            # 随机生成库存，10~200，部分低于50
            stock = random.randint(10, 200)
            drug = Drug(name=name, stock=stock, min_stock=20)
            db.session.add(drug)
    db.session.commit()

    # 2. 强制为所有药品补全信息
    today = date.today()
    for drug in Drug.query.all():
        updated = False
        # 补全库存（如为None或0）
        if drug.stock is None or drug.stock == 0:
            drug.stock = random.randint(10, 200)
            updated = True
        # 强制补全保质期和说明书（仅当保质期为24时才调用AI）
        if drug.shelf_life_months == 24:
            shelf_life, desc = get_drug_shelf_life_and_desc(drug.name)
            drug.shelf_life_months = shelf_life
            drug.description = desc
            print(f"[AI补全] {drug.name} 保质期: {shelf_life}月, 说明书: {desc}")
            updated = True
        # 生产日期
        if not drug.production_date:
            # 随机近两年内
            prod_date = today - timedelta(days=random.randint(0, 365*2))
            drug.production_date = prod_date
            updated = True
        # 过期日期
        if not drug.expiry_date and drug.production_date and drug.shelf_life_months:
            expiry = drug.production_date + timedelta(days=drug.shelf_life_months*30)
            drug.expiry_date = expiry
            updated = True
        if updated:
            db.session.add(drug)
    db.session.commit()

def update_sales_dates_to_2024():
    """
    将所有销售数据的购药时间批量更新为2024年（保持月日不变，若超出今天则设为今天）
    """
    today = date.today()
    for record in SalesData.query.all():
        if record.purchase_time:
            # 替换为2024年，保持月日
            new_date = date(2024, record.purchase_time.month, record.purchase_time.day)
            # 若未来日期则设为今天
            if new_date > today:
                new_date = today
            record.purchase_time = new_date
            db.session.add(record)
    db.session.commit()

def fill_missing_drug_shelf_life_ai():
    """
    只为没有保质期（shelf_life_months为None或0）的药品调用AI补全。
    """
    from sqlalchemy import or_
    from app.services.drug_service import get_drug_shelf_life

    drugs = Drug.query.filter(or_(Drug.shelf_life_months == None, Drug.shelf_life_months == 0)).all()
    print(f"共需补全{len(drugs)}个药品")
    for drug in drugs:
        try:
            shelf_life = get_drug_shelf_life(drug.name)
            print(f"{drug.name} 补全保质期: {shelf_life}月")
            drug.shelf_life_months = shelf_life
            db.session.add(drug)
        except Exception as e:
            print(f"{drug.name} 补全失败: {e}")
    db.session.commit()
    print("缺失保质期药品补全完成！")

def create_default_admin():
    """
    创建默认管理员用户
    """
    from werkzeug.security import generate_password_hash

    # 检查是否已存在管理员用户
    admin = Worker.query.filter_by(username='admin').first()
    if not admin:
        admin = Worker(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            real_name='系统管理员',
            role='admin',
            is_active=True
        )
        db.session.add(admin)
        db.session.commit()
        print("默认管理员用户已创建 - 用户名: admin, 密码: admin123")
    else:
        print("管理员用户已存在")

def create_default_roles():
    """
    初始化三种角色用户
    """
    from werkzeug.security import generate_password_hash

    roles = [
        {'username': 'admin', 'real_name': '管理员', 'role': 'admin'},
        {'username': 'sales', 'real_name': '销售员', 'role': 'sales'},
        {'username': 'finance', 'real_name': '财务', 'role': 'finance'},
    ]

    for r in roles:
        user = Worker.query.filter_by(username=r['username']).first()
        if not user:
            user = Worker(
                username=r['username'],
                password_hash=generate_password_hash('111111'),
                real_name=r['real_name'],
                role=r['role'],
                is_active=True
            )
            db.session.add(user)
    db.session.commit()
