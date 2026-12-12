import sys
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from datetime import date, timedelta
from app import create_app
from app.models import db, MenuItem, MealPlan, Order, OrderItem, Subscription, NGOPartner, FoodDonation

def seed_ngos():
    if NGOPartner.query.count() > 0:
        return
    ngos = [
        NGOPartner(
            name="Asha Kiran Balgruh & Orphanage",
            area="Sitabuldi",
            address="18, Central Bazaar Road, Sitabuldi, Nagpur 440012",
            contact_person="Meera Deshmukh",
            phone="9822011223",
            focus="Orphanage & Children Nutrition",
            meals_received=142,
            is_active=True
        ),
        NGOPartner(
            name="Matoshree Seva Vruddhashram",
            area="Dharampeth",
            address="Plot 12, West High Court Road, Dharampeth, Nagpur 440010",
            contact_person="Prakash Kulkarni",
            phone="9822033445",
            focus="Senior Citizens & Elderly Care Home",
            meals_received=98,
            is_active=True
        ),
        NGOPartner(
            name="Nagpur Annakshetra Community Shelter",
            area="Sadar",
            address="Near Zero Mile Metro Station, Sadar, Nagpur 440001",
            contact_person="Sunita Tidke",
            phone="9822055667",
            focus="Daily Wage Workers & Homeless Shelter",
            meals_received=215,
            is_active=True
        ),
        NGOPartner(
            name="Bal Sanskar Vidyalaya & Hostel",
            area="Manish Nagar",
            address="Sector 4, Besa-Manish Nagar Road, Nagpur 440015",
            contact_person="Rajesh Bawankule",
            phone="9822077889",
            focus="Underprivileged Student Hostel",
            meals_received=84,
            is_active=True
        )
    ]
    for ngo in ngos:
        db.session.add(ngo)
    db.session.commit()

    demo_donations = [
        FoodDonation(
            donation_number="DON-3001",
            donor_name="Rohan Mehta",
            donor_phone="9876543210",
            source_type="subscription_transfer",
            subscription_number="SUB-2001",
            ngo_id=ngos[0].id,
            meal_slot="lunch",
            meal_date=str(date.today() - timedelta(days=1)),
            meals_count=1,
            food_description="Homestyle Daily Thali (Transferred instead of wasting)",
            status="delivered_to_ngo",
            notes="Subscriber was traveling in Nagpur; transferred lunch to orphanage."
        ),
        FoodDonation(
            donation_number="DON-3002",
            donor_name="Ananya Deshpande",
            donor_phone="9890123456",
            source_type="direct_sponsor",
            ngo_id=ngos[1].id,
            meal_slot="dinner",
            meal_date=str(date.today()),
            meals_count=3,
            food_description="3 Homestyle Veg Thalis (Sponsored)",
            status="scheduled",
            notes="Birthday meal sponsorship for senior citizens."
        )
    ]
    for d in demo_donations:
        db.session.add(d)
    db.session.commit()

def seed_database():
    seed_ngos()
    if MenuItem.query.count() > 0:
        print("[INFO] Database already contains data. Skipping re-seed.")
        return
    print("[INFO] Seeding TiffinHub database...")
    
    # 1. Meal Plans
    plans = [
        MealPlan(
            name="Student Budget Dabba",
            slug="student-budget",
            tagline="Economical, Filling & 100% Homestyle",
            description="Perfect for students and young professionals who want wholesome homestyle food without breaking the bank.",
            dietary_type="veg",
            price_per_meal=85.0,
            weekly_price=510.0,
            monthly_price=2040.0,
            savings_pct=15,
            features="3 Fresh Whole Wheat Rotis\n1 Daily Homestyle Sabzi\nDal Fry / Kadhi\nSteamed Jeera Rice\nSpicy Mango Pickle\nFree Doorstep Delivery",
            badge="Student Special",
            image_url="https://images.unsplash.com/photo-1610057099443-fde8c4d50f91?w=800&auto=format&fit=crop&q=80"
        ),
        MealPlan(
            name="Homestyle Daily Thali",
            slug="homestyle-daily",
            tagline="Maa Ke Haath Ka Khana, Every Single Day",
            description="Our signature balanced dabba with 2 sabzis, pure cow ghee phulkas, dal, rice, salad, and a sweet twice a week.",
            dietary_type="veg",
            price_per_meal=120.0,
            weekly_price=720.0,
            monthly_price=2880.0,
            savings_pct=20,
            features="4 Soft Ghee Phulkas\n2 Sabzis (1 Rich Gravy + 1 Dry Veg)\nSpecial Dal Tadka / Dal Makhani\nBasmati Jeera Rice\nFresh Kachumber Salad & Pickle\nSweet of the Day (Twice weekly)",
            badge="Most Popular",
            image_url="https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800&auto=format&fit=crop&q=80"
        ),
        MealPlan(
            name="Royal Deluxe Feast",
            slug="royal-deluxe",
            tagline="The Ultimate Gourmet Indian Dabba",
            description="Indulge in a restaurant-quality feast delivered in 304 food-grade stainless steel dabba. Rotating paneer, kofta & royal curries.",
            dietary_type="veg",
            price_per_meal=175.0,
            weekly_price=1050.0,
            monthly_price=4200.0,
            savings_pct=18,
            features="4 Butter Phulkas or 2 Parathas\nChef's Special Gravy (Shahi Paneer / Malai Kofta)\nSeasonal Veg Dry Fry\nDal Makhani / Panchmel Dal\nFlavored Pulao / Biryani Rice\nDaily Gourmet Sweet & Roasted Papad",
            badge="Chef's Choice",
            image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800&auto=format&fit=crop&q=80"
        ),
        MealPlan(
            name="FitPro High-Protein Dabba",
            slug="fitpro-protein",
            tagline="Calculated Macros & 32g+ Clean Protein",
            description="Designed for gym-goers and fitness enthusiasts. Low oil, multigrain rotis, high-protein cottage cheese or egg whites & sprout salad.",
            dietary_type="fitness",
            price_per_meal=195.0,
            weekly_price=1170.0,
            monthly_price=4680.0,
            savings_pct=12,
            features="3 Oats & Multigrain Rotis\n200g Grilled Paneer Bhurji / Soya Chunks\nOrganic Sprout & Pomegranate Salad\nDouble Protein Yellow Dal\nSteamed Brown Rice\nLow-Fat Curd",
            badge="High Protein (32g)",
            image_url="https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800&auto=format&fit=crop&q=80"
        )
    ]
    
    for plan in plans:
        db.session.add(plan)
    db.session.commit()
    
    # 2. Daily & Weekly Menu Items (Monday - Sunday)
    menus = [
        # Monday
        MenuItem(
            name="Monday Executive Thali",
            category="thali",
            meal_type="lunch",
            day_of_week="monday",
            dietary_type="veg",
            description="4 Soft Ghee Phulkas, Paneer Lababdar, Aloo Gobi Matar, Dal Tadka, Jeera Rice, Gulab Jamun.",
            items_breakdown="4 Phulkas, Paneer Lababdar, Aloo Gobi, Dal Tadka, Rice, Salad, Gulab Jamun",
            calories=640,
            protein_g=22,
            price=130.0,
            image_url="https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800&auto=format&fit=crop&q=80",
            is_today_special=True
        ),
        MenuItem(
            name="Monday Jain Shahi Dabba",
            category="thali",
            meal_type="lunch",
            day_of_week="monday",
            dietary_type="jain",
            description="No onion, no garlic. 4 Phulkas, Paneer Butter Masala (Jain style), Lauki Kofta Curry, Moong Dal Fry, Steamed Rice.",
            items_breakdown="4 Phulkas, Jain Paneer, Lauki Kofta, Moong Dal, Rice, Salad",
            calories=580,
            protein_g=20,
            price=140.0,
            image_url="https://images.unsplash.com/photo-1610057099443-fde8c4d50f91?w=800&auto=format&fit=crop&q=80"
        ),
        MenuItem(
            name="Monday Homestyle Dinner Dabba",
            category="thali",
            meal_type="dinner",
            day_of_week="monday",
            dietary_type="veg",
            description="Light & comforting dinner: 4 Phulkas, Baingan Bharta (smoky roasted), Yellow Masoor Dal, Steamed Rice, Cucumber Raita.",
            items_breakdown="4 Phulkas, Smoky Baingan Bharta, Masoor Dal, Steamed Rice, Raita",
            calories=510,
            protein_g=16,
            price=120.0,
            image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800&auto=format&fit=crop&q=80"
        ),
        
        # Tuesday
        MenuItem(
            name="Tuesday Rajasthani Gatta Special",
            category="thali",
            meal_type="lunch",
            day_of_week="tuesday",
            dietary_type="veg",
            description="Authentic Rajasthani Gatta Curry, Bhindi Do Pyaza, 4 Phulkas, Panchmel Dal, Peas Pulao, Moong Dal Halwa.",
            items_breakdown="4 Phulkas, Gatta Curry, Bhindi Do Pyaza, Panchmel Dal, Peas Pulao, Halwa",
            calories=670,
            protein_g=19,
            price=135.0,
            image_url="https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800&auto=format&fit=crop&q=80",
            is_today_special=True
        ),
        MenuItem(
            name="Tuesday Comfort Dinner",
            category="thali",
            meal_type="dinner",
            day_of_week="tuesday",
            dietary_type="veg",
            description="Moong Dal Khichdi with Pure Cow Ghee, Kadhi Pakora, Roasted Papad, Aloo Jeera Fry, Garlic Chutney.",
            items_breakdown="Ghee Khichdi, Gujarati/Punjabi Kadhi, Aloo Jeera, Papad, Chutney",
            calories=530,
            protein_g=17,
            price=115.0,
            image_url="https://images.unsplash.com/photo-1610057099443-fde8c4d50f91?w=800&auto=format&fit=crop&q=80"
        ),

        # Wednesday
        MenuItem(
            name="Wednesday Punjabi Chole & Kulcha Feast",
            category="thali",
            meal_type="lunch",
            day_of_week="wednesday",
            dietary_type="veg",
            description="Amritsari Pindi Chole, Paneer Bhurji, 3 Whole Wheat Kulchas/Phulkas, Jeera Rice, Boondi Raita, Sweet Kheer.",
            items_breakdown="3 Kulchas, Amritsari Chole, Paneer Bhurji, Jeera Rice, Boondi Raita, Kheer",
            calories=690,
            protein_g=25,
            price=140.0,
            image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800&auto=format&fit=crop&q=80",
            is_today_special=True
        ),
        MenuItem(
            name="Wednesday Homestyle Chicken Curry Dabba",
            category="thali",
            meal_type="lunch",
            day_of_week="wednesday",
            dietary_type="non_veg",
            description="Tariwala Desi Chicken Curry (3 pcs), 4 Phulkas, Steamed Rice, Egg Curry / Boiled Egg, Salad & Mint Chutney.",
            items_breakdown="4 Phulkas, Tariwala Chicken, Steamed Rice, Boiled Egg, Onion Salad",
            calories=710,
            protein_g=38,
            price=180.0,
            image_url="https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=800&auto=format&fit=crop&q=80"
        ),

        # Thursday
        MenuItem(
            name="Thursday Palak Paneer & Dal Makhani Thali",
            category="thali",
            meal_type="lunch",
            day_of_week="thursday",
            dietary_type="veg",
            description="Creamy Palak Paneer, Slow-cooked Dal Makhani, 4 Butter Phulkas, Steamed Basmati Rice, Rasgulla.",
            items_breakdown="4 Phulkas, Palak Paneer, Dal Makhani, Basmati Rice, Rasgulla",
            calories=650,
            protein_g=23,
            price=135.0,
            image_url="https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800&auto=format&fit=crop&q=80"
        ),
        MenuItem(
            name="Thursday Jain Shahi Rajma Dabba",
            category="thali",
            meal_type="lunch",
            day_of_week="thursday",
            dietary_type="jain",
            description="Jain Kashmiri Rajma (No onion, no garlic), Aloo Simla Mirch, 4 Phulkas, Jeera Rice, Fresh Curd.",
            items_breakdown="4 Phulkas, Jain Rajma, Aloo Capsicum, Jeera Rice, Curd",
            calories=590,
            protein_g=21,
            price=130.0,
            image_url="https://images.unsplash.com/photo-1610057099443-fde8c4d50f91?w=800&auto=format&fit=crop&q=80"
        ),

        # Friday
        MenuItem(
            name="Friday Deluxe Dum Biryani & Mirchi Ka Salan",
            category="thali",
            meal_type="lunch",
            day_of_week="friday",
            dietary_type="veg",
            description="Hyderabadi Veg Dum Biryani, Mirchi Ka Salan, 2 Phulkas, Paneer Butter Masala, Veg Raita, Gulab Jamun.",
            items_breakdown="Veg Dum Biryani, Mirchi Ka Salan, 2 Phulkas, Paneer Makhani, Raita, Gulab Jamun",
            calories=720,
            protein_g=22,
            price=150.0,
            image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800&auto=format&fit=crop&q=80",
            is_today_special=True
        ),
        MenuItem(
            name="Friday Butter Chicken Dabba",
            category="thali",
            meal_type="dinner",
            day_of_week="friday",
            dietary_type="non_veg",
            description="Creamy Delhi-style Butter Chicken, Dal Makhani, 4 Butter Phulkas, Jeera Rice, Roasted Papad.",
            items_breakdown="4 Butter Phulkas, Butter Chicken, Dal Makhani, Jeera Rice, Papad",
            calories=760,
            protein_g=39,
            price=190.0,
            image_url="https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=800&auto=format&fit=crop&q=80"
        ),

        # Saturday
        MenuItem(
            name="Saturday Gujarati Thali Treat",
            category="thali",
            meal_type="lunch",
            day_of_week="saturday",
            dietary_type="veg",
            description="Sev Tameta Nu Shaak, Gujarati Sweet-Sour Kadhi, 4 Phulkas, Moong Dal Khichdi, Khaman Dhokla, Shrikhand.",
            items_breakdown="4 Phulkas, Sev Tameta, Gujarati Kadhi, Khichdi, Dhokla, Shrikhand",
            calories=630,
            protein_g=18,
            price=140.0,
            image_url="https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800&auto=format&fit=crop&q=80",
            is_today_special=True
        ),

        # Sunday
        MenuItem(
            name="Sunday Royal Maharashtrian Feast",
            category="thali",
            meal_type="lunch",
            day_of_week="sunday",
            dietary_type="veg",
            description="Puran Poli with Ghee & Katachi Amti, Matar Paneer, 2 Chapatis, Masale Bhat, Koshimbir, Kurdai.",
            items_breakdown="2 Puran Polis, Katachi Amti, Matar Paneer, 2 Chapatis, Masale Bhat, Koshimbir",
            calories=750,
            protein_g=20,
            price=160.0,
            image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800&auto=format&fit=crop&q=80",
            is_today_special=True
        ),

        # Daily Fitness Item (Available all days)
        MenuItem(
            name="FitPro Power Protein Dabba",
            category="thali",
            meal_type="both",
            day_of_week="all",
            dietary_type="fitness",
            description="3 Oats-Multigrain Rotis, 200g Paneer Bhurji / Soya chunks, Sprout & Peanut Salad, Yellow Moong Dal, Steamed Brown Rice.",
            items_breakdown="3 Multigrain Rotis, 200g Paneer Bhurji, Sprout Salad, Moong Dal, Brown Rice",
            calories=580,
            protein_g=34,
            price=170.0,
            image_url="https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800&auto=format&fit=crop&q=80"
        ),

        # Add-ons
        MenuItem(
            name="Extra Whole Wheat Phulkas (Set of 2)",
            category="addon",
            meal_type="both",
            day_of_week="all",
            dietary_type="veg",
            description="Tawa-hot whole wheat chapatis brushed with pure cow ghee.",
            items_breakdown="2 Ghee Phulkas",
            calories=140,
            protein_g=5,
            price=20.0,
            image_url="https://images.unsplash.com/photo-1610057099443-fde8c4d50f91?w=800&auto=format&fit=crop&q=80"
        ),
        MenuItem(
            name="Spiced Masala Chaas (300ml)",
            category="addon",
            meal_type="both",
            day_of_week="all",
            dietary_type="veg",
            description="Chilled churned buttermilk with roasted cumin, mint, green chili & black salt.",
            items_breakdown="300ml Chilled Masala Buttermilk",
            calories=60,
            protein_g=4,
            price=25.0,
            image_url="https://images.unsplash.com/photo-1556881286-fc6915169721?w=800&auto=format&fit=crop&q=80"
        ),
        MenuItem(
            name="Fresh Thick Dahi / Curd (150g)",
            category="addon",
            meal_type="both",
            day_of_week="all",
            dietary_type="veg",
            description="Homestyle thick whole milk set curd.",
            items_breakdown="150g Fresh Dahi",
            calories=110,
            protein_g=6,
            price=25.0,
            image_url="https://images.unsplash.com/photo-1488477181946-6428a0291777?w=800&auto=format&fit=crop&q=80"
        ),
        MenuItem(
            name="Hot Gulab Jamun (2 Pcs)",
            category="addon",
            meal_type="both",
            day_of_week="all",
            dietary_type="veg",
            description="Melt-in-mouth mawa gulab jamuns soaked in saffron cardamom syrup.",
            items_breakdown="2 Saffron Gulab Jamuns",
            calories=220,
            protein_g=4,
            price=35.0,
            image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800&auto=format&fit=crop&q=80"
        )
    ]
    
    for item in menus:
        db.session.add(item)
    db.session.commit()
    
    # 3. Seed Sample Orders for Tracking Demos
    demo_orders = [
        Order(
            order_number="TF-1001",
            customer_name="Aarav Sharma",
            customer_email="aarav@example.com",
            customer_phone="9876543210",
            delivery_address="Flat 402, Sunshine Heights, WHC Road",
            delivery_area="Dharampeth",
            pincode="440010",
            landmark="Near Shankar Nagar Square",
            delivery_slot="lunch",
            delivery_date=str(date.today()),
            special_instructions="Please ring bell twice and make dal less spicy.",
            order_type="single",
            payment_method="upi",
            payment_status="paid",
            status="cooking",
            subtotal=260.0,
            delivery_fee=0.0,
            total_amount=260.0
        ),
        Order(
            order_number="TF-1002",
            customer_name="Pooja Kulkarni",
            customer_email="pooja@example.com",
            customer_phone="9823456789",
            delivery_address="Tower B-904, MIHAN SEZ Tech Park",
            delivery_area="MIHAN",
            pincode="441108",
            landmark="Near Infocepts Campus",
            delivery_slot="lunch",
            delivery_date=str(date.today()),
            special_instructions="Call when rider arrives at security gate.",
            order_type="single",
            payment_method="cod",
            payment_status="pending",
            status="out_for_delivery",
            subtotal=170.0,
            delivery_fee=30.0,
            total_amount=200.0
        ),
        Order(
            order_number="TF-1003",
            customer_name="Vikram Joshi",
            customer_email="vikram@example.com",
            customer_phone="9765432109",
            delivery_address="Villa 14, Green Meadows, Civil Lines",
            delivery_area="Civil Lines",
            pincode="440001",
            landmark="Behind Maharajbagh Zoo",
            delivery_slot="lunch",
            delivery_date=str(date.today() - timedelta(days=1)),
            order_type="single",
            payment_method="upi",
            payment_status="paid",
            status="delivered",
            subtotal=310.0,
            delivery_fee=0.0,
            total_amount=310.0
        )
    ]
    
    for o in demo_orders:
        db.session.add(o)
    db.session.commit()
    
    # Add items to demo orders
    items_map = [
        (demo_orders[0].id, "Monday Executive Thali", 2, 130.0),
        (demo_orders[1].id, "FitPro Power Protein Dabba", 1, 170.0),
        (demo_orders[2].id, "Royal Deluxe Feast", 1, 175.0),
        (demo_orders[2].id, "Hot Gulab Jamun (2 Pcs)", 2, 35.0),
        (demo_orders[2].id, "Spiced Masala Chaas (300ml)", 2, 25.0)
    ]
    for oid, iname, qty, pr in items_map:
        db.session.add(OrderItem(
            order_id=oid,
            item_name=iname,
            item_type="menu_item",
            quantity=qty,
            price=pr,
            total_price=qty * pr
        ))
    db.session.commit()
    
    # 4. Seed Demo Subscription
    demo_sub = Subscription(
        subscription_number="SUB-2001",
        customer_name="Rohan Mehta",
        customer_phone="9876543210",
        customer_email="rohan.m@example.com",
        delivery_address="Flat 201, Green Acre Society",
        delivery_area="Manish Nagar",
        plan_id=plans[1].id, # Homestyle Daily Thali
        duration="monthly",
        meal_slot="lunch",
        start_date=str(date.today() - timedelta(days=5)),
        end_date=str(date.today() + timedelta(days=22)),
        total_meals=26,
        meals_delivered=5,
        status="active",
        paused_dates=str(date.today() + timedelta(days=2)), # Paused day after tomorrow
        dietary_notes="Medium spice, strictly whole wheat phulkas without excess oil."
    )
    db.session.add(demo_sub)
    db.session.commit()
    
    print("[SUCCESS] Database successfully seeded with rich menu items, plans, demo orders and subscription!")

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed_database()
