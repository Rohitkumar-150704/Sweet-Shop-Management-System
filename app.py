from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from database import get_db_connection, init_database
from config import Config
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import json
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
app.config['SESSION_TYPE'] = 'filesystem'
app.secret_key = Config.SECRET_KEY
CORS(app)

# Initialize database on startup
init_database()

# ============ AUTHENTICATION HELPERS ============

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        if session.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged in user info"""
    if 'user_id' in session:
        return {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'role': session.get('role'),
            'full_name': session.get('full_name')
        }
    return None

# ============ PRODUCTS API ============

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.*, COALESCE(i.quantity, 0) as stock_quantity, 
                   COALESCE(i.min_stock_level, 0) as min_stock_level
            FROM products p
            LEFT JOIN inventory i ON p.id = i.product_id
            ORDER BY p.created_at DESC
        """)
        products = cursor.fetchall()
        
        # Convert Decimal to float for JSON serialization
        for product in products:
            product['price'] = float(product['price'])
            product['stock_quantity'] = float(product['stock_quantity'])
            product['min_stock_level'] = float(product.get('min_stock_level', 0))
        
        return jsonify(products)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/products', methods=['POST'])
def add_product():
    """Add a new product"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO products (name, description, category, price, unit)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['name'], data.get('description', ''), data.get('category', ''), 
              data['price'], data.get('unit', 'kg')))
        
        product_id = cursor.lastrowid
        
        # Initialize inventory for the product
        cursor.execute("""
            INSERT INTO inventory (product_id, quantity, min_stock_level)
            VALUES (%s, %s, %s)
        """, (product_id, data.get('stock_quantity', 0), data.get('min_stock_level', 0)))
        
        connection.commit()
        return jsonify({'message': 'Product added successfully', 'id': product_id}), 201
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update a product"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE products
            SET name = %s, description = %s, category = %s, price = %s, unit = %s
            WHERE id = %s
        """, (data['name'], data.get('description', ''), data.get('category', ''),
              data['price'], data.get('unit', 'kg'), product_id))
        
        # Update inventory if stock_quantity is provided
        if 'stock_quantity' in data:
            cursor.execute("""
                UPDATE inventory
                SET quantity = %s
                WHERE product_id = %s
            """, (data['stock_quantity'], product_id))
        
        connection.commit()
        return jsonify({'message': 'Product updated successfully'})
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
        connection.commit()
        return jsonify({'message': 'Product deleted successfully'})
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/inventory/<int:product_id>', methods=['PUT'])
def update_inventory(product_id):
    """Update inventory for a product"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        
        # Check if inventory record exists
        cursor.execute("SELECT id FROM inventory WHERE product_id = %s", (product_id,))
        inventory = cursor.fetchone()
        
        if inventory:
            # Update existing inventory
            cursor.execute("""
                UPDATE inventory
                SET quantity = %s, min_stock_level = %s
                WHERE product_id = %s
            """, (data.get('quantity', 0), data.get('min_stock_level', 0), product_id))
        else:
            # Create new inventory record
            cursor.execute("""
                INSERT INTO inventory (product_id, quantity, min_stock_level)
                VALUES (%s, %s, %s)
            """, (product_id, data.get('quantity', 0), data.get('min_stock_level', 0)))
        
        connection.commit()
        return jsonify({'message': 'Inventory updated successfully'})
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# ============ SALES API ============

@app.route('/api/sales', methods=['GET'])
def get_sales():
    """Get all sales (including user orders)"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get sales from sales table
        cursor.execute("""
            SELECT s.*, NULL as order_id, p.name as product_name, c.name as customer_name, 'sale' as source
            FROM sales s
            LEFT JOIN products p ON s.product_id = p.id
            LEFT JOIN customers c ON s.customer_id = c.id
        """)
        sales = cursor.fetchall()
        
        # Get orders from orders table (as sales)
        cursor.execute("""
            SELECT 
                o.id,
                o.id as order_id,
                NULL as customer_id,
                o.product_id,
                o.quantity,
                o.unit_price,
                o.total_amount,
                o.order_date as sale_date,
                p.name as product_name,
                COALESCE(CONCAT(u.full_name, ' (', u.username, ')'), u.username) as customer_name,
                'order' as source,
                o.status
            FROM orders o
            JOIN products p ON o.product_id = p.id
            JOIN users u ON o.user_id = u.id
            WHERE o.status IN ('pending', 'confirmed', 'completed')
        """)
        orders = cursor.fetchall()
        
        # Combine sales and orders
        all_sales = list(sales) + list(orders)
        
        # Sort by date (most recent first)
        all_sales.sort(key=lambda x: x['sale_date'], reverse=True)
        
        # Convert Decimal to float
        for sale in all_sales:
            sale['quantity'] = float(sale['quantity'])
            sale['unit_price'] = float(sale['unit_price'])
            sale['total_amount'] = float(sale['total_amount'])
            # Ensure all sales have a source field
            if 'source' not in sale:
                sale['source'] = 'sale'
        
        return jsonify(all_sales)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/sales', methods=['POST'])
def add_sale():
    """Add a new sale"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        
        # Check if customer exists, if not create one
        customer_id = data.get('customer_id')
        if not customer_id and data.get('customer_name'):
            cursor.execute("""
                INSERT INTO customers (name, email, phone)
                VALUES (%s, %s, %s)
            """, (data['customer_name'], data.get('customer_email', ''), 
                  data.get('customer_phone', '')))
            customer_id = cursor.lastrowid
        
        # Get product price
        cursor.execute("SELECT price FROM products WHERE id = %s", (data['product_id'],))
        product = cursor.fetchone()
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        unit_price = float(product[0])
        total_amount = unit_price * float(data['quantity'])
        
        # Insert sale
        cursor.execute("""
            INSERT INTO sales (customer_id, product_id, quantity, unit_price, total_amount)
            VALUES (%s, %s, %s, %s, %s)
        """, (customer_id, data['product_id'], data['quantity'], unit_price, total_amount))
        
        # Update inventory
        cursor.execute("""
            UPDATE inventory
            SET quantity = quantity - %s
            WHERE product_id = %s
        """, (data['quantity'], data['product_id']))
        
        connection.commit()
        return jsonify({'message': 'Sale recorded successfully'}), 201
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# ============ CUSTOMERS API ============

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Get all customers"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY created_at DESC")
        customers = cursor.fetchall()
        return jsonify(customers)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# ============ DASHBOARD API ============

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Total products
        cursor.execute("SELECT COUNT(*) as count FROM products")
        total_products = cursor.fetchone()['count']
        
        # Total sales today
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) as total
            FROM sales
            WHERE DATE(sale_date) = CURDATE()
        """)
        today_sales = float(cursor.fetchone()['total'])
        
        # Total sales this month
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) as total
            FROM sales
            WHERE MONTH(sale_date) = MONTH(CURDATE())
            AND YEAR(sale_date) = YEAR(CURDATE())
        """)
        month_sales = float(cursor.fetchone()['total'])
        
        # Low stock items
        cursor.execute("""
            SELECT COUNT(*) as count
            FROM inventory i
            JOIN products p ON i.product_id = p.id
            WHERE i.quantity <= i.min_stock_level
        """)
        low_stock = cursor.fetchone()['count']
        
        # Recent sales
        cursor.execute("""
            SELECT s.*, p.name as product_name, c.name as customer_name
            FROM sales s
            LEFT JOIN products p ON s.product_id = p.id
            LEFT JOIN customers c ON s.customer_id = c.id
            ORDER BY s.sale_date DESC
            LIMIT 5
        """)
        recent_sales = cursor.fetchall()
        
        for sale in recent_sales:
            sale['quantity'] = float(sale['quantity'])
            sale['unit_price'] = float(sale['unit_price'])
            sale['total_amount'] = float(sale['total_amount'])
        
        return jsonify({
            'total_products': total_products,
            'today_sales': today_sales,
            'month_sales': month_sales,
            'low_stock': low_stock,
            'recent_sales': recent_sales
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# ============ AUTHENTICATION API ============

@app.route('/api/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        
        # Check if username or email already exists
        cursor.execute("SELECT id FROM users WHERE username = %s OR email = %s", 
                      (data['username'], data['email']))
        if cursor.fetchone():
            return jsonify({'error': 'Username or email already exists'}), 400
        
        # Create new user
        password_hash = generate_password_hash(data['password'])
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, full_name, phone, address, role)
            VALUES (%s, %s, %s, %s, %s, %s, 'user')
        """, (data['username'], data['email'], password_hash, data['full_name'],
              data.get('phone', ''), data.get('address', '')))
        
        connection.commit()
        return jsonify({'message': 'Registration successful'}), 201
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/login', methods=['GET', 'POST'])
def login():
    """Login user"""
    if request.method == 'GET':
        return redirect(url_for('login_page'))
    
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, username, email, password_hash, full_name, role
            FROM users WHERE username = %s OR email = %s
        """, (data['username'], data['username']))
        
        user = cursor.fetchone()
        if not user or not check_password_hash(user['password_hash'], data['password']):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Set session
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['full_name'] = user['full_name']
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'full_name': user['full_name']
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/logout', methods=['GET', 'POST'])
def logout():
    """Logout user"""
    if request.method == 'GET':
        return redirect(url_for('login_page'))
    
    session.clear()
    return jsonify({'message': 'Logout successful'})

@app.route('/api/user/current', methods=['GET'])
def get_current_user_api():
    """Get current logged in user"""
    user = get_current_user()
    if user:
        return jsonify(user)
    return jsonify({'error': 'Not logged in'}), 401

# ============ ORDERS API ============

@app.route('/api/orders', methods=['GET'])
@login_required
def get_orders():
    """Get orders for current user or all orders for admin"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        user_id = session.get('user_id')
        role = session.get('role')
        
        if role == 'admin':
            # Admin sees all orders
            cursor.execute("""
                SELECT o.*, p.name as product_name, u.username, u.full_name
                FROM orders o
                JOIN products p ON o.product_id = p.id
                JOIN users u ON o.user_id = u.id
                ORDER BY o.order_date DESC
            """)
        else:
            # User sees only their orders
            cursor.execute("""
                SELECT o.*, p.name as product_name
                FROM orders o
                JOIN products p ON o.product_id = p.id
                WHERE o.user_id = %s
                ORDER BY o.order_date DESC
            """, (user_id,))
        
        orders = cursor.fetchall()
        
        # Convert Decimal to float
        for order in orders:
            order['quantity'] = float(order['quantity'])
            order['unit_price'] = float(order['unit_price'])
            order['total_amount'] = float(order['total_amount'])
        
        return jsonify(orders)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/orders', methods=['POST'])
@login_required
def create_order():
    """Create a new order"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        user_id = session.get('user_id')
        
        # Get product price and check stock
        cursor.execute("""
            SELECT p.price, COALESCE(i.quantity, 0) as stock
            FROM products p
            LEFT JOIN inventory i ON p.id = i.product_id
            WHERE p.id = %s
        """, (data['product_id'],))
        product = cursor.fetchone()
        
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        price = float(product[0])
        stock = float(product[1])
        quantity = float(data['quantity'])
        
        if stock < quantity:
            return jsonify({'error': 'Insufficient stock'}), 400
        
        total_amount = price * quantity
        
        # Get user info for customer record
        cursor.execute("SELECT full_name, email, phone FROM users WHERE id = %s", (user_id,))
        user_info = cursor.fetchone()
        
        if not user_info:
            return jsonify({'error': 'User not found'}), 404
        
        user_email = user_info[1] if user_info[1] else ''
        user_name = user_info[0] if user_info[0] else ''
        user_phone = user_info[2] if user_info[2] else ''
        
        # Create or get customer record
        customer_id = None
        if user_email:
            cursor.execute("""
                SELECT id FROM customers WHERE email = %s
            """, (user_email,))
            customer = cursor.fetchone()
            
            if customer:
                customer_id = customer[0]
            else:
                # Create customer record from user info
                cursor.execute("""
                    INSERT INTO customers (name, email, phone)
                    VALUES (%s, %s, %s)
                """, (user_name, user_email, user_phone))
                customer_id = cursor.lastrowid
        
        # Create order
        cursor.execute("""
            INSERT INTO orders (user_id, product_id, quantity, unit_price, total_amount, status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
        """, (user_id, data['product_id'], quantity, price, total_amount))
        
        # Also create a sale record for admin dashboard
        cursor.execute("""
            INSERT INTO sales (customer_id, product_id, quantity, unit_price, total_amount)
            VALUES (%s, %s, %s, %s, %s)
        """, (customer_id, data['product_id'], quantity, price, total_amount))
        
        # Update inventory (reserve stock)
        cursor.execute("""
            UPDATE inventory
            SET quantity = quantity - %s
            WHERE product_id = %s
        """, (quantity, data['product_id']))
        
        connection.commit()
        return jsonify({'message': 'Order placed successfully'}), 201
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
@admin_required
def update_order_status(order_id):
    """Update order status (admin only)"""
    data = request.json
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE orders
            SET status = %s
            WHERE id = %s
        """, (data['status'], order_id))
        
        connection.commit()
        return jsonify({'message': 'Order status updated'})
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# ============ ROUTES ============

@app.route('/')
def index():
    user = get_current_user()
    if user and user['role'] == 'admin':
        return render_template('index.html')
    elif user:
        return redirect(url_for('shop'))
    return redirect(url_for('login'))

@app.route('/login')
def login_page():
    if get_current_user():
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/register')
def register_page():
    if get_current_user():
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/shop')
@login_required
def shop():
    return render_template('shop.html')

@app.route('/my-orders')
@login_required
def my_orders():
    return render_template('my_orders.html')

@app.route('/products')
@admin_required
def products():
    return render_template('products.html')

@app.route('/sales')
@admin_required
def sales():
    return render_template('sales.html')

@app.route('/inventory')
@admin_required
def inventory():
    return render_template('inventory.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


