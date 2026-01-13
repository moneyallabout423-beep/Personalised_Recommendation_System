from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Config

# Initialize extensions
db = SQLAlchemy()

def create_app(config_class=Config):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions with app
    db.init_app(app)
    CORS(app)
    
    # Register blueprints
    from app.routes.articles import articles_bp
    from app.routes.users import users_bp
    from app.routes.frontend import frontend_bp  # ADD THIS LINE
    
    app.register_blueprint(articles_bp, url_prefix='/api')
    app.register_blueprint(users_bp, url_prefix='/api')
    app.register_blueprint(frontend_bp)  # ADD THIS LINE
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app