# Sweet Shop Management System - Setup Guide

## Prerequisites

1. **Python 3.7+** - Make sure Python is installed
2. **MySQL Server** - Install and start MySQL server
3. **pip** - Python package manager

## Step-by-Step Setup

### 1. Install Python Dependencies

Open terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

### 2. Create MySQL Database

Login to MySQL and create the database:

```sql
CREATE DATABASE sweet_shop_db;
```

### 3. Configure Database Connection

Option 1: Create a `.env` file in the project root:

```
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=sweet_shop_db
MYSQL_PORT=3306
SECRET_KEY=your-secret-key-here
```

Option 2: Edit `config.py` directly with your MySQL credentials.

### 4. Run the Application

```bash
python app.py
```

The application will:
- Automatically create all required database tables
- Start the Flask server on `http://localhost:5000`

### 5. Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

## Features Overview

### Dashboard
- View statistics (total products, today's sales, monthly sales, low stock items)
- See recent sales transactions

### Products Management
- Add new products with details (name, description, category, price, unit)
- Edit existing products
- Delete products
- View product stock levels

### Sales Management
- Record new sales transactions
- Track customer information (optional)
- Automatic inventory deduction
- View all sales history

### Inventory Management
- View current stock levels for all products
- Update stock quantities
- Set minimum stock levels
- Identify low stock items

## Troubleshooting

### Database Connection Error
- Verify MySQL server is running
- Check database credentials in `.env` or `config.py`
- Ensure database `sweet_shop_db` exists

### Port Already in Use
- Change the port in `app.py` (last line): `app.run(debug=True, host='0.0.0.0', port=5001)`

### Module Not Found Error
- Make sure all dependencies are installed: `pip install -r requirements.txt`

## Default Data

The system starts with empty tables. You can:
1. Add products from the Products page
2. Record sales from the Sales page
3. Monitor inventory from the Inventory page

Enjoy managing your sweet shop! 🍬

