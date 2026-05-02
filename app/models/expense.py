from app import db
from datetime import datetime

class Expense(db.Model):
    __tablename__ = 'expenses'
    id          = db.Column(db.Integer, primary_key=True)
    session_id  = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=False)
    department  = db.Column(db.String(20), nullable=False)  # 'bar' or 'kitchen'
    item        = db.Column(db.String(200), nullable=False)
    amount      = db.Column(db.Float, nullable=False)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    recorder    = db.relationship('User', foreign_keys=[recorded_by])
    session     = db.relationship('DaySession', backref='expenses')

    def __repr__(self):
        return f'<Expense {self.department} {self.item} {self.amount}>'