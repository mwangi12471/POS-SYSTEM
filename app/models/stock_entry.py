from app import db
from datetime import datetime

class StockEntry(db.Model):
    __tablename__ = 'stock_entries'
    id               = db.Column(db.Integer, primary_key=True)
    session_id       = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=False)
    product_id       = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    opening_stock    = db.Column(db.Float, default=0.0)
    added_stock      = db.Column(db.Float, default=0.0)
    total_available  = db.Column(db.Float, default=0.0)
    tots_converted   = db.Column(db.Float, default=0.0)
    cocktails_used   = db.Column(db.Float, default=0.0)
    total_sold       = db.Column(db.Float, default=0.0)
    price_per_unit   = db.Column(db.Float, default=0.0)
    total_amount     = db.Column(db.Float, default=0.0)
    closing_stock    = db.Column(db.Float, default=0.0)
    physical_count   = db.Column(db.Float, nullable=True)
    variance         = db.Column(db.Float, nullable=True)
    variance_reason  = db.Column(db.String(300), nullable=True)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)
    product          = db.relationship('Product')

    def calculate(self):
        self.opening_stock   = self.opening_stock   or 0.0
        self.added_stock     = self.added_stock     or 0.0
        self.tots_converted  = self.tots_converted  or 0.0
        self.cocktails_used  = self.cocktails_used  or 0.0
        self.total_sold      = self.total_sold      or 0.0
        self.price_per_unit  = self.price_per_unit  or 0.0
        self.total_available = self.opening_stock + self.added_stock
        self.total_amount    = self.total_sold * self.price_per_unit
        self.closing_stock   = self.total_available - self.tots_converted - self.cocktails_used - self.total_sold

    def calculate_variance(self):
        if self.physical_count is not None:
            self.variance = self.physical_count - self.closing_stock

    def __repr__(self):
        return f'<StockEntry session={self.session_id} product={self.product_id}>'