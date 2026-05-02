from app import db
from datetime import datetime, time, timedelta

class DaySession(db.Model):
    __tablename__ = 'day_sessions'
    id            = db.Column(db.Integer, primary_key=True)
    date          = db.Column(db.Date, unique=True, nullable=False)
    opened_at     = db.Column(db.DateTime, default=datetime.utcnow)
    closed_at     = db.Column(db.DateTime, nullable=True)
    is_closed     = db.Column(db.Boolean, default=False)
    opened_by     = db.Column(db.Integer, db.ForeignKey('users.id'))
    closed_by     = db.Column(db.Integer, db.ForeignKey('users.id'))
    stock_entries = db.relationship('StockEntry', backref='session', lazy=True)

    def is_locked(self):
        if self.is_closed:
            return True
        try:
            from app.models.session_settings import SessionSettings
            s = SessionSettings.get()
            if not s.auto_lock:
                return False
            lock_time = datetime.combine(
                self.date + timedelta(days=1),
                time(s.lock_hour, s.lock_minute)
            )
            return datetime.utcnow() >= lock_time
        except Exception:
            return False

    def can_edit(self):
        return not self.is_locked()

    def __repr__(self):
        return f'<DaySession {self.date} closed={self.is_closed}>'