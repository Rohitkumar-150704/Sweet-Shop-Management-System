# 🚀 Quick Start Guide

## Step 1: Install Dependencies ✅ (Already Done!)
The required Python packages have been installed.

## Step 2: Setup MySQL Database

### Option A: If you have MySQL installed
1. Open MySQL Command Line or MySQL Workbench
2. Run this command:
   ```sql
   CREATE DATABASE sweet_shop_db;
   ```

### Option B: If you don't have MySQL
You can install MySQL from: https://dev.mysql.com/downloads/mysql/
Or use XAMPP which includes MySQL: https://www.apachefriends.org/

## Step 3: Configure Database Connection

Edit the `config.py` file and update these lines with your MySQL credentials:

```python
MYSQL_HOST = 'localhost'        # Usually 'localhost'
MYSQL_USER = 'root'             # Your MySQL username
MYSQL_PASSWORD = 'your_password'  # Your MySQL password
MYSQL_DATABASE = 'sweet_shop_db'  # Database name
MYSQL_PORT = 3306               # Usually 3306
```

**OR** create a `.env` file in the project folder with:
```
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=sweet_shop_db
MYSQL_PORT=3306
```

## Step 4: Run the Application

Open PowerShell or Command Prompt in the project folder and run:

```bash
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
 * Running on http://0.0.0.0:5000
```

## Step 5: Open in Browser

Open your web browser and go to:
```
http://localhost:5000
```

That's it! 🎉

## Troubleshooting

### "Module not found" error
Run: `python -m pip install -r requirements.txt`

### "Can't connect to MySQL" error
- Make sure MySQL server is running
- Check your username and password in `config.py`
- Make sure the database `sweet_shop_db` exists

### Port 5000 already in use
Edit `app.py` and change the last line to use a different port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

Then access at: `http://localhost:5001`

