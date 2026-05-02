from app import db
from datetime import datetime

class Department(db.Model):
    __tablename__ = 'departments'
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(50), unique=True, nullable=False)
    description= db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products   = db.relationship('Product', backref='department', lazy=True)

    def __repr__(self):
        return f'<Department {self.name}>'
