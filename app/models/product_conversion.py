from app import db

class ProductConversion(db.Model):
    __tablename__ = 'product_conversions'
    id                  = db.Column(db.Integer, primary_key=True)
    product_id          = db.Column(db.Integer, db.ForeignKey('products.id'), unique=True, nullable=False)
    can_convert_to_tots = db.Column(db.Boolean, default=False)
    tots_per_bottle     = db.Column(db.Float, default=24.0)
    product             = db.relationship('Product', backref='conversion', uselist=False)

    def __repr__(self):
        return f'<ProductConversion product_id={self.product_id}>'