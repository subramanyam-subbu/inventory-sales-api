from database.db import db

class User(db.Model):

    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key = True)

    user_name = db.Column(db.String(100), unique = True, nullable = False)

    email = db.Column(db.String(120), unique = True, nullable = False)

    password = db.Column(db.String(255), nullable = False)

    role = db.Column(db.String(25), nullable=False, default = "employee")