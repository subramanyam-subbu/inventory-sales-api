from database.db import db

class Order(db.Model):

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key = True)

    customer_name = db.Column(db.String(100), nullable = False)

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id"),
        nullable = False
    )

    quantity = db.Column(db.Integer, nullable = False)

    total_price = db.Column(db.Float, nullable = False)

    product = db.relationship(
        "Product",
        backref = "orders"
    )