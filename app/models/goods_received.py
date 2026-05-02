from app import db
from datetime import datetime

class GoodsReceived(db.Model):
    __tablename__ = 'goods_received'
    id           = db.Column(db.Integer, primary_key=True)
    session_id   = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=True)
    received_by  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    received_at  = db.Column(db.DateTime, default=datetime.utcnow)
    notes        = db.Column(db.String(300), nullable=True)
    items        = db.relationship('GoodsReceivedItem', backref='grn', lazy=True, cascade='all, delete-orphan')
    session      = db.relationship('DaySession', backref='goods_received')
    receiver     = db.relationship('User', foreign_keys=[received_by])

    @property
    def total_cost(self):
        return sum(i.total_cost for i in self.items)

    def __repr__(self):
        return f'<GoodsReceived id={self.id} date={self.received_at}>'

class GoodsReceivedItem(db.Model):
    __tablename__ = 'goods_received_items'
    id               = db.Column(db.Integer, primary_key=True)
    grn_id           = db.Column(db.Integer, db.ForeignKey('goods_received.id'), nullable=False)
    product_id       = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity         = db.Column(db.Float, nullable=False, default=0)
    cost_price       = db.Column(db.Float, nullable=False, default=0)
    product          = db.relationship('Product')

    @property
    def total_cost(self):
        return self.quantity * self.cost_price

    def __repr__(self):
        return f'<GoodsReceivedItem product={self.product_id} qty={self.quantity}>'