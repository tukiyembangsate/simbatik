import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from app.config import config

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
csrf = CSRFProtect()

def create_app(config_name=None):
    """Application factory pattern"""
    if config_name is None:
        # Prioritize APP_ENV (production/development)
        config_name = os.environ.get('APP_ENV')
        
        # Fallback to FLASK_ENV (legacy)
        if not config_name:
            config_name = os.environ.get('FLASK_ENV', 'default')
    
    app = Flask(__name__)
    
    # Ensure config exists, fallback to default if invalid
    if config_name not in config:
        print(f"WARNING: Config '{config_name}' not found. Using 'default'.")
        config_name = 'default'
        
    app.config.from_object(config[config_name])
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Silakan login untuk mengakses halaman ini.'
    login_manager.login_message_category = 'info'
    
    # Import and register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.api import api_bp
    from app.routes.anbk import anbk_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(anbk_bp, url_prefix='/admin/anbk')
    
    # Add custom Jinja2 filters
    import json
    @app.template_filter('from_json')
    def from_json_filter(value):
        """Parse JSON string to Python object"""
        if not value:
            return None
        try:
            return json.loads(value)
        except:
            return None
    
    # Create upload directories if they don't exist
    upload_dir = os.path.join(app.root_path, 'static/images/uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    # Import models to ensure they're registered
    from app.models import user, program, facility, teacher, student, documentation, anbk
    
    from app.routes.organization import org_bp
    app.register_blueprint(org_bp)

    return app
