from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class MenuItem(db.Model):
    __tablename__ = "menu_items"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), default="thali")  # thali, combo, addon, special
    meal_type = db.Column(db.String(20), default="lunch")  # lunch, dinner, both
    day_of_week = db.Column(db.String(20), default="all")  # monday..sunday, all
    dietary_type = db.Column(db.String(30), default="veg") # veg, non_veg, jain, fitness
    description = db.Column(db.Text, nullable=False)
    items_breakdown = db.Column(db.Text)  # e.g., "4 Phulkas, Paneer Tikka Masala, Dal Makhani, Rice, Gulab Jamun"
    calories = db.Column(db.Integer, default=550)
    protein_g = db.Column(db.Integer, default=18)
    price = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(500))
    is_available = db.Column(db.Boolean, default=True)
    is_today_special = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "meal_type": self.meal_type,
            "day_of_week": self.day_of_week,
            "dietary_type": self.dietary_type,
            "description": self.description,
            "items_breakdown": self.items_breakdown,
            "calories": self.calories,
            "protein_g": self.protein_g,
            "price": self.price,
            "image_url": self.image_url,
            "is_available": self.is_available,
            "is_today_special": self.is_today_special
        }


class MealPlan(db.Model):
    __tablename__ = "meal_plans"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False)
    tagline = db.Column(db.String(200))
    description = db.Column(db.Text, nullable=False)
    dietary_type = db.Column(db.String(30), default="veg")
    price_per_meal = db.Column(db.Float, nullable=False)
    weekly_price = db.Column(db.Float, nullable=False)   # 6 days
    monthly_price = db.Column(db.Float, nullable=False)  # 26 days
    savings_pct = db.Column(db.Integer, default=15)
    features = db.Column(db.Text)  # JSON or newline-separated items
    badge = db.Column(db.String(50))
    image_url = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)
    
    subscriptions = db.relationship("Subscription", backref="plan", lazy=True)
    
    def to_dict(self):
        features_list = [f.strip() for f in (self.features or "").split("\n") if f.strip()]
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "tagline": self.tagline,
            "description": self.description,
            "dietary_type": self.dietary_type,
            "price_per_meal": self.price_per_meal,
            "weekly_price": self.weekly_price,
            "monthly_price": self.monthly_price,
            "savings_pct": self.savings_pct,
            "features": features_list,
            "badge": self.badge,
            "image_url": self.image_url
        }


class Order(db.Model):
    __tablename__ = "orders"
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(30), unique=True, nullable=False)
    customer_name = db.Column(db.String(120), nullable=False)
    customer_email = db.Column(db.String(120))
    customer_phone = db.Column(db.String(20), nullable=False)
    delivery_address = db.Column(db.Text, nullable=False)
    delivery_area = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(10))
    landmark = db.Column(db.String(150))
    delivery_slot = db.Column(db.String(20), default="lunch")
    delivery_date = db.Column(db.String(20), default=lambda: str(date.today()))
    special_instructions = db.Column(db.Text)
    order_type = db.Column(db.String(20), default="single") # single, subscription
    payment_method = db.Column(db.String(30), default="cod") # cod, upi
    payment_status = db.Column(db.String(30), default="pending") # pending, paid
    status = db.Column(db.String(30), default="placed") # placed, cooking, out_for_delivery, delivered, cancelled
    subtotal = db.Column(db.Float, default=0.0)
    delivery_fee = db.Column(db.Float, default=0.0)
    discount = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    items = db.relationship("OrderItem", backref="order", cascade="all, delete-orphan", lazy=True)
    
    def to_dict(self):
        return {
            "id": self.id,
            "order_number": self.order_number,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "delivery_address": self.delivery_address,
            "delivery_area": self.delivery_area,
            "delivery_slot": self.delivery_slot,
            "delivery_date": self.delivery_date,
            "status": self.status,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "total_amount": self.total_amount,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
            "items": [item.to_dict() for item in self.items]
        }


class OrderItem(db.Model):
    __tablename__ = "order_items"
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    item_name = db.Column(db.String(120), nullable=False)
    item_type = db.Column(db.String(30), default="menu_item") # menu_item, plan, addon
    quantity = db.Column(db.Integer, default=1)
    price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    def to_dict(self):
        return {
            "id": self.id,
            "item_name": self.item_name,
            "item_type": self.item_type,
            "quantity": self.quantity,
            "price": self.price,
            "total_price": self.total_price
        }


class Subscription(db.Model):
    __tablename__ = "subscriptions"
    
    id = db.Column(db.Integer, primary_key=True)
    subscription_number = db.Column(db.String(30), unique=True, nullable=False)
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    customer_email = db.Column(db.String(120))
    delivery_address = db.Column(db.Text, nullable=False)
    delivery_area = db.Column(db.String(100), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey("meal_plans.id"), nullable=False)
    duration = db.Column(db.String(20), default="weekly") # weekly, monthly
    meal_slot = db.Column(db.String(20), default="lunch") # lunch, dinner, both
    start_date = db.Column(db.String(20), default=lambda: str(date.today()))
    end_date = db.Column(db.String(20))
    total_meals = db.Column(db.Integer, default=6)
    meals_delivered = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="active") # active, paused, completed, cancelled
    paused_dates = db.Column(db.Text, default="") # comma-separated dates e.g. "2026-11-25,2026-11-26"
    donated_dates = db.Column(db.Text, default="") # comma-separated dates transferred to NGO
    dietary_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_paused_dates_list(self):
        if not self.paused_dates:
            return []
        return [d.strip() for d in self.paused_dates.split(",") if d.strip()]

    def get_donated_dates_list(self):
        if not self.donated_dates:
            return []
        return [d.strip() for d in self.donated_dates.split(",") if d.strip()]
    
    def to_dict(self):
        return {
            "id": self.id,
            "subscription_number": self.subscription_number,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "plan_name": self.plan.name if self.plan else "Meal Plan",
            "duration": self.duration,
            "meal_slot": self.meal_slot,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "total_meals": self.total_meals,
            "meals_delivered": self.meals_delivered,
            "status": self.status,
            "paused_dates": self.get_paused_dates_list(),
            "donated_dates": self.get_donated_dates_list()
        }


class NGOPartner(db.Model):
    __tablename__ = "ngo_partners"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    area = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    contact_person = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    focus = db.Column(db.String(150))
    meals_received = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

    donations = db.relationship("FoodDonation", backref="ngo", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "area": self.area,
            "address": self.address,
            "contact_person": self.contact_person,
            "phone": self.phone,
            "focus": self.focus,
            "meals_received": self.meals_received,
            "is_active": self.is_active
        }


class FoodDonation(db.Model):
    __tablename__ = "food_donations"

    id = db.Column(db.Integer, primary_key=True)
    donation_number = db.Column(db.String(30), unique=True, nullable=False)
    donor_name = db.Column(db.String(120), nullable=False)
    donor_phone = db.Column(db.String(20), nullable=False)
    source_type = db.Column(db.String(30), default="subscription_transfer") # subscription_transfer, direct_sponsor
    subscription_number = db.Column(db.String(30))
    ngo_id = db.Column(db.Integer, db.ForeignKey("ngo_partners.id"), nullable=False)
    meal_slot = db.Column(db.String(20), default="lunch")
    meal_date = db.Column(db.String(20), default=lambda: str(date.today()))
    meals_count = db.Column(db.Integer, default=1)
    food_description = db.Column(db.String(200), default="Homestyle Tiffin Meal")
    status = db.Column(db.String(30), default="scheduled") # scheduled, picked_up, delivered_to_ngo
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "donation_number": self.donation_number,
            "donor_name": self.donor_name,
            "donor_phone": self.donor_phone,
            "source_type": self.source_type,
            "subscription_number": self.subscription_number,
            "ngo_name": self.ngo.name if self.ngo else "Partner NGO",
            "ngo_area": self.ngo.area if self.ngo else "Nagpur",
            "meal_slot": self.meal_slot,
            "meal_date": self.meal_date,
            "meals_count": self.meals_count,
            "food_description": self.food_description,
            "status": self.status,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M")
        }


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(80), nullable=False)
    sender = db.Column(db.String(20), nullable=False) # user, bot
    message = db.Column(db.Text, nullable=False)
    intent = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
