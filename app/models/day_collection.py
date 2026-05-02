from app import db
from datetime import datetime

class DayCollection(db.Model):
    __tablename__ = 'day_collections'
    id           = db.Column(db.Integer, primary_key=True)
    session_id   = db.Column(db.Integer, db.ForeignKey('day_sessions.id'), nullable=False, unique=True)
    cash         = db.Column(db.Float, default=0.0)
    mpesa        = db.Column(db.Float, default=0.0)
    pdq          = db.Column(db.Float, default=0.0)
    credit       = db.Column(db.Float, default=0.0)
    total_banked = db.Column(db.Float, default=0.0)
    expected     = db.Column(db.Float, default=0.0)
    variance     = db.Column(db.Float, default=0.0)
    notes        = db.Column(db.String(300), nullable=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    session      = db.relationship('DaySession', backref='collection', uselist=False)

    def calculate(self):
        self.total_banked = (self.cash or 0) + (self.mpesa or 0) + (self.pdq or 0) + (self.credit or 0)
        self.variance     = self.total_banked - (self.expected or 0)

    def __repr__(self):
        return f'<DayCollection session={self.session_id} variance={self.variance}>'