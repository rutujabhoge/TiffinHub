import random
from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, current_app
from app.models import db, Order, OrderItem, MealPlan, Subscription, MenuItem, NGOPartner, FoodDonation

order_bp = Blueprint("order", __name__)

def generate_order_number():
    rand_id = random.randint(1000, 9999)
    return f"TF-{rand_id}"

def generate_subscription_number():
    rand_id = random.randint(2000, 9999)
    return f"SUB-{rand_id}"

def generate_donation_number():
    rand_id = random.randint(3000, 9999)
    return f"DON-{rand_id}"

@order_bp.route("/checkout")
def checkout():
    plan_id = request.args.get("plan_id")
    selected_plan = None
    if plan_id:
        selected_plan = MealPlan.query.get(plan_id)
        
    serviceable_areas = current_app.config.get("SERVICEABLE_AREAS", [])
    meal_slots = current_app.config.get("MEAL_SLOTS", {})
    return render_template(
        "checkout.html",
        selected_plan=selected_plan,
        serviceable_areas=serviceable_areas,
        meal_slots=meal_slots,
        today_date=str(date.today())
    )

@order_bp.route("/api/order/create", methods=["POST"])
def create_order():
    data = request.get_json() or {}
    
    customer_name = data.get("customer_name", "").strip()
    customer_phone = data.get("customer_phone", "").strip()
    delivery_address = data.get("delivery_address", "").strip()
    delivery_area = data.get("delivery_area", "").strip()
    pincode = data.get("pincode", "").strip()
    delivery_slot = data.get("delivery_slot", "lunch")
    delivery_date = data.get("delivery_date", str(date.today()))
    payment_method = data.get("payment_method", "cod")
    special_instructions = data.get("special_instructions", "")
    items_data = data.get("items", [])
    
    if not customer_name or not customer_phone or not delivery_address or not delivery_area:
        return jsonify({"success": False, "message": "Please fill in all required delivery details."}), 400
        
    if not items_data:
        return jsonify({"success": False, "message": "Your cart is empty."}), 400

    order_num = generate_order_number()
    while Order.query.filter_by(order_number=order_num).first():
        order_num = generate_order_number()

    subtotal = 0.0
    order_items = []
    
    for it in items_data:
        name = it.get("name", "Tiffin Item")
        price = float(it.get("price", 0.0))
        qty = int(it.get("quantity", 1))
        item_type = it.get("type", "menu_item")
        total_price = price * qty
        subtotal += total_price
        
        order_items.append(OrderItem(
            item_name=name,
            item_type=item_type,
            quantity=qty,
            price=price,
            total_price=total_price
        ))
        
    delivery_fee = 0.0 if subtotal >= 300 else 30.0
    discount = 0.0
    total_amount = subtotal + delivery_fee - discount

    new_order = Order(
        order_number=order_num,
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_email=data.get("customer_email", ""),
        delivery_address=delivery_address,
        delivery_area=delivery_area,
        pincode=pincode,
        landmark=data.get("landmark", ""),
        delivery_slot=delivery_slot,
        delivery_date=delivery_date,
        special_instructions=special_instructions,
        order_type="single",
        payment_method=payment_method,
        payment_status="paid" if payment_method == "upi" else "pending",
        status="placed",
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        discount=discount,
        total_amount=total_amount
    )
    
    db.session.add(new_order)
    db.session.flush() # obtain order.id
    
    for item in order_items:
        item.order_id = new_order.id
        db.session.add(item)
        
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Order placed successfully!",
        "order_number": order_num,
        "order_id": new_order.id,
        "redirect_url": f"/track?order_number={order_num}"
    })


@order_bp.route("/track")
def track_order():
    order_num = request.args.get("order_number", "").strip().upper()
    phone = request.args.get("phone", "").strip()
    
    order = None
    orders_by_phone = []
    
    if order_num:
        order = Order.query.filter_by(order_number=order_num).first()
        if not order and order_num.isdigit():
            order = Order.query.filter(
                (Order.id == int(order_num)) | (Order.order_number == f"TF-{order_num}")
            ).first()
    elif phone:
        orders_by_phone = Order.query.filter_by(customer_phone=phone).order_by(Order.created_at.desc()).all()
        if orders_by_phone:
            order = orders_by_phone[0]

    return render_template(
        "track.html",
        order=order,
        orders_by_phone=orders_by_phone,
        searched_number=order_num or phone
    )


@order_bp.route("/api/order/track/<order_number>")
def api_track_order(order_number):
    order = Order.query.filter_by(order_number=order_number.upper()).first()
    if not order:
        return jsonify({"success": False, "message": "Order not found"}), 404
        
    return jsonify({
        "success": True,
        "order": order.to_dict()
    })


@order_bp.route("/profile")
def profile():
    phone = request.args.get("phone", "").strip()
    subscriptions = []
    recent_orders = []
    recent_donations = []
    
    if phone:
        subscriptions = Subscription.query.filter_by(customer_phone=phone).order_by(Subscription.created_at.desc()).all()
        recent_orders = Order.query.filter_by(customer_phone=phone).order_by(Order.created_at.desc()).all()
        recent_donations = FoodDonation.query.filter_by(donor_phone=phone).order_by(FoodDonation.created_at.desc()).all()
    else:
        # Show demo active subscription if available
        subscriptions = Subscription.query.limit(3).all()
        recent_orders = Order.query.order_by(Order.created_at.desc()).limit(3).all()
        recent_donations = FoodDonation.query.order_by(FoodDonation.created_at.desc()).limit(3).all()

    ngos = NGOPartner.query.filter_by(is_active=True).all()
        
    return render_template(
        "profile.html",
        subscriptions=subscriptions,
        recent_orders=recent_orders,
        recent_donations=recent_donations,
        ngos=ngos,
        today_date=str(date.today()),
        phone=phone
    )


@order_bp.route("/api/subscription/create", methods=["POST"])
def create_subscription():
    data = request.get_json() or {}
    
    customer_name = data.get("customer_name", "").strip()
    customer_phone = data.get("customer_phone", "").strip()
    delivery_address = data.get("delivery_address", "").strip()
    delivery_area = data.get("delivery_area", "").strip()
    plan_id = data.get("plan_id")
    duration = data.get("duration", "weekly") # weekly (6), monthly (26)
    meal_slot = data.get("meal_slot", "lunch") # lunch, dinner, both
    
    if not customer_name or not customer_phone or not delivery_address or not plan_id:
        return jsonify({"success": False, "message": "Please provide all required fields."}), 400
        
    plan = MealPlan.query.get(plan_id)
    if not plan:
        return jsonify({"success": False, "message": "Meal plan not found."}), 404
        
    sub_num = generate_subscription_number()
    while Subscription.query.filter_by(subscription_number=sub_num).first():
        sub_num = generate_subscription_number()
        
    start_dt = date.today() + timedelta(days=1)
    total_meals = 6 if duration == "weekly" else 26
    if meal_slot == "both":
        total_meals *= 2
        
    end_dt = start_dt + timedelta(days=7 if duration == "weekly" else 30)

    sub = Subscription(
        subscription_number=sub_num,
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_email=data.get("customer_email", ""),
        delivery_address=delivery_address,
        delivery_area=delivery_area,
        plan_id=plan.id,
        duration=duration,
        meal_slot=meal_slot,
        start_date=str(start_dt),
        end_date=str(end_dt),
        total_meals=total_meals,
        meals_delivered=0,
        status="active",
        dietary_notes=data.get("dietary_notes", "")
    )
    
    db.session.add(sub)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Subscription started successfully!",
        "subscription_number": sub_num,
        "redirect_url": f"/profile?phone={customer_phone}"
    })


@order_bp.route("/api/subscription/pause", methods=["POST"])
def pause_subscription_date():
    data = request.get_json() or {}
    sub_num = data.get("subscription_number")
    pause_date = data.get("pause_date") # "YYYY-MM-DD"
    
    if not sub_num or not pause_date:
        return jsonify({"success": False, "message": "Subscription number and date are required."}), 400
        
    sub = Subscription.query.filter_by(subscription_number=sub_num).first()
    if not sub:
        return jsonify({"success": False, "message": "Subscription not found."}), 404
        
    paused_dates = sub.get_paused_dates_list()
    if pause_date not in paused_dates:
        paused_dates.append(pause_date)
        sub.paused_dates = ",".join(paused_dates)
        
        # Extend end_date by 1 day
        try:
            curr_end = datetime.strptime(sub.end_date, "%Y-%m-%d").date()
            sub.end_date = str(curr_end + timedelta(days=1))
        except Exception:
            pass
            
        db.session.commit()
        return jsonify({
            "success": True,
            "message": f"Tiffin delivery paused for {pause_date}. Subscription extended by 1 day!",
            "paused_dates": paused_dates,
            "new_end_date": sub.end_date
        })
    else:
        return jsonify({"success": True, "message": "Date is already paused.", "paused_dates": paused_dates})


@order_bp.route("/api/subscription/resume", methods=["POST"])
def resume_subscription_date():
    data = request.get_json() or {}
    sub_num = data.get("subscription_number")
    resume_date = data.get("resume_date")
    
    sub = Subscription.query.filter_by(subscription_number=sub_num).first()
    if not sub:
        return jsonify({"success": False, "message": "Subscription not found."}), 404
        
    paused_dates = sub.get_paused_dates_list()
    if resume_date in paused_dates:
        paused_dates.remove(resume_date)
        sub.paused_dates = ",".join(paused_dates)
        db.session.commit()
        return jsonify({
            "success": True,
            "message": f"Tiffin delivery resumed for {resume_date}.",
            "paused_dates": paused_dates
        })
    return jsonify({"success": False, "message": "Date was not paused."}), 400


@order_bp.route("/donate")
def donate():
    phone = request.args.get("phone", "").strip()
    ngos = NGOPartner.query.filter_by(is_active=True).all()
    total_meals_donated = db.session.query(db.func.sum(NGOPartner.meals_received)).scalar() or 0
    recent_donations = FoodDonation.query.order_by(FoodDonation.created_at.desc()).limit(10).all()

    if phone:
        subscriptions = Subscription.query.filter_by(customer_phone=phone, status="active").all()
    else:
        subscriptions = Subscription.query.filter_by(status="active").limit(3).all()

    return render_template(
        "donate.html",
        ngos=ngos,
        total_meals_donated=total_meals_donated,
        recent_donations=recent_donations,
        subscriptions=subscriptions,
        today_date=str(date.today()),
        phone=phone
    )


@order_bp.route("/api/subscription/donate", methods=["POST"])
def donate_subscription_meal():
    data = request.get_json() or {}
    sub_num = (data.get("subscription_number") or "").strip()
    donate_date = (data.get("donate_date") or str(date.today())).strip()
    ngo_id = data.get("ngo_id")
    notes = (data.get("notes") or "").strip()

    if not sub_num or not ngo_id:
        return jsonify({"success": False, "message": "Subscription number and Nagpur NGO selection are required."}), 400

    sub = Subscription.query.filter_by(subscription_number=sub_num).first()
    if not sub:
        return jsonify({"success": False, "message": "Subscription not found."}), 404

    ngo = NGOPartner.query.get(ngo_id)
    if not ngo:
        return jsonify({"success": False, "message": "Selected NGO partner not found."}), 404

    paused_dates = sub.get_paused_dates_list()
    donated_dates = sub.get_donated_dates_list()

    if donate_date in donated_dates:
        return jsonify({"success": False, "message": f"Your tiffin for {donate_date} has already been transferred to an NGO!"}), 400
    if donate_date in paused_dates:
        return jsonify({"success": False, "message": f"Date {donate_date} is currently paused. Resume it first if you want to transfer that meal to an NGO."}), 400

    don_num = generate_donation_number()
    while FoodDonation.query.filter_by(donation_number=don_num).first():
        don_num = generate_donation_number()

    meals_count = 2 if sub.meal_slot == "both" else 1
    plan_name = sub.plan.name if sub.plan else "Homestyle Tiffin"

    donation = FoodDonation(
        donation_number=don_num,
        donor_name=sub.customer_name,
        donor_phone=sub.customer_phone,
        source_type="subscription_transfer",
        subscription_number=sub.subscription_number,
        ngo_id=ngo.id,
        meal_slot=sub.meal_slot,
        meal_date=donate_date,
        meals_count=meals_count,
        food_description=f"{plan_name} (Transferred to NGO)",
        status="scheduled",
        notes=notes or "Subscriber not eating; meal routed to Nagpur NGO."
    )

    donated_dates.append(donate_date)
    sub.donated_dates = ",".join(donated_dates)
    if sub.meals_delivered < sub.total_meals:
        sub.meals_delivered += meals_count
    ngo.meals_received = (ngo.meals_received or 0) + meals_count

    db.session.add(donation)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Thank you! Your {donate_date} tiffin ({don_num}) will be delivered to {ngo.name} ({ngo.area}, Nagpur)!",
        "donation_number": don_num,
        "ngo_name": ngo.name,
        "donated_dates": donated_dates
    })


@order_bp.route("/api/donation/create", methods=["POST"])
def create_direct_donation():
    data = request.get_json() or {}
    donor_name = (data.get("donor_name") or "").strip()
    donor_phone = (data.get("donor_phone") or "").strip()
    ngo_id = data.get("ngo_id")
    meal_slot = (data.get("meal_slot") or "lunch").strip()
    meal_date = (data.get("meal_date") or str(date.today())).strip()
    meals_count = int(data.get("meals_count") or 1)
    notes = (data.get("notes") or "").strip()

    if not donor_name or not donor_phone or not ngo_id or meals_count < 1:
        return jsonify({"success": False, "message": "Please provide donor name, phone, NGO, and meal count."}), 400

    ngo = NGOPartner.query.get(ngo_id)
    if not ngo:
        return jsonify({"success": False, "message": "Selected NGO partner not found."}), 404

    don_num = generate_donation_number()
    while FoodDonation.query.filter_by(donation_number=don_num).first():
        don_num = generate_donation_number()

    donation = FoodDonation(
        donation_number=don_num,
        donor_name=donor_name,
        donor_phone=donor_phone,
        source_type="direct_sponsor",
        ngo_id=ngo.id,
        meal_slot=meal_slot,
        meal_date=meal_date,
        meals_count=meals_count,
        food_description=f"{meals_count} Homestyle Veg Thali(s) (Sponsored)",
        status="scheduled",
        notes=notes or "Community sponsored tiffin meal for Nagpur NGO."
    )

    ngo.meals_received = (ngo.meals_received or 0) + meals_count
    db.session.add(donation)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Thank you {donor_name}! {meals_count} meal(s) sponsored for {ngo.name} ({don_num}).",
        "donation_number": don_num
    })
