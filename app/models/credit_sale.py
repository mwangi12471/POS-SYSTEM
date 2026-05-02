from app import db
from datetime import datetime

class CreditSale(db.Model):
    __tablename__ = 'credit_sales'
    id             = db.Column(db.Integer, primary_key=True)
    session_id     = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=False)
    customer_name  = db.Column(db.String(100), nullable=False)
    amount         = db.Column(db.Float, nullable=False)
    description    = db.Column(db.String(200), nullable=True)
    is_paid        = db.Column(db.Boolean, default=False)
    paid_at        = db.Column(db.DateTime, nullable=True)
    paid_session_id= db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=True)
    created_by     = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)
    session        = db.relationship('DaySession', foreign_keys=[session_id], backref='credit_sales')
    creator        = db.relationship('User', foreign_keys=[created_by])

    def __repr__(self):
        return f'<CreditSale {self.customer_name} {self.amount} paid={self.is_paid}>'