from database.db import db

class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key = True)

    product_name = db.Column(db.String(100), nullable=False)

    category = db.Column(db.String(50))

    stock_quantity = db.Column(db.Integer)

    price = db.Column(db.Float)

    supplier = db.Column(db.String(100))

