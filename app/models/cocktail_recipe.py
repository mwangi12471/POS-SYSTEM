from app import db

class CocktailRecipe(db.Model):
    __tablename__ = 'cocktail_recipes'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(200))
    ingredients = db.relationship('CocktailIngredient', backref='recipe', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<CocktailRecipe {self.name}>'

class CocktailIngredient(db.Model):
    __tablename__ = 'cocktail_ingredients'
    id         = db.Column(db.Integer, primary_key=True)
    recipe_id  = db.Column(db.Integer, db.ForeignKey('cocktail_recipes.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    tots_used  = db.Column(db.Float, nullable=False)
    product    = db.relationship('Product')

    def __repr__(self):
        return f'<CocktailIngredient recipe={self.recipe_id} product={self.product_id}>'