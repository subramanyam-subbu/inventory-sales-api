from flask_jwt_extended import create_access_token
from flask import Blueprint, request, jsonify

import bcrypt

from database.db import db

from models.user_model import User

user_bp =  Blueprint("user_bp",__name__)

#REGISTER API

@user_bp.route("/register", methods = ["POST"])
def register_user():
    try:
        
        data = request.get_json()

        #VALIDATION

        if not data:
            return jsonify(
                {
                    "message":"Request body is missing"
                }
            ),400

        if not data.get("username"):
            return jsonify(
                {
                    "message":"username is required"
                }
            ),400

        if not data.get("email"):
            return jsonify(
                {
                    "message":"Email is required"
                }
            ),400
        if not data.get("password"):
            return jsonify(
                {
                    "message":"password is required"
                }
            ),400

        #CHECK EXISTING USER

        existing_user = User.query.filter_by(
            email=data.get("email")
        ).first()

        if existing_user:
            return jsonify(
                {
                    "message":"Email is already Registered"
                }
            ),400

        #HASH PASSWORD

        hashed_password = bcrypt.hashpw(

            data.get("password").encode("utf-8"),

            bcrypt.gensalt()
        )

        #CREATE USER

        new_user = User(
            user_name = data.get("username"),

            email = data.get("email"),

            password = hashed_password.decode("utf-8"),

            role = data.get("role","employee")
        )

        db.session.add(new_user)

        db.session.commit()

        return jsonify(
            {
                "Message":"User Registered Successfully"
            }
        ),201

    except Exception as e:

        return jsonify(
            {
                "error":str(e)
            }
        ),500

#LOGIN API
@user_bp.route("/login", methods =["POST"])
def user_login():

    try:

        data = request.get_json()

        #VALIDATIONS

        if not data:
            return jsonify(
                {
                    "message":"Request body is missing"
                }
            ),400

        if not data.get("email"):
            return jsonify(
                {
                    "message":"Email is required"
                }
            ),400
        if not data.get("password"):
            return jsonify(
                {
                    "message":"password is required"
                }
            )
        
        #CHECK USER

        user = User.query.filter_by(
            email = data.get("email")
        ).first()

        if not user:
            return jsonify(
                {
                    "message": "Invalid Email"
                }
            ),401

        #Verify Password

        is_password_correct = bcrypt.checkpw(
            data.get("password").encode("utf-8"),

            user.password.encode("utf-8")
        )

        if not is_password_correct:
            return jsonify(
                {
                    "message":"Invalid password"
                }
            ),401
        
        #GENERATE JWT ACCESS TOKEN 

        access_token = create_access_token(
            identity = str(user.id),
            additional_claims = {
                "role" : user.role
            }
        )

        return jsonify(
            {
                "message":"Login successfully",

                "access_token":access_token
            }
        ),200

    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        ),500