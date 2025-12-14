# Sweet Shop Management System

A comprehensive web-based management system for sweet shops built with Python Flask, MySQL, HTML, CSS, and JavaScript.

## Features

- Product Management (Add, Edit, Delete, View)
- Inventory Management (Stock tracking)
- Sales Management (Record and track sales)
- Customer Management
- Dashboard with statistics
- Responsive and modern UI

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Database Setup

1. Create a MySQL database:
```sql
CREATE DATABASE sweet_shop_db;
```

2. Update `config.py` with your MySQL credentials, or create a `.env` file:
```
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=sweet_shop_db
MYSQL_PORT=3306
```

### 3. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Project Structure

```
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── database.py           # Database connection and initialization
├── models.py             # Database models
├── requirements.txt      # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   └── js/
│       └── main.js       # Main JavaScript file
└── templates/
    ├── index.html        # Dashboard
    ├── products.html     # Products management
    ├── sales.html        # Sales management
    └── inventory.html    # Inventory management
```


