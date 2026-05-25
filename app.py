from flask import Flask
from flask_jwt_extended import JWTManager


from config import Config
from database.db import db

app = Flask(__name__)

app.json.sort_keys = False
app.json.compact = False

app.config.from_object(Config)

db.init_app(app)
jwt = JWTManager(app)

from models.product_model import Product
from models.user_model import User

from routes.products_routes import product_bp
from routes.user_routes import user_bp

app.register_blueprint(product_bp)
app.register_blueprint(user_bp)

@app.route("/")
def home():
    return {
        "Message":"Inventory Sales API is Running Successfully"
    }

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port = 5000)