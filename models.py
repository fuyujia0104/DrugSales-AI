from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime
from flask_login import UserMixin
from decimal import Decimal

db = SQLAlchemy()

class SalesData(db.Model):
    """销售记录表"""
    __tablename__ = 'sales_data'
    
    id = db.Column(db.Integer, primary_key=True)
    purchase_time = db.Column(db.Date, nullable=False)
    social_security = db.Column(db.String(15), nullable=False)
    product_code = db.Column(db.String(20))
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Numeric(10,2), nullable=False)
    amount_receivable = db.Column(db.Numeric(10,2), nullable=False)
    amount_received = db.Column(db.Numeric(10,2), nullable=False)
    
    def __init__(self, purchase_time=None, social_security=None, product_code=None, 
                 product_name=None, quantity=Decimal('0'), amount_receivable=Decimal('0'), amount_received=Decimal('0')):
        self.purchase_time = purchase_time
        self.social_security = social_security
        self.product_code = product_code
        self.product_name = product_name
        self.quantity = quantity
        self.amount_receivable = amount_receivable
        self.amount_received = amount_received
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'purchase_time': self.purchase_time.strftime('%Y-%m-%d') if self.purchase_time else None,
            'social_security': self.social_security,
            'product_code': self.product_code,
            'product_name': self.product_name,
            'quantity': float(self.quantity) if self.quantity else 0,
            'amount_receivable': float(self.amount_receivable) if self.amount_receivable else 0,
            'amount_received': float(self.amount_received) if self.amount_received else 0
        }

class Worker(UserMixin, db.Model):
    __tablename__ = 'workers'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50))
    role = db.Column(db.String(20), default='staff')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def get_id(self):
        return str(self.id) 

class Drug(db.Model):
    __tablename__ = 'drugs'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)                # 药品名称
    category = db.Column(db.String(50))                             # 药品类别
    specification = db.Column(db.String(100))                       # 规格
    manufacturer = db.Column(db.String(100))                        # 生产厂家
    batch_number = db.Column(db.String(50))                         # 批号
    expiry_date = db.Column(db.Date)                                # 有效期
    stock = db.Column(db.Integer, default=0)                        # 当前库存
    min_stock = db.Column(db.Integer, default=0)                    # 库存预警阈值
    description = db.Column(db.Text)                                # 说明书
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)
    production_date = db.Column(db.Date)                             # 生产日期
    shelf_life_months = db.Column(db.Integer)                       # 保质期（月）
    purchase_price = db.Column(db.Numeric(10,2), default=0)  # 进货单价

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'specification': self.specification,
            'manufacturer': self.manufacturer,
            'batch_number': self.batch_number,
            'expiry_date': self.expiry_date.strftime('%Y-%m-%d') if self.expiry_date else None,
            'production_date': self.production_date.strftime('%Y-%m-%d') if self.production_date else None,
            'shelf_life_months': self.shelf_life_months,
            'stock': self.stock,
            'min_stock': self.min_stock,
            'purchase_price': float(self.purchase_price) if self.purchase_price is not None else 0,
            'description': self.description,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        } 