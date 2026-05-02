from app import db

class SessionSettings(db.Model):
    __tablename__ = 'session_settings'
    id            = db.Column(db.Integer, primary_key=True)
    auto_lock     = db.Column(db.Boolean, default=False)
    lock_hour     = db.Column(db.Integer, default=7)
    lock_minute   = db.Column(db.Integer, default=0)
    auto_open     = db.Column(db.Boolean, default=False)
    open_hour     = db.Column(db.Integer, default=7)
    open_minute   = db.Column(db.Integer, default=0)

    @staticmethod
    def get():
        s = SessionSettings.query.first()
        if not s:
            s = SessionSettings()
            db.session.add(s)
            db.session.commit()
        return s

    # --- AM/PM helpers ---
    @property
    def open_hour_12(self):
        h = self.open_hour % 12
        return h if h != 0 else 12

    @property
    def open_ampm(self):
        return 'AM' if self.open_hour < 12 else 'PM'

    @property
    def lock_hour_12(self):
        h = self.lock_hour % 12
        return h if h != 0 else 12

    @property
    def lock_ampm(self):
        return 'AM' if self.lock_hour < 12 else 'PM'

    @staticmethod
    def to_24hr(hour12, ampm):
        hour12 = int(hour12)
        if ampm == 'AM':
            return 0 if hour12 == 12 else hour12
        else:
            return 12 if hour12 == 12 else hour12 + 12

    def __repr__(self):
        return f'<SessionSettings auto_open={self.auto_open} auto_lock={self.auto_lock}>'