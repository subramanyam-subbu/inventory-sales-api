from flask_jwt_extended import jwt_required, get_jwt
from flask import Blueprint, request, jsonify

from database.db import db
from models.product_model import Product

# CREATE BLUEPRINT
product_bp = Blueprint("product_bp", __name__)


# TEST ROUTE
@product_bp.route("/test")
def test():

    return {
        "message": "Test Route Working"
    }


# ADD PRODUCT API
@product_bp.route("/add-product", methods=["POST"])
@jwt_required()
def add_product():
    claims = get_jwt()

    if claims["role"] != 'admin':
        return jsonify(
            {
                "error":"Access denied, Admins Only"
            }
        ),403

    try:

        data = request.get_json()

        #VALIDATION

        if not data:
            return jsonify(
                {
                    "message":"Request body is missin"
                }
            ),400
        if not data.get("product_name"):
            return jsonify(
                {
                    "message":"Product name is required"
                }
            ),400
        if data.get("price",0)<=0:
            return jsonify(
                {
                    "message":"price must be greater than zerp"
                }
            ),400
        if data.get("stock_quantity",0)<0:
            return jsonify(
                {
                    "message":"stock cannot be negative"
                }
            )

        new_product = Product(

            product_name=data["product_name"],
            category=data["category"],
            stock_quantity=data["stock_quantity"],
            price=data["price"],
            supplier=data["supplier"]
        )

        db.session.add(new_product)

        db.session.commit()

        return jsonify({
            "message": "Product Added Successfully"
        }),201

    except Exception as e:

        return jsonify({
            "error": str(e) 
        })
    
#GET ALL PRODUCTS
@product_bp.route("/products",methods=["GET"])
def get_products():
    try:
        #GET QUERY PARAMETERS

        category = request.args.get("category")
        
        min_price = request.args.get("min_price", type=float)

        max_price = request.args.get("max_price", type=float)

        page = request.args.get("page",1,type=int)

        limit = request.args.get("limit",5,type=int)

        #START QUERY

        query = Product.query

        #FILTER BY CATEGORY

        if category:
            query = query.filter(Product.category == category)

        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        
          # FILTER BY MAX PRICE

        if max_price is not None:

            query = query.filter(Product.price <= max_price)

        products = query.paginate(
            page=page,
            per_page=limit,
            error_out=False
        )

        product_list = []

        for product in products.items:

            product_data = {
                "id": product.id,
                "product_name": product.product_name,
                "category": product.category,
                "stock_quantity": product.stock_quantity,
                "price": product.price,
                "supplier": product.supplier
            }

            product_list.append(product_data)
        
        return jsonify(
            {
                "page": page,

                "limit": limit,

                "total_records": products.total,

                "total_pages": products.pages,

                "products": product_list
            }
        )
    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        )

#GET SINGLE PRODUCT
@product_bp.route("/products/<int:id>",methods=["GET"])
def get_single_product(id):
    try:
        product = Product.query.get(id)

        if not product:
            return jsonify(
                {
                    "Message":"product Not found"
                }
            )
        return jsonify(
            {
                "id":product.id,
                "product_name":product.product_name,
                "category":product.category,
                "stock_quantity": product.stock_quantity,
                "price": product.price,
                "supplier":product.supplier
            }
        )
    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        )
    
#UPDATE PRODUCT

@product_bp.route("/products/<int:id>",methods=["PUT"])
@jwt_required()
def update_product(id):
    
    try:
        product = Product.query.get(id)

        if not product:
            return jsonify(
                {
                    "Message":"Product not found"
                }
            )
        data = request.get_json()

        product.product_name = data["product_name"]
        product.category = data["category"]
        product.stock_quantity = data["stock_quantity"]
        product.price = data["price"]
        product.supplier = data["supplier"]

        db.session.commit()

        return jsonify(
            {
                "Message":"Product details Updated Successfully"
            }
        )
    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        )

#DELETE PRODUCT
@product_bp.route("/products/<int:id>",methods =["DELETE"])
@jwt_required()
def delete_product(id):

    try:
        product = Product.query.get(id)

        if not product:
            return jsonify(
                {
                    "message":"Product not found"
                }
            )
        
        db.session.delete(product)
        db.session.commit()

        return jsonify(
            {
                "Message":"Product deleted Successfully"
            }
        )
    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        )

#LOW STOCK PRODUCTS API

@product_bp.route("/low-stock-products", methods =["GET"])
@jwt_required()

def low_stock_products():
    try:
        claims = get_jwt()

        #ONLY Admin Access

        if claims["role"] != "admin":
            return jsonify(
                {
                    "error" : "Access denied, Admins only"
                }
            ),403
        #FETCH LOW STOCK PRODUCTS

        products = Product.query.filter(
            Product.stock_quantity < 30
        ).all()

        result = []

        for product in products:

            result.append(
                {
                    "id":product.id,
                    "product name" : product.product_name,
                    "category" : product.category,
                    "stock quantity" : product.stock_quantity,
                    "price" : product.price
                }
            )

        return jsonify(result), 200

    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        ),500
        