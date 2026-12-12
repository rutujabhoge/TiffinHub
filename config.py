import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "tiffin-hub-super-secret-key-2026")
    
    # SQLite Database
    DATA_DIR = BASE_DIR / "data"
    DATA_DIR.mkdir(exist_ok=True)
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'tiffin.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Optional Gemini / LLM key for conversational fallback
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    # Business configuration
    SERVICEABLE_PINCODES = ["440001", "440010", "440012", "440013", "440015", "440020", "440022", "440025", "440033", "441108"]
    SERVICEABLE_AREAS = [
        "Dharampeth", "Sitabuldi", "Sadar", "Civil Lines", 
        "Ramdaspeth", "Pratap Nagar", "Bajaj Nagar", "Dhantoli", "Manish Nagar", "MIHAN"
    ]
    MEAL_SLOTS = {
        "lunch": "12:00 PM - 01:30 PM",
        "dinner": "07:30 PM - 09:00 PM"
    }
    
    # Currency
    CURRENCY_SYMBOL = "₹"
