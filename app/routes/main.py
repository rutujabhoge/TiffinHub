from datetime import date
from flask import Blueprint, render_template, request, current_app
from app.models import MenuItem, MealPlan

main_bp = Blueprint("main", __name__)

DAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

@main_bp.route("/")
def index():
    today_weekday = DAY_NAMES[date.today().weekday()]
    
    # Get today's featured specials
    today_items = MenuItem.query.filter(
        (MenuItem.day_of_week == today_weekday) | (MenuItem.day_of_week == "all"),
        MenuItem.is_available == True
    ).limit(6).all()
    
    # If today's items are fewer than 4, fill with available items
    if len(today_items) < 4:
        today_items = MenuItem.query.filter_by(is_available=True).limit(6).all()
        
    plans = MealPlan.query.filter_by(is_active=True).all()
    
    return render_template(
        "index.html",
        today_weekday=today_weekday.capitalize(),
        today_items=today_items,
        plans=plans,
        serviceable_areas=current_app.config.get("SERVICEABLE_AREAS", [])
    )


@main_bp.route("/menu")
def menu():
    selected_day = request.args.get("day", DAY_NAMES[date.today().weekday()]).lower()
    if selected_day not in DAY_NAMES:
        selected_day = DAY_NAMES[date.today().weekday()]
        
    selected_meal = request.args.get("meal", "all").lower() # all, lunch, dinner
    selected_diet = request.args.get("diet", "all").lower() # all, veg, non_veg, jain, fitness
    
    query = MenuItem.query.filter(
        (MenuItem.day_of_week == selected_day) | (MenuItem.day_of_week == "all"),
        MenuItem.is_available == True
    )
    
    if selected_meal != "all":
        query = query.filter((MenuItem.meal_type == selected_meal) | (MenuItem.meal_type == "both"))
        
    if selected_diet != "all":
        query = query.filter(MenuItem.dietary_type == selected_diet)
        
    items = query.all()
    
    # Add-on items
    addons = MenuItem.query.filter_by(category="addon", is_available=True).all()
    
    return render_template(
        "menu.html",
        items=items,
        addons=addons,
        selected_day=selected_day,
        selected_meal=selected_meal,
        selected_diet=selected_diet,
        day_names=DAY_NAMES
    )


@main_bp.route("/plans")
def plans():
    all_plans = MealPlan.query.filter_by(is_active=True).all()
    return render_template("plans.html", plans=all_plans)


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact")
def contact():
    return render_template("contact.html")
