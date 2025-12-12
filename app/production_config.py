import os
from app.config import Config

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("No SECRET_KEY set for production configuration")
        
    # Database
    # Priority: DB_URL env var > Constructed from parts > Default SQLite
    if os.environ.get('DATABASE_URL'):
        SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    else:
        DB_HOST = os.environ.get('DB_HOST', 'localhost')
        DB_PORT = os.environ.get('DB_PORT', '3306')
        DB_NAME = os.environ.get('DB_NAME', 'simbatik_prod')
        DB_USER = os.environ.get('DB_USER', 'simbatik_user')
        DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
        
        # Check if we have password to form valid connection string
        if DB_PASSWORD:
            SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        else:
            # Fallback or strict error depending on preference. Here we stick to Config defaults but warn.
            print("WARNING: No DB_PASSWORD set for production.")
            
    # Static Files
    STATIC_FOLDER = 'static'
    TEMPLATES_FOLDER = 'templates'
