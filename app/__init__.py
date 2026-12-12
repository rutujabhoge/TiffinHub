import os
from flask import Flask
from config import Config
from app.models import db

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    
    # Register blueprints
    from app.routes import main_bp, order_bp, bot_bp, admin_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(bot_bp)
    app.register_blueprint(admin_bp)
    
    # Context processors
    @app.context_processor
    def inject_globals():
        return {
            "app_name": "TiffinHub",
            "tagline": "Ghar Ka Khana, Rozana (Homestyle Dabba Daily)",
            "phone": "+91 98765 43210",
            "serviceable_areas": app.config.get("SERVICEABLE_AREAS", []),
            "currency": app.config.get("CURRENCY_SYMBOL", "₹")
        }
    
    with app.app_context():
        db.create_all()
        # Safe schema upgrade for existing SQLite databases
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)
        if "subscriptions" in inspector.get_table_names():
            cols = [c["name"] for c in inspector.get_columns("subscriptions")]
            if "donated_dates" not in cols:
                db.session.execute(text("ALTER TABLE subscriptions ADD COLUMN donated_dates TEXT DEFAULT ''"))
                db.session.commit()

        # Auto seed if empty
        from app.models import MenuItem, NGOPartner
        if MenuItem.query.count() == 0 or NGOPartner.query.count() == 0:
            try:
                from seed_data import seed_database
                seed_database()
            except Exception as e:
                app.logger.warning(f"Could not auto-seed database: {e}")
                
    return app
