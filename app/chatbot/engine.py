import re
import os
import json
from datetime import datetime, date
import requests
from flask import current_app
from app.models import MenuItem, MealPlan, Order, Subscription, NGOPartner, FoodDonation, db

class ChatbotEngine:
    """
    Intelligent Conversational Engine for TiffinHub.
    Combines rule-based natural language intent classification with live database queries
    and optional Gemini LLM generative fallback.
    """
    
    DAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    
    @classmethod
    def get_quick_suggestions(cls):
        """Returns standard starter suggestion chips."""
        return [
            {"label": "🍲 Today's Menu", "query": "What is in today's menu?"},
            {"label": "📦 View Meal Plans", "query": "Show me subscription plans"},
            {"label": "🚚 Track My Order", "query": "Track my order"},
            {"label": "🌿 Jain Food Options", "query": "Do you have Jain food?"},
            {"label": "🤝 Transfer Tiffin to NGO", "query": "How can I transfer my tiffin to an NGO?"},
            {"label": "⏸️ How to Pause Meals?", "query": "How do I pause my subscription?"},
            {"label": "📍 Delivery Areas", "query": "Which areas do you deliver to?"}
        ]
        
    @classmethod
    def process_message(cls, user_message: str, session_id: str = "default") -> dict:
        text = (user_message or "").strip().lower()
        if not text:
            return {
                "reply": "Hello! I am **TiffinBot**, your personal meal assistant. Ask me about today's menu, subscription plans, order tracking, or delivery areas!",
                "intent": "greeting",
                "action_buttons": [{"label": "View Menu", "url": "/menu"}, {"label": "Explore Plans", "url": "/plans"}],
                "quick_chips": cls.get_quick_suggestions()
            }
            
        # 1. Greetings
        if re.search(r'\b(hi|hello|hey|namaste|good morning|good evening|good afternoon)\b', text):
            return {
                "reply": "🙏 **Namaste! Welcome to TiffinHub!**\n\nI can help you with:\n- Today's fresh Lunch & Dinner thalis\n- Student, Homestyle & Fitness subscription plans\n- Tracking an existing order (`TF-1001`)\n- Pausing your meals when traveling\n\nHow can I serve you today?",
                "intent": "greeting",
                "action_buttons": [
                    {"label": "Explore Today's Menu", "url": "/menu"},
                    {"label": "Compare Plans", "url": "/plans"}
                ],
                "quick_chips": [
                    {"label": "🍲 Today's Lunch Menu", "query": "What's in today's lunch?"},
                    {"label": "🍱 Monthly Plans", "query": "How much for a monthly plan?"},
                    {"label": "🚚 Track Order", "query": "Track order TF-1001"}
                ]
            }

        # 2. Today's Menu / What's to eat
        if any(k in text for k in ["today's menu", "todays menu", "today menu", "what is today", "what's for lunch", "what's for dinner", "lunch menu", "dinner menu", "menu for today", "special today"]):
            today_weekday = cls.DAY_NAMES[date.today().weekday()]
            day_display = today_weekday.capitalize()
            
            # Fetch items for today or 'all'
            items = MenuItem.query.filter(
                (MenuItem.day_of_week == today_weekday) | (MenuItem.day_of_week == "all"),
                MenuItem.is_available == True
            ).all()
            
            if not items:
                items = MenuItem.query.filter_by(is_available=True).limit(4).all()
                
            lunch_items = [it for it in items if it.meal_type in ["lunch", "both"]]
            dinner_items = [it for it in items if it.meal_type in ["dinner", "both"]]
            
            reply_lines = [f"🍛 **Here is Today's Fresh Menu ({day_display}):**\n"]
            
            if lunch_items:
                reply_lines.append("**🌞 Lunch Thali Options (12:00 PM – 1:30 PM):**")
                for it in lunch_items:
                    diet_badge = "🟢 Veg" if it.dietary_type == "veg" else ("🟡 Jain" if it.dietary_type == "jain" else ("🔵 Fitness" if it.dietary_type == "fitness" else "🔴 Non-Veg"))
                    reply_lines.append(f"• **{it.name}** ({diet_badge}) - **₹{it.price:.0f}**\n  _{it.description}_")
                reply_lines.append("")
                
            if dinner_items:
                reply_lines.append("**🌙 Dinner Thali Options (7:30 PM – 9:00 PM):**")
                for it in dinner_items:
                    diet_badge = "🟢 Veg" if it.dietary_type == "veg" else ("🟡 Jain" if it.dietary_type == "jain" else ("🔵 Fitness" if it.dietary_type == "fitness" else "🔴 Non-Veg"))
                    reply_lines.append(f"• **{it.name}** ({diet_badge}) - **₹{it.price:.0f}**\n  _{it.description}_")
                    
            reply_lines.append("\n_All thalis are prepared fresh with pure cow ghee & whole wheat chapatis._")
            
            return {
                "reply": "\n".join(reply_lines),
                "intent": "today_menu",
                "action_buttons": [
                    {"label": "Order on Menu Page", "url": "/menu"},
                    {"label": "View Weekly Schedule", "url": "/menu"}
                ],
                "quick_chips": [
                    {"label": "🌿 Jain Menu Options", "query": "Show Jain menu"},
                    {"label": "💪 High Protein Diet", "query": "Do you have high protein diet?"},
                    {"label": "📦 Subscribe Weekly", "query": "How to get weekly tiffin?"}
                ]
            }

        # 3. Dietary Filter (Jain, Sattvic, Veg, Non-Veg, High-Protein)
        if any(k in text for k in ["jain", "sattvic", "no onion", "no garlic", "pure veg", "non veg", "protein", "fitness", "gym"]):
            dietary_target = "veg"
            if "jain" in text or "no onion" in text or "no garlic" in text or "sattvic" in text:
                dietary_target = "jain"
            elif "protein" in text or "fitness" in text or "gym" in text:
                dietary_target = "fitness"
            elif "non veg" in text or "chicken" in text or "egg" in text:
                dietary_target = "non_veg"
                
            items = MenuItem.query.filter_by(dietary_type=dietary_target, is_available=True).all()
            
            if dietary_target == "jain":
                intro = "🌿 **100% Authentic Jain / Sattvic Meals**\nPrepared in a dedicated kitchen section with **zero onion, garlic, or root vegetables**, using pure Himalayan pink salt and fresh herbs."
            elif dietary_target == "fitness":
                intro = "💪 **High-Protein / Fitness Diet Dabbas**\nCalculated macros with 30g+ protein per meal! Includes low-oil paneer/soya/egg whites, multigrain rotis, and protein sprout salad."
            elif dietary_target == "non_veg":
                intro = "🍗 **Non-Veg Dabba Delights**\nCooked with halal-certified chicken and farm-fresh eggs on designated days (Wednesdays, Fridays & Sundays), strictly packaged in separate containers."
            else:
                intro = "🌱 **Pure Vegetarian Homestyle Meals**\nWholesome homestyle cooking with zero preservatives and fresh market vegetables."

            reply_lines = [intro, "\n**Recommended Options:**"]
            if items:
                for it in items[:4]:
                    reply_lines.append(f"• **{it.name}** — ₹{it.price:.0f}\n  _{it.description}_")
            else:
                reply_lines.append("• Available daily on request in our customized meal plans!")
                
            return {
                "reply": "\n".join(reply_lines),
                "intent": "dietary_query",
                "action_buttons": [
                    {"label": "See All Menu Items", "url": "/menu"},
                    {"label": "Choose a Meal Plan", "url": "/plans"}
                ],
                "quick_chips": [
                    {"label": "🍲 Today's Menu", "query": "What's in today's menu?"},
                    {"label": "📦 View Fitness Plan", "query": "Show fitness meal plan"}
                ]
            }

        # 4. Meal Plans / Subscription Pricing
        if re.search(r'\b(plan|plans|subscription|subscriptions|weekly|monthly|price|pricing|cost|how much|rates?)\b', text):
            plans = MealPlan.query.filter_by(is_active=True).all()
            reply_lines = ["📦 **TiffinHub Subscription Plans & Savings:**\n"]
            for p in plans:
                features_snippet = ", ".join(p.to_dict()["features"][:2])
                reply_lines.append(
                    f"⭐ **{p.name}** ({p.badge or 'Popular'})\n"
                    f"• **₹{p.price_per_meal:.0f}** / meal\n"
                    f"• Weekly (6 meals): **₹{p.weekly_price:.0f}**\n"
                    f"• Monthly (26 meals): **₹{p.monthly_price:.0f}** (Save {p.savings_pct}%!)\n"
                    f"• Includes: _{features_snippet}_\n"
                )
            reply_lines.append("💡 *You can select Lunch, Dinner, or Both. You can also pause any day with zero penalty!*")
            return {
                "reply": "\n".join(reply_lines),
                "intent": "plans_query",
                "action_buttons": [
                    {"label": "Compare All Plans", "url": "/plans"},
                    {"label": "Subscribe Now", "url": "/plans"}
                ],
                "quick_chips": [
                    {"label": "⏸️ How to Pause Days?", "query": "How do I pause meals?"},
                    {"label": "📍 Check Delivery Areas", "query": "Where do you deliver?"}
                ]
            }

        # 5. Order Tracking
        order_match = re.search(r'(?:tf|order)[\s#-]*(\d+)', text, re.IGNORECASE)
        if order_match or "track" in text or "status" in text or "where is my" in text:
            if order_match:
                order_num = f"TF-{order_match.group(1)}"
                order = Order.query.filter_by(order_number=order_num).first()
                if not order:
                    # Try raw number or ID
                    order = Order.query.filter(Order.id == int(order_match.group(1))).first()
                    
                if order:
                    status_emojis = {
                        "placed": "📝 Placed (Order received in kitchen)",
                        "cooking": "👨‍🍳 Cooking (Freshly preparing your dabba)",
                        "out_for_delivery": "🛵 Out for Delivery (Rider is on the way!)",
                        "delivered": "✅ Delivered (Enjoy your meal!)",
                        "cancelled": "❌ Cancelled"
                    }
                    items_str = ", ".join([f"{it.item_name} (x{it.quantity})" for it in order.items]) or "Homestyle Meal"
                    reply = (
                        f"📦 **Order Status for #{order.order_number}:**\n\n"
                        f"• **Customer**: {order.customer_name}\n"
                        f"• **Status**: **{status_emojis.get(order.status, order.status)}**\n"
                        f"• **Meal Slot**: {order.delivery_slot.capitalize()} ({order.delivery_date})\n"
                        f"• **Delivery Address**: {order.delivery_area}, {order.delivery_address}\n"
                        f"• **Items**: {items_str}\n"
                        f"• **Total**: ₹{order.total_amount:.0f} ({order.payment_method.upper()})"
                    )
                    return {
                        "reply": reply,
                        "intent": "order_tracking",
                        "action_buttons": [
                            {"label": "View Live Tracker", "url": f"/track?order_number={order.order_number}"}
                        ],
                        "quick_chips": [
                            {"label": "🍲 Today's Menu", "query": "What's in today's menu?"},
                            {"label": "📞 Contact Support", "query": "How to contact support?"}
                        ]
                    }
                else:
                    return {
                        "reply": f"🔍 I could not find an order matching **{order_num}**. Please check the order number or view your active orders in the tracking portal.",
                        "intent": "order_tracking_not_found",
                        "action_buttons": [{"label": "Open Order Tracker", "url": "/track"}],
                        "quick_chips": [{"label": "Try TF-1001", "query": "Track order TF-1001"}]
                    }
            else:
                return {
                    "reply": "🚚 **To track your meal delivery**, please provide your Order Number (e.g. `TF-1001` or `1001`).\n\nYou can also visit the live tracking page to search by order ID or phone number.",
                    "intent": "order_tracking_prompt",
                    "action_buttons": [{"label": "Go to Tracking Page", "url": "/track"}],
                    "quick_chips": [
                        {"label": "Track Demo Order TF-1001", "query": "Track order TF-1001"},
                        {"label": "Track Demo Order TF-1002", "query": "Track order TF-1002"}
                    ]
                }

        # 6. NGO Food Donation & Tiffin Transfer (When user is not eating today's tiffin)
        if re.search(r'\b(ngo|ngos|donate|donation|transfer|not eating|waste|charity|share meal|orphanage|shelter)\b', text):
            ngos = NGOPartner.query.filter_by(is_active=True).all()
            total_meals = sum((n.meals_received or 0) for n in ngos)
            ngo_lines = "\n".join([f"• **{n.name}** ({n.area}) — _{n.focus}_ ({n.meals_received} meals received)" for n in ngos[:4]])
            return {
                "reply": (
                    "🤝 **Transfer Today's Tiffin to a Nagpur NGO (Zero Food Waste!):**\n\n"
                    "Not eating your tiffin today? Instead of wasting it, you can route today's meal straight to a verified Nagpur NGO!\n\n"
                    "**How it works:**\n"
                    "1. Open **[My Dabba / Transfer Portal](/profile)** or the **[Donate Meal Hub](/donate)**\n"
                    "2. Select your Nagpur partner NGO and click **Transfer Today's Tiffin to NGO**\n"
                    "3. Our rider picks up / routes your fresh meal directly to the shelter!\n\n"
                    f"**Our Nagpur NGO Partners ({total_meals} Meals Shared So Far):**\n"
                    f"{ngo_lines}"
                ),
                "intent": "ngo_donation",
                "action_buttons": [
                    {"label": "Transfer Today's Tiffin", "url": "/profile"},
                    {"label": "NGO Donation Hub", "url": "/donate"}
                ],
                "quick_chips": [
                    {"label": "⏸️ How to Pause Meals?", "query": "How do I pause my subscription?"},
                    {"label": "🍲 Today's Menu", "query": "What's in today's menu?"}
                ]
            }

        # 7. Pause / Resume Subscription
        if any(k in text for k in ["pause", "skip", "vacation", "holiday", "resume", "stop tiffin", "cancel tomorrow"]):
            return {
                "reply": (
                    "⏸️ **Flexible Pause & Resume Policy:**\n\n"
                    "Going out of station or have a party? You can pause your tiffin anytime!\n\n"
                    "1. Visit the **[Manage Subscription Portal](/profile)**\n"
                    "2. Enter your registered phone number or subscription ID\n"
                    "3. Select the dates you want to pause (must be set before **10:00 PM** for the next day's lunch)\n"
                    "4. Paused meals are **never lost** — your subscription validity automatically extends by the exact number of skipped days!\n"
                ),
                "intent": "pause_policy",
                "action_buttons": [
                    {"label": "Manage / Pause Tiffin", "url": "/profile"}
                ],
                "quick_chips": [
                    {"label": "📦 View Plans", "query": "Show subscription plans"},
                    {"label": "📞 Support Contact", "query": "Support contact"}
                ]
            }

        # 7. Delivery Areas & Timings
        if any(k in text for k in ["area", "location", "deliver", "pincode", "where", "timing", "time slot", "reach"]):
            areas = ", ".join(current_app.config.get("SERVICEABLE_AREAS", []))
            return {
                "reply": (
                    "📍 **Delivery Areas & Meal Timings:**\n\n"
                    f"**Serving Areas:**\n{areas}\n\n"
                    "**Delivery Time Slots:**\n"
                    "• **🌞 Lunch Slot:** 12:00 PM – 01:30 PM (Orders/cut-off: by 10:00 AM)\n"
                    "• **🌙 Dinner Slot:** 07:30 PM – 09:00 PM (Orders/cut-off: by 05:00 PM)\n\n"
                    "_All meals are delivered in insulated thermal bags to ensure piping-hot food at your doorstep._"
                ),
                "intent": "delivery_info",
                "action_buttons": [
                    {"label": "Explore Menu", "url": "/menu"},
                    {"label": "Order Now", "url": "/menu"}
                ],
                "quick_chips": [
                    {"label": "🍲 Today's Menu", "query": "What's in today's menu?"},
                    {"label": "📦 View Plans", "query": "Show plans"}
                ]
            }

        # 8. Hygiene & Packaging
        if any(k in text for k in ["hygiene", "package", "packaging", "clean", "oil", "quality", "stainless", "box"]):
            return {
                "reply": (
                    "✨ **Hygiene & Packaging Standards:**\n\n"
                    "• **304 Food-Grade Stainless Steel / Eco-Containers**: No single-use harmful plastics. Microwave safe and spill-proof.\n"
                    "• **Kitchen Standards**: ISO-standard sanitization, hairnets, gloves, and RO purified water for all cooking.\n"
                    "• **Healthy Cooking**: Minimal oil, cold-pressed mustard/groundnut oil, whole wheat rotis, and zero artificial colors or MSG."
                ),
                "intent": "hygiene_info",
                "action_buttons": [{"label": "View Today's Menu", "url": "/menu"}],
                "quick_chips": [{"label": "🍲 Today's Menu", "query": "What's in today's menu?"}]
            }

        # 9. Contact / Support
        if any(k in text for k in ["contact", "phone", "whatsapp", "call", "email", "support", "help", "customer care"]):
            return {
                "reply": (
                    "📞 **TiffinHub Customer Support:**\n\n"
                    "• **Phone / WhatsApp:** +91 98765 43210\n"
                    "• **Email:** support@tiffinhub.local\n"
                    "• **Kitchen Address:** 42, WHC Road, Near Shankar Nagar Square, Dharampeth, Nagpur 440010\n"
                    "• **Support Hours:** 8:00 AM – 10:00 PM (All 7 Days)"
                ),
                "intent": "contact_support",
                "action_buttons": [{"label": "Order Online", "url": "/menu"}],
                "quick_chips": [{"label": "🍲 Today's Menu", "query": "What's in today's menu?"}]
            }

        # 10. Fallback: Optional Gemini API or Smart Keyword Guidance
        gemini_api_key = current_app.config.get("GEMINI_API_KEY")
        if gemini_api_key:
            llm_reply = cls._call_gemini_llm(user_message, gemini_api_key)
            if llm_reply:
                return {
                    "reply": llm_reply,
                    "intent": "llm_generated",
                    "action_buttons": [{"label": "View Menu", "url": "/menu"}, {"label": "Subscription Plans", "url": "/plans"}],
                    "quick_chips": cls.get_quick_suggestions()
                }

        # Default smart fallback
        return {
            "reply": (
                f"I'm here to help with your meals! You asked about: *\"{user_message}\"*\n\n"
                "Here are a few popular things I can assist with:\n"
                "• **Today's Menu**: Lunch and dinner thali options\n"
                "• **Meal Plans**: Student, homestyle, or fitness plans\n"
                "• **Track Order**: Enter your order ID (e.g. `TF-1001`)\n"
                "• **Pause Tiffin**: Learn how to pause meals when away"
            ),
            "intent": "fallback_suggestions",
            "action_buttons": [
                {"label": "Browse Menu", "url": "/menu"},
                {"label": "View Plans", "url": "/plans"},
                {"label": "Track Order", "url": "/track"}
            ],
            "quick_chips": cls.get_quick_suggestions()
        }

    @classmethod
    def _call_gemini_llm(cls, prompt: str, api_key: str) -> str:
        """Call Google Gemini API if user configured key."""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
            system_prompt = (
                "You are TiffinBot, a friendly customer assistant for TiffinHub, a premier Indian homestyle tiffin delivery service. "
                "We provide fresh, wholesome lunch and dinner tiffins (Veg, Jain, Non-Veg, High-Protein) across Nagpur. "
                "Keep responses warm, concise, and helpful with Indian food context. Suggest checking /menu or /plans when relevant."
            )
            payload = {
                "contents": [
                    {
                        "role": "user",
                        "parts": [{"text": f"{system_prompt}\n\nCustomer inquiry: {prompt}"}]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 300
                }
            }
            res = requests.post(url, json=payload, timeout=8)
            if res.status_code == 200:
                data = res.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return text.strip()
        except Exception as e:
            current_app.logger.warning(f"Gemini API call failed: {e}")
        return None
