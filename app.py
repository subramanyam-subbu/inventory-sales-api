from flask import Flask
from flask_jwt_extended import JWTManager
from datetime import timedelta


from config import Config
from database.db import db

app = Flask(__name__)

app.json.sort_keys = False
app.json.compact = False

app.config.from_object(Config)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=1)

db.init_app(app)
jwt = JWTManager(app)

from models.product_model import Product
from models.user_model import User
from models.order_model import Order

from routes.products_routes import product_bp
from routes.user_routes import user_bp
from routes.order_routes import order_bp

app.register_blueprint(product_bp)
app.register_blueprint(user_bp)
app.register_blueprint(order_bp)

@app.route("/")
def home():
    return {
        "Message":"Inventory Sales API is Running Successfully"
    }

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port = 5000)