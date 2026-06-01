import pandas as pd
import os 
from flask import send_file



from flask import Blueprint, request, jsonify

from flask_jwt_extended import jwt_required, get_jwt

from sqlalchemy import func

from database.db import db

from models.order_model import Order

from models.product_model import Product

order_bp = Blueprint("order_bp",__name__)

@order_bp.route("/create-order", methods =["POST"])
@jwt_required()

def create_order():
    try:
        claims = get_jwt()

        #ONLY ADMIN ACCESS

        if claims["role"] != "admin":

            return jsonify(
                {
                    "error" :"Access denied, Only Admins"
                }
            ), 403

        data = request.get_json()

        product_id = data.get("product_id")

        quantity = data.get("quantity")

        customer_name = data.get("customer_name")

        #FETCH PRODUCT

        product = Product.query.get(product_id)

        if not product:
            return jsonify(
                {
                    "error" : "product not found"
                }
            ), 404
        
        #Stock validations

        if quantity > product.stock_quantity:
            return jsonify(
                {
                    "error" : "Insufficient Stock"
                }
            ),400

        #Calculate Total Price

        total_price = quantity * product.price

        #REDUCE STOCK

        product.stock_quantity -= quantity
        
        #Create Order 

        new_order = Order(
             customer_name = customer_name,
             product_id = product.id,
             quantity = quantity,
             total_price = total_price

        )

        db.session.add(new_order)

        db.session.commit()

        return jsonify(
            {
                "message": "Order created successfully",
                "remaining_stock": product.stock_quantity,
                "total_price": total_price
            }
        ), 201
    
    except Exception as e:
        print(e)
        return jsonify(
            {
                "error" : str(e)
            }
        ), 500
    
@order_bp.route("/sales-summary", methods = ["GET"])

@jwt_required()

def sales_summary():
    try:
        claims = get_jwt()

        #ONLY ADMIN ACCESS

        if claims["role"] != "admin":
            return jsonify(
                {
                    "error":"Access Denied, Admins only"
                }
            ), 403
        
        #Total_orders

        total_orders = db.session.query(
            func.count(Order.id)
        ).scalar()

        #Total_revenue

        total_revenue = db.session.query(
            func.sum(Order.total_price)
        ).scalar()

        return jsonify(
            {
                "total_orders" : total_orders,

                "total_revenure": total_revenue or 0
            }
        ), 200
    
    except Exception as e:
        return jsonify(
            {
                "error": str(e)
            }
        ), 500

@order_bp.route("/export-sales-report",methods=["GET"])
@jwt_required()

def export_sales_report():
    try:
        claims = get_jwt()

        if claims["role"] != "admin":
            return jsonify(
                {
                    "error":"Access Denied, Admins Only"
                }
            ), 403

        orders = Order.query.all()

        report_data = []

        for order in orders:
            report_data.append(
                {
                    "Order ID": order.id,
                    "Customer Name": order.customer_name,
                    "product_ID":order.product_id,
                    "Quantity":order.quantity,
                    "total_price":order.total_price

                }
            )

        df = pd.DataFrame(report_data)

        file_path = "exports/sales_report.csv"

        df.to_csv(file_path, index=False)

        return send_file(
            file_path,
            as_attachment = True
        )

    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        ), 500


@order_bp.route("/top-selling-products", methods = ["GET"])
@jwt_required()
def top_selling_products():
    try:
        claims = get_jwt()

        if claims["role"] != "admin":
            return jsonify(
                {
                    "error":"Access Denied, Admins Only"
                }
            ), 403

        results = db.session.query(
            Order.product_id,
            func.sum(Order.quantity).label("total_quantity_sold")
        ).group_by(
            Order.product_id
        ).order_by(
            func.sum(Order.quantity).desc()
        ).all()

        response = []

        for row in results:
            response.append(
                {
                    "product_id":row.product_id,
                    "total_quantity_sold":int(row.total_quantity_sold)
                }
            )

        return jsonify(response),200

    except Exception as e:
        return jsonify(
            {
                "error":str(e)
            }
        )
@order_bp.route("/order-history", methods = ["GET"])
@jwt_required()
def order_history():
    try:
        claims = get_jwt()

        if claims["role"] != "admin":
            return jsonify(
                {
                    "error":"Access denied, Admins Only"
                }
            ),403
        
        orders = Order.query.all()

        response = []

        for order in orders:
            response.append(
                {
                    "order_id":order.id,
                    "customer_name":order.customer_name,
                    "product_name": order.product.product_name,
                    "quantity":order.quantity,
                    "total_price": order.total_price
                }
            )
        return jsonify(response),200

    except Exception as e:
        return jsonify(
            {
                "error": str(e)
            }
        ),500


@order_bp.route("/dashboard-summary", methods = ["GET"])
@jwt_required()
def dashboard_summary():
    try:
        claims = get_jwt()

        if claims["role"] != "admin":
            return jsonify(
                {
                    "error":"Access denied, Admins only"
                }
            ), 403

        total_products = Product.query.count()

        total_orders = Order.query.count()

        total_revenue = db.session.query(
            func.sum(Order.total_price)
        ).scalar() or 0

        low_stock_products = Product.query.filter(
            Product.stock_quantity < 10
        ).count()

        return jsonify(
            {
                "total_products": total_products,

                "total_orders": total_orders,

                "total_revenue": total_revenue,

                "low_stock_products": low_stock_products
            }
        ), 200

    except Exception as e:
        return jsonify(
            {
                "error": str(e)
            }
        ), 500