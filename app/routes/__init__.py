# app/routes/__init__.py
from .main import main_bp
from .order import order_bp
from .bot import bot_bp
from .admin import admin_bp

__all__ = ["main_bp", "order_bp", "bot_bp", "admin_bp"]
