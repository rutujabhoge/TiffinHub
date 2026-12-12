import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import json
from datetime import date, timedelta
from app import create_app
from app.models import db, Order, Subscription, NGOPartner, FoodDonation

def run_tests():
    print("=" * 60)
    print("🧪 Running TiffinHub Comprehensive Test Suite")
    print("=" * 60)
    
    app = create_app()
    client = app.test_client()
    passed = 0
    total = 0

    def assert_test(condition, name):
        nonlocal passed, total
        total += 1
        if condition:
            passed += 1
            print(f"  [PASS] {name}")
        else:
            print(f"  [FAIL] {name}")
            raise AssertionError(f"Test failed: {name}")

    with app.app_context():
        # 1. Page Routes
        print("\n--- Testing HTTP Page Endpoints ---")
        routes = [
            ("/", "Home page"),
            ("/menu", "Weekly menu page"),
            ("/menu?day=monday&meal=lunch&diet=veg", "Menu with day & dietary filter"),
            ("/plans", "Subscription plans page"),
            ("/checkout", "Cart checkout page"),
            ("/checkout?plan_id=1", "Plan subscription checkout page"),
            ("/track", "Track order search page"),
            ("/track?order_number=TF-1001", "Live order tracking TF-1001"),
            ("/profile", "My Dabba customer portal"),
            ("/profile?phone=9876543210", "Profile with phone lookup"),
            ("/donate", "NGO Tiffin Transfer & Donation page"),
            ("/about", "About Us page"),
            ("/contact", "Contact page"),
            ("/admin/", "Admin dashboard"),
            ("/admin/orders", "Admin orders dispatch page"),
            ("/admin/menu", "Admin menu editor"),
            ("/admin/subscriptions", "Admin subscribers list"),
            ("/admin/donations", "Admin NGO donations list")
        ]
        for url, desc in routes:
            res = client.get(url)
            assert_test(res.status_code == 200, f"GET {url} ({desc}) -> HTTP 200")

        # 2. Chatbot API Tests
        print("\n--- Testing TiffinBot Conversational AI API ---")
        chat_queries = [
            ("What is in today's menu?", "today_menu", "Today's Menu query"),
            ("Show me Jain food options", "dietary_query", "Jain dietary filter"),
            ("What are your monthly plans and pricing?", "plans_query", "Plans & pricing query"),
            ("Track order TF-1001", "order_tracking", "Order tracking TF-1001"),
            ("If I am not eating today can I transfer my tiffin to an NGO?", "ngo_donation", "NGO tiffin transfer query"),
            ("How do I pause my dabba tomorrow?", "pause_policy", "Subscription pause policy"),
            ("Which areas do you deliver to in Nagpur?", "delivery_info", "Delivery areas query"),
            ("Hello there!", "greeting", "Friendly greeting")
        ]
        for query, expected_intent, desc in chat_queries:
            res = client.post("/api/chat", json={"message": query, "session_id": "test_session"})
            assert_test(res.status_code == 200, f"POST /api/chat '{query}' status 200")
            data = res.get_json()
            assert_test(data.get("success") is True, f"'{desc}' returns success True")
            assert_test(data.get("intent") == expected_intent, f"'{desc}' matches intent '{expected_intent}'")
            assert_test(len(data.get("reply", "")) > 10, f"'{desc}' returns helpful non-empty reply")

        # Suggestions endpoint
        res = client.get("/api/chat/suggestions")
        assert_test(res.status_code == 200, "GET /api/chat/suggestions -> 200")
        assert_test(len(res.get_json().get("suggestions", [])) >= 4, "Chatbot returns at least 4 quick suggestion chips")

        # 3. Order Placement API Test
        print("\n--- Testing Single Order Placement API ---")
        order_payload = {
            "customer_name": "Test Customer",
            "customer_phone": "9998887776",
            "customer_email": "test@example.com",
            "delivery_area": "Dharampeth",
            "delivery_address": "Flat 101, Test Residency",
            "pincode": "440010",
            "delivery_slot": "lunch",
            "payment_method": "cod",
            "special_instructions": "Make less spicy please",
            "items": [
                {"name": "Monday Executive Thali", "price": 130.0, "quantity": 1, "type": "thali"},
                {"name": "Spiced Masala Chaas (300ml)", "price": 25.0, "quantity": 2, "type": "addon"}
            ]
        }
        res = client.post("/api/order/create", json=order_payload)
        assert_test(res.status_code == 200, "POST /api/order/create -> HTTP 200")
        data = res.get_json()
        assert_test(data.get("success") is True, "Order creation success True")
        order_num = data.get("order_number")
        assert_test(order_num.startswith("TF-"), f"Generated valid order number: {order_num}")

        # Verify tracking the newly created order
        track_res = client.get(f"/api/order/track/{order_num}")
        assert_test(track_res.status_code == 200, f"GET /api/order/track/{order_num} -> HTTP 200")
        track_data = track_res.get_json()
        assert_test(track_data["order"]["customer_name"] == "Test Customer", "Tracked order customer matches")
        assert_test(track_data["order"]["total_amount"] == 180.0 + 30.0, "Total amount includes delivery fee (subtotal < 300)")

        # 4. Subscription Pause & Resume API Test
        print("\n--- Testing Subscription Pause & Resume API ---")
        test_sub = Subscription.query.filter_by(subscription_number="SUB-2001").first()
        assert_test(test_sub is not None, "Demo subscription SUB-2001 exists")
        
        target_pause_date = str(date.today() + timedelta(days=4))
        pause_res = client.post("/api/subscription/pause", json={
            "subscription_number": "SUB-2001",
            "pause_date": target_pause_date
        })
        assert_test(pause_res.status_code == 200, "POST /api/subscription/pause -> HTTP 200")
        assert_test(target_pause_date in pause_res.get_json().get("paused_dates", []), "Target date added to paused dates")

        resume_res = client.post("/api/subscription/resume", json={
            "subscription_number": "SUB-2001",
            "resume_date": target_pause_date
        })
        assert_test(resume_res.status_code == 200, "POST /api/subscription/resume -> HTTP 200")
        assert_test(target_pause_date not in resume_res.get_json().get("paused_dates", []), "Target date removed from paused dates")

        # 5. NGO Meal Transfer & Direct Donation API Tests
        print("\n--- Testing NGO Food Transfer & Donation APIs ---")
        ngo = NGOPartner.query.first()
        assert_test(ngo is not None, "At least one Nagpur NGO partner is seeded")
        initial_meals = ngo.meals_received

        donate_date = str(date.today() + timedelta(days=5))
        donate_res = client.post("/api/subscription/donate", json={
            "subscription_number": "SUB-2001",
            "ngo_id": ngo.id,
            "donate_date": donate_date,
            "notes": "Not eating lunch today, transfer to NGO"
        })
        assert_test(donate_res.status_code == 200, "POST /api/subscription/donate -> HTTP 200")
        donate_json = donate_res.get_json()
        assert_test(donate_json.get("success") is True, "Subscription meal transferred to NGO")
        assert_test(donate_date in donate_json.get("donated_dates", []), "Donated date recorded on subscription")

        sponsor_res = client.post("/api/donation/create", json={
            "donor_name": "Test Donor",
            "donor_phone": "9888777666",
            "ngo_id": ngo.id,
            "meals_count": 2,
            "meal_slot": "dinner"
        })
        assert_test(sponsor_res.status_code == 200, "POST /api/donation/create -> HTTP 200")
        assert_test(sponsor_res.get_json().get("success") is True, "Direct meal sponsorship created")

        db.session.refresh(ngo)
        assert_test(ngo.meals_received == initial_meals + 3, "NGO meals_received counter incremented accurately")

        don_record = FoodDonation.query.filter_by(donation_number=donate_json.get("donation_number")).first()
        assert_test(don_record is not None, "FoodDonation record saved in DB")
        don_status_res = client.post(f"/admin/donation/{don_record.id}/status", json={"status": "delivered_to_ngo"})
        assert_test(don_status_res.status_code == 200, "Admin updates NGO donation status to delivered_to_ngo")

        # 6. Admin Menu Toggle & Order Status Update
        print("\n--- Testing Admin Status Updates ---")
        toggle_res = client.post("/admin/menu/1/toggle")
        assert_test(toggle_res.status_code == 200, "POST /admin/menu/1/toggle -> HTTP 200")

        # Update order status
        update_res = client.post(f"/admin/order/{data.get('order_id')}/status", json={"status": "cooking"})
        assert_test(update_res.status_code == 200, "Update status to 'cooking' -> HTTP 200")

    print("\n" + "=" * 60)
    print(f"🎉 All {passed}/{total} tests PASSED successfully!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
