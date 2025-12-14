import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or 'Rohit1234'
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'sweet_shop_db'
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT') or 3306)


