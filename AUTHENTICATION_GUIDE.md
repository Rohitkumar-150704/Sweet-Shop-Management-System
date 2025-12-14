# Authentication & Ordering System Guide

## New Features Added

### 1. User Authentication
- **User Registration**: New users can create accounts
- **Login System**: Secure login with session management
- **Role-Based Access**: Two roles - `user` and `admin`
- **Logout**: Secure session termination

### 2. Order Management
- **User Orders**: Customers can place orders for products
- **Order Tracking**: Users can view their order history
- **Order Status**: Orders have status (pending, confirmed, completed, cancelled)
- **Stock Management**: Orders automatically update inventory

## User Roles

### Admin User
- **Default Credentials**: 
  - Username: `admin`
  - Password: `admin123`
- **Access**: Full access to all admin features
  - Dashboard
  - Products Management
  - Sales Management
  - Inventory Management

### Regular User
- **Registration**: Can register new account
- **Access**: 
  - Shop (view products and place orders)
  - My Orders (view order history)

## How to Use

### For New Users (Registration)
1. Go to `/register` or click "Register" on login page
2. Fill in:
   - Full Name (required)
   - Username (required, unique)
   - Email (required, unique)
   - Phone (optional)
   - Address (optional)
   - Password (required, min 6 characters)
   - Confirm Password (required)
3. Click "Register"
4. You'll be redirected to login page

### For Existing Users (Login)
1. Go to `/login` or the home page
2. Enter username/email and password
3. Click "Login"
4. You'll be redirected based on your role:
   - Admin → Dashboard
   - User → Shop

### For Users (Shopping)
1. After login, you'll see the Shop page
2. Browse available products
3. Click "Order Now" on any product
4. Enter quantity and place order
5. View your orders in "My Orders" page

### For Admins
1. Login with admin credentials
2. Access all management features
3. Manage products, sales, and inventory
4. View dashboard with statistics

## Database Changes

### New Tables
1. **users** - Stores user accounts with roles
2. **orders** - Stores customer orders

### Default Admin
A default admin user is automatically created:
- Username: `admin`
- Password: `admin123`
- Email: `admin@sweetshop.com`

**⚠️ IMPORTANT**: Change the default admin password after first login!

## API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - Login user
- `POST /api/logout` - Logout user
- `GET /api/user/current` - Get current user info

### Orders
- `GET /api/orders` - Get orders (user's orders or all for admin)
- `POST /api/orders` - Create new order (login required)
- `PUT /api/orders/<id>/status` - Update order status (admin only)

## Route Protection

- `/` - Redirects based on role (admin → dashboard, user → shop)
- `/shop` - User shop page (login required)
- `/my-orders` - User orders page (login required)
- `/products` - Admin only
- `/sales` - Admin only
- `/inventory` - Admin only

## Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Role-based access control
- Protected API endpoints
- Automatic redirects for unauthorized access

## Next Steps

1. **Restart the application** to initialize new database tables
2. **Login as admin** with default credentials
3. **Create products** in the Products page
4. **Register a test user** account
5. **Test ordering** as a regular user

Enjoy your enhanced Sweet Shop Management System! 🍬

