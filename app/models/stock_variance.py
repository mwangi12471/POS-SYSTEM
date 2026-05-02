from app import db
from datetime import datetime

class StockVariance(db.Model):
    __tablename__ = 'stock_variances'
    id             = db.Column(db.Integer, primary_key=True)
    session_id     = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=False)
    product_id     = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    closing_stock  = db.Column(db.Float, nullable=False)
    physical_count = db.Column(db.Float, nullable=False)
    variance       = db.Column(db.Float, nullable=False)
    reason         = db.Column(db.String(300), nullable=True)
    recorded_by    = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Product')
    session = db.relationship('DaySession')

    @property
    def is_over(self):
        return self.variance > 0

    def __repr__(self):
        return f'<StockVariance session={self.session_id} product={self.product_id} var={self.variance}>'