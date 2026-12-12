from datetime import date
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from app.models import db, Order, MenuItem, MealPlan, Subscription, NGOPartner, FoodDonation

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

DAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

@admin_bp.route("/")
def dashboard():
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0.0
    active_subscriptions = Subscription.query.filter_by(status="active").count()
    
    today_str = str(date.today())
    today_orders = Order.query.filter_by(delivery_date=today_str).count()
    
    pending_kitchen = Order.query.filter(Order.status.in_(["placed", "cooking"])).count()
    out_for_delivery = Order.query.filter_by(status="out_for_delivery").count()
    
    total_donated_meals = db.session.query(db.func.sum(NGOPartner.meals_received)).scalar() or 0
    scheduled_donations = FoodDonation.query.filter(FoodDonation.status != "delivered_to_ngo").count()

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()
    
    return render_template(
        "admin/dashboard.html",
        total_orders=total_orders,
        total_revenue=total_revenue,
        active_subscriptions=active_subscriptions,
        today_orders=today_orders,
        pending_kitchen=pending_kitchen,
        out_for_delivery=out_for_delivery,
        total_donated_meals=total_donated_meals,
        scheduled_donations=scheduled_donations,
        recent_orders=recent_orders
    )


@admin_bp.route("/orders")
def orders():
    status_filter = request.args.get("status", "all")
    query = Order.query
    if status_filter != "all":
        query = query.filter_by(status=status_filter)
        
    all_orders = query.order_by(Order.created_at.desc()).all()
    return render_template(
        "admin/orders.html",
        orders=all_orders,
        status_filter=status_filter
    )


@admin_bp.route("/order/<int:order_id>/status", methods=["POST"])
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get("status") or (request.get_json() or {}).get("status")
    
    if new_status in ["placed", "cooking", "out_for_delivery", "delivered", "cancelled"]:
        order.status = new_status
        if new_status == "delivered":
            order.payment_status = "paid"
        db.session.commit()
        
        if request.is_json:
            return jsonify({"success": True, "status": new_status})
        flash(f"Order #{order.order_number} status updated to {new_status}!", "success")
        
    return redirect(url_for("admin.orders"))


@admin_bp.route("/menu")
def menu():
    day_filter = request.args.get("day", "all")
    query = MenuItem.query
    if day_filter != "all":
        query = query.filter(MenuItem.day_of_week == day_filter)
        
    items = query.order_by(MenuItem.id.desc()).all()
    return render_template(
        "admin/menu_edit.html",
        items=items,
        day_filter=day_filter,
        day_names=DAY_NAMES
    )


@admin_bp.route("/menu/add", methods=["POST"])
def add_menu_item():
    name = request.form.get("name")
    category = request.form.get("category", "thali")
    meal_type = request.form.get("meal_type", "lunch")
    day_of_week = request.form.get("day_of_week", "all")
    dietary_type = request.form.get("dietary_type", "veg")
    description = request.form.get("description", "")
    items_breakdown = request.form.get("items_breakdown", "")
    price = float(request.form.get("price", 100))
    calories = int(request.form.get("calories", 500))
    protein_g = int(request.form.get("protein_g", 15))
    image_url = request.form.get("image_url") or "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800&auto=format&fit=crop&q=80"
    
    item = MenuItem(
        name=name,
        category=category,
        meal_type=meal_type,
        day_of_week=day_of_week,
        dietary_type=dietary_type,
        description=description,
        items_breakdown=items_breakdown,
        price=price,
        calories=calories,
        protein_g=protein_g,
        image_url=image_url,
        is_available=True
    )
    db.session.add(item)
    db.session.commit()
    flash(f"Menu item '{name}' added successfully!", "success")
    return redirect(url_for("admin.menu"))


@admin_bp.route("/menu/<int:item_id>/toggle", methods=["POST"])
def toggle_menu_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    item.is_available = not item.is_available
    db.session.commit()
    return jsonify({"success": True, "is_available": item.is_available})


@admin_bp.route("/subscriptions")
def subscriptions():
    subs = Subscription.query.order_by(Subscription.created_at.desc()).all()
    return render_template("admin/subscriptions.html", subscriptions=subs)


@admin_bp.route("/donations")
def donations():
    status_filter = request.args.get("status", "all")
    query = FoodDonation.query
    if status_filter != "all":
        query = query.filter_by(status=status_filter)

    all_donations = query.order_by(FoodDonation.created_at.desc()).all()
    ngos = NGOPartner.query.all()
    return render_template(
        "admin/donations.html",
        donations=all_donations,
        ngos=ngos,
        status_filter=status_filter
    )


@admin_bp.route("/donation/<int:donation_id>/status", methods=["POST"])
def update_donation_status(donation_id):
    donation = FoodDonation.query.get_or_404(donation_id)
    new_status = request.form.get("status") or (request.get_json() or {}).get("status")

    if new_status in ["scheduled", "picked_up", "delivered_to_ngo"]:
        donation.status = new_status
        db.session.commit()
        if request.is_json:
            return jsonify({"success": True, "status": new_status})
        flash(f"NGO Donation #{donation.donation_number} status updated to {new_status}!", "success")

    return redirect(url_for("admin.donations"))
