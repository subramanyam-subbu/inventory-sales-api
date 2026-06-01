# Inventory & Sales Management System

A Flask-based REST API for managing products, orders, inventory, users, and sales analytics.

## Features

### Authentication & Authorization
- User Registration
- User Login
- Password Hashing using Bcrypt
- JWT Authentication
- Role-Based Access Control (Admin / Employee)

### Product Management
- Add Product
- View Products
- Search Products
- Product Filtering
- Pagination
- Low Stock Alerts

### Order Management
- Create Orders
- Automatic Inventory Reduction
- Order History

### Analytics
- Sales Summary
- Top Selling Products
- Dashboard Summary

### Reports
- Export Sales Report to CSV

## Tech Stack

- Python
- Flask
- MySQL
- SQLAlchemy
- Flask-JWT-Extended
- Bcrypt
- Pandas

## Project Structure

```text
inventory-sales-api/
│
├── models/
├── routes/
├── database/
├── exports/
├── config.py
├── app.py
├── requirements.txt
└── README.md