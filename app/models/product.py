from app import db
from datetime import datetime

class Product(db.Model):
    __tablename__ = 'products'
    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(100), nullable=False)
    sku          = db.Column(db.String(50), unique=True, nullable=False)
    price        = db.Column(db.Float, nullable=False, default=0.0)
    cost_price   = db.Column(db.Float, nullable=False, default=0.0)
    stock        = db.Column(db.Integer, default=0)
    low_stock_threshold = db.Column(db.Integer, default=10)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    description  = db.Column(db.String(200))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Product {self.name}>'

    @property
    def is_low_stock(self):
        return self.stock <= self.low_stock_threshold
