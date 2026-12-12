# 🍲 TiffinHub — Homestyle Tiffin Website with Integrated Chatbot

**TiffinHub** is a full-stack, responsive Indian Tiffin Delivery & Meal Subscription platform built in **Python (Flask)** with an integrated conversational AI chatbot (**TiffinBot**).

---

## 🌟 Key Features

### 1. 🍛 Storefront & 7-Day Rotating Menu
- **Interactive Weekly Calendar (Mon–Sun)**:
  - Daily rotating thalis: Phulkas with pure ghee, 2 Sabzis, Dal Tadka, Basmati Rice, Salad, Pickle, and Sweets.
  - Meal type slots: **Lunch** (12:00 PM – 1:30 PM) and **Dinner** (7:30 PM – 9:00 PM).
  - Dietary filters:
    - 🟢 **Pure Veg**: Homestyle wholesome food.
    - 🌿 **Jain Special**: Strictly no onion, no garlic, cooked in a dedicated kitchen section.
    - 💪 **FitPro High-Protein**: 32g+ protein with calculated macros.
    - 🍗 **Non-Veg**: Homestyle chicken curry and egg thalis.
- **Add-Ons & Customizations**:
  - Extra phulkas, chilled spiced masala chaas, fresh curd, and gulab jamuns.

### 2. 📦 Flexible Subscription Meal Plans
- **Tiers**:
  - **Student Budget Dabba**: ₹85/meal
  - **Homestyle Daily Thali**: ₹120/meal (Most Popular)
  - **Royal Deluxe Feast**: ₹175/meal
  - **FitPro High-Protein Dabba**: ₹195/meal
- **Durations**: Weekly Trial (6 days) or Monthly (26 days with up to 20% savings).
- **1-Click Pause & Resume**: Going on vacation? Pause deliveries through the portal. Paused meals automatically extend your subscription end-date.

### 3. 🛵 Order Tracking & Cart Drawer
- **Slide-out Cart**: Real-time quantity adjustments, free delivery threshold calculation (> ₹300).
- **Live 4-Step Progress Stepper**:
  - `Order Placed` ➔ `Cooking in Kitchen` ➔ `Out for Delivery` ➔ `Delivered`.
- **Payment Modes**: Cash/Pay on Delivery (COD) or simulated Instant UPI with QR confirmation.

### 4. 🤖 Integrated Chatbot ("TiffinBot")
- **Always Available**: Floating responsive widget on every page.
- **Smart Knowledge & Database Engine**:
  - Answers menu queries based on the current day of the week (*"What's in today's lunch?"*).
  - Recommends meal plans based on student budget or fitness goals (*"Show monthly plans"*).
  - Tracks orders in real-time (*"Track order TF-1001"*).
  - Explains Jain separation, pause policy, hygiene, and delivery areas.
  - Interactive Action Buttons inside chat responses.
  - **Optional Google Gemini LLM**: Add `GEMINI_API_KEY` in `.env` to enable generative responses.

### 5. 🔒 Kitchen Admin Command Center (`/admin`)
- Real-time revenue, order counts, and kitchen cooking metrics.
- 1-Click order status updates (`placed` ➔ `cooking` ➔ `out_for_delivery` ➔ `delivered`).
- Menu editor: Add dishes and toggle dish availability (`Available` vs `Sold Out`).
- Active recurring subscriber dispatch list.

---

## 🚀 Quick Start Guide

### 1. Requirements
- Python 3.10+ (tested on Python 3.13)
- Dependencies installed via `pip`:
  ```bash
  pip install -r requirements.txt
  ```

### 2. Database Setup & Seeding
The database (`data/tiffin.db`) auto-seeds on first launch, or you can run:
```bash
python seed_data.py
```

### 3. Start the Server
```bash
python run.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧪 Demo Data for Testing

| Entity | Details |
|---|---|
| **Demo Orders** | `TF-1001` (Cooking), `TF-1002` (Out for Delivery), `TF-1003` (Delivered) |
| **Demo Phone for Profile** | `9876543210` (Rohan Mehta - Active Monthly Subscription) |
| **Admin Portal** | [http://127.0.0.1:5000/admin](http://127.0.0.1:5000/admin) |
| **Chatbot Widget** | Click the floating **🍲 Chat with TiffinBot** button on any page |

---

## 📁 Project Architecture

```
tiffinHub/
├── app/
│   ├── __init__.py             # Flask application factory & database init
│   ├── models.py               # SQLAlchemy models (MenuItem, MealPlan, Order, Subscription, etc.)
│   ├── chatbot/
│   │   ├── __init__.py
│   │   └── engine.py           # Natural language intent engine & Gemini bridge
│   ├── routes/
│   │   ├── main.py             # Storefront routes (home, menu, plans, about, contact)
│   │   ├── order.py            # Checkout, order creation, tracking, pause/resume
│   │   ├── bot.py              # Chatbot endpoints (/api/chat, /api/chat/suggestions)
│   │   └── admin.py            # Kitchen admin dashboard & menu editor
│   ├── static/
│   │   ├── css/styles.css      # Custom styling, animations, dietary badges
│   │   └── js/
│   │       ├── main.js         # Cart logic, toasts, checkout interactions
│   │       └── chatbot.js      # Chatbot floating widget UI & action buttons
│   └── templates/
│       ├── base.html           # Base layout, navbar, cart drawer & chatbot widget
│       ├── index.html          # Hero, today's special, plans preview, testimonials
│       ├── menu.html           # 7-day rotating menu with meal & dietary filters
│       ├── plans.html          # Subscription plans & comparisons
│       ├── checkout.html       # Checkout & delivery address form
│       ├── track.html          # Live 4-step progress stepper
│       ├── profile.html        # Customer pause/resume portal
│       ├── about.html          # About our kitchen & hygiene
│       ├── contact.html        # Contact & support
│       └── admin/
│           ├── dashboard.html  # Admin metrics & recent orders
│           ├── orders.html     # Order status updates
│           ├── menu_edit.html  # Daily menu editor
│           └── subscriptions.html # Active subscribers list
├── data/
│   └── tiffin.db               # SQLite database
├── config.py                   # App settings (secret keys, service areas, slots)
├── seed_data.py                # Pre-populated realistic menu items & demo orders
├── run.py                      # Main entry point
├── test_suite.py               # Comprehensive 59-point automated test suite
├── requirements.txt            # Dependency list
└── README.md                   # Documentation
```

---

## 🤖 Chatbot Sample Prompts to Try
- *"What is in today's menu?"*
- *"Show me Jain food options"*
- *"What are your monthly plans and pricing?"*
- *"Track order TF-1001"*
- *"How do I pause my dabba tomorrow?"*
- *"Which areas do you deliver to in Nagpur?"*
