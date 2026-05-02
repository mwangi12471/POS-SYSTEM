from app import db
from datetime import datetime

class Reconciliation(db.Model):
    __tablename__ = 'reconciliations'
    id              = db.Column(db.Integer, primary_key=True)
    session_id      = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=False, unique=True)
    expected_sales  = db.Column(db.Float, default=0.0)
    total_banked    = db.Column(db.Float, default=0.0)
    total_expenses  = db.Column(db.Float, default=0.0)
    total_credit    = db.Column(db.Float, default=0.0)
    net_variance    = db.Column(db.Float, default=0.0)
    is_approved     = db.Column(db.Boolean, default=False)
    approved_by     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    approved_at     = db.Column(db.DateTime, nullable=True)
    notes           = db.Column(db.String(500), nullable=True)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    session         = db.relationship('DaySession', backref='reconciliation', uselist=False)
    approver        = db.relationship('User', foreign_keys=[approved_by])

    def calculate(self):
        self.net_variance = self.total_banked - self.expected_sales - self.total_expenses

    def __repr__(self):
        return f'<Reconciliation session={self.session_id} approved={self.is_approved}>'