import os
from PIL import Image, ImageDraw, ImageFont

def get_font(size, bold=False):
    # Try Windows Arial or fallback to default
    try:
        font_name = "arialbd.ttf" if bold else "arial.ttf"
        return ImageFont.truetype(font_name, size)
    except Exception:
        try:
            font_name = "segoeuib.ttf" if bold else "segoeui.ttf"
            return ImageFont.truetype(font_name, size)
        except Exception:
            return ImageFont.load_default()

def draw_rounded_rect(draw, box, radius, fill, outline, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def create_system_architecture_diagram(output_path):
    width, height = 1200, 620
    img = Image.new("RGB", (width, height), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    f_title = get_font(22, bold=True)
    f_header = get_font(16, bold=True)
    f_sub = get_font(13, bold=True)
    f_text = get_font(11, bold=False)

    # Title
    draw.text((40, 25), "TiffinHub — High-Level Multi-Tier System Architecture", fill="#0F172A", font=f_title)
    draw.line([(40, 58), (1160, 58)], fill="#CBD5E1", width=2)

    # Layer 1: Client
    draw_rounded_rect(draw, (40, 80, 290, 570), 16, "#FFFFFF", "#F97316", 2)
    draw_rounded_rect(draw, (40, 80, 290, 125), 16, "#EA580C", "#EA580C", 1)
    draw.text((55, 93), "1. CLIENT LAYER (Browser)", fill="#FFFFFF", font=f_header)

    client_items = [
        ("Storefront UI", "HTML5 + Tailwind CSS CDN"),
        ("Cart Drawer", "LocalStorage persistence"),
        ("TiffinBot Widget", "Floating UI & Suggestion Chips"),
        ("Live Tracker", "Visual 4-Step Stepper"),
        ("Customer Portal", "1-Click Date Pause/Resume"),
        ("Admin Console", "Status toggles & dispatch")
    ]
    y = 145
    for title, desc in client_items:
        draw_rounded_rect(draw, (55, y, 275, y + 54), 10, "#FFF7ED", "#FDBA74", 1)
        draw.text((65, y + 8), title, fill="#9A3412", font=f_sub)
        draw.text((65, y + 28), desc, fill="#64748B", font=f_text)
        y += 66

    # Arrow 1 -> 2
    for ay in [210, 340, 480]:
        draw.line([(290, ay), (330, ay)], fill="#EA580C", width=3)
        draw.polygon([(330, ay - 6), (342, ay), (330, ay + 6)], fill="#EA580C")

    # Layer 2: Presentation & Routing (Flask)
    draw_rounded_rect(draw, (345, 80, 595, 570), 16, "#FFFFFF", "#3B82F6", 2)
    draw_rounded_rect(draw, (345, 80, 595, 125), 16, "#2563EB", "#2563EB", 1)
    draw.text((360, 93), "2. FLASK APP (Port 5000)", fill="#FFFFFF", font=f_header)

    flask_items = [
        ("main_bp", "Routes: /, /menu, /plans, /about"),
        ("order_bp", "Cart checkout, /track, /profile"),
        ("bot_bp", "REST API: /api/chat, /suggestions"),
        ("admin_bp", "/admin, status dispatch & menu"),
        ("App Factory", "app/__init__.py + Config"),
        ("Error Handlers", "Safe HTTP JSON fallbacks")
    ]
    y = 145
    for title, desc in flask_items:
        draw_rounded_rect(draw, (360, y, 580, y + 54), 10, "#EFF6FF", "#93C5FD", 1)
        draw.text((370, y + 8), title, fill="#1E40AF", font=f_sub)
        draw.text((370, y + 28), desc, fill="#64748B", font=f_text)
        y += 66

    # Arrow 2 -> 3
    for ay in [210, 340]:
        draw.line([(595, ay), (635, ay)], fill="#3B82F6", width=3)
        draw.polygon([(635, ay - 6), (647, ay), (635, ay + 6)], fill="#3B82F6")

    # Layer 3: Chatbot Engine
    draw_rounded_rect(draw, (650, 80, 900, 570), 16, "#FFFFFF", "#8B5CF6", 2)
    draw_rounded_rect(draw, (650, 80, 900, 125), 16, "#7C3AED", "#7C3AED", 1)
    draw.text((665, 93), "3. TIFFINBOT ENGINE", fill="#FFFFFF", font=f_header)

    bot_items = [
        ("NLP Intent Classifier", "Regex boundaries & tokens"),
        ("Weekday Calculator", "date.today() dynamic menu"),
        ("Dietary Filter Hub", "Jain, Veg, Non-Veg, Fitness"),
        ("Order Status Query", "Extracts TF-XXXX from query"),
        ("Action Buttons Gen", "Interactive chat buttons"),
        ("Gemini LLM Bridge", "Optional cloud fallback")
    ]
    y = 145
    for title, desc in bot_items:
        draw_rounded_rect(draw, (665, y, 885, y + 54), 10, "#F5F3FF", "#C4B5FD", 1)
        draw.text((675, y + 8), title, fill="#5B21B6", font=f_sub)
        draw.text((675, y + 28), desc, fill="#64748B", font=f_text)
        y += 66

    # Arrow 3 -> 4
    for ay in [210, 340, 480]:
        draw.line([(900, ay), (940, ay)], fill="#10B981", width=3)
        draw.polygon([(940, ay - 6), (952, ay), (940, ay + 6)], fill="#10B981")

    # Layer 4: Data Layer
    draw_rounded_rect(draw, (955, 80, 1160, 570), 16, "#FFFFFF", "#10B981", 2)
    draw_rounded_rect(draw, (955, 80, 1160, 125), 16, "#059669", "#059669", 1)
    draw.text((970, 93), "4. DATABASE (SQLite)", fill="#FFFFFF", font=f_header)

    db_items = [
        ("menu_items", "18 Dishes, calories & tags"),
        ("meal_plans", "4 Tiers (Student to Royal)"),
        ("orders", "Single & recurring orders"),
        ("order_items", "Detailed basket line items"),
        ("subscriptions", "Active plan & paused dates"),
        ("chat_messages", "Audit transcript logs")
    ]
    y = 145
    for title, desc in db_items:
        draw_rounded_rect(draw, (970, y, 1145, y + 54), 10, "#ECFDF5", "#6EE7B7", 1)
        draw.text((980, y + 8), title, fill="#065F46", font=f_sub)
        draw.text((980, y + 28), desc, fill="#64748B", font=f_text)
        y += 66

    img.save(output_path, "PNG", quality=95)
    print(f"System architecture diagram saved to: {output_path}")

def create_chatbot_flow_diagram(output_path):
    width, height = 1100, 360
    img = Image.new("RGB", (width, height), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    f_title = get_font(18, bold=True)
    f_sub = get_font(13, bold=True)
    f_text = get_font(10.5, bold=False)

    draw.text((30, 20), "TiffinBot AI — Conversational Processing & Response Pipeline", fill="#0F172A", font=f_title)
    draw.line([(30, 48), (1070, 48)], fill="#CBD5E1", width=2)

    boxes = [
        ("1. User Query", "Customer inputs text\ne.g. 'What's for lunch?'\nor 'Track TF-1001'", "#EA580C", "#FFF7ED", 30),
        ("2. Intent Matcher", "Word-boundary regex\nDetects: today_menu,\ntrack_order, jain, plans", "#3B82F6", "#EFF6FF", 240),
        ("3. Context Engine", "Calculates weekday,\nqueries SQLite DB for\nitems or order status", "#8B5CF6", "#F5F3FF", 450),
        ("4. Response Builder", "Formats markdown,\naction buttons (View Menu),\n& quick chips", "#10B981", "#ECFDF5", 660),
        ("5. Client Widget", "Bubble rendered in UI,\ntyping indicator cleared,\nsound notification", "#D97706", "#FFFBEB", 870)
    ]

    for title, desc, border_c, bg_c, x in boxes:
        draw_rounded_rect(draw, (x, 80, x + 190, 260), 14, bg_c, border_c, 2)
        draw_rounded_rect(draw, (x, 80, x + 190, 120), 14, border_c, border_c, 1)
        draw.text((x + 12, 92), title, fill="#FFFFFF", font=f_sub)
        
        lines = desc.split("\n")
        ly = 135
        for l in lines:
            draw.text((x + 12, ly), l, fill="#334155", font=f_text)
            ly += 20

        # Draw connecting arrow
        if x < 870:
            arrow_x = x + 190
            draw.line([(arrow_x, 170), (arrow_x + 20, 170)], fill="#64748B", width=3)
            draw.polygon([(arrow_x + 20, 164), (arrow_x + 30, 170), (arrow_x + 20, 176)], fill="#64748B")

    # Cloud LLM callout
    draw_rounded_rect(draw, (450, 280, 870, 335), 10, "#F1F5F9", "#94A3B8", 1)
    draw.text((465, 290), "Optional Cloud Fallback: If query is open-ended & GEMINI_API_KEY is present,", fill="#475569", font=f_text)
    draw.text((465, 310), "TiffinBot injects live menu data into prompt and calls Google Gemini API.", fill="#0284C7", font=f_sub)

    img.save(output_path, "PNG", quality=95)
    print(f"Chatbot flow diagram saved to: {output_path}")

def create_order_lifecycle_diagram(output_path):
    width, height = 1100, 280
    img = Image.new("RGB", (width, height), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    f_title = get_font(18, bold=True)
    f_sub = get_font(13, bold=True)
    f_text = get_font(10.5, bold=False)

    draw.text((30, 20), "TiffinHub — End-to-End Order & Delivery Fulfillment Stepper", fill="#0F172A", font=f_title)
    draw.line([(30, 48), (1070, 48)], fill="#CBD5E1", width=2)

    steps = [
        ("Step 1: Placed", "Order received in DB\nUnique TF-XXXX assigned\nKitchen bell rings", "#64748B", "#F8FAFC", 30),
        ("Step 2: Cooking", "Freshly cooked with ghee\nInsulated box packed\n304 stainless steel", "#EA580C", "#FFF7ED", 295),
        ("Step 3: Out for Delivery", "Delivery rider dispatched\nThermal bag used\nNagpur route optimization", "#2563EB", "#EFF6FF", 560),
        ("Step 4: Delivered", "Doorstep delivery completed\nCOD / UPI verified\nSubscription meal counter +1", "#16A34A", "#F0FDF4", 825)
    ]

    for title, desc, border_c, bg_c, x in steps:
        draw_rounded_rect(draw, (x, 75, x + 235, 230), 14, bg_c, border_c, 2)
        draw_rounded_rect(draw, (x, 75, x + 235, 115), 14, border_c, border_c, 1)
        draw.text((x + 14, 87), title, fill="#FFFFFF", font=f_sub)
        
        lines = desc.split("\n")
        ly = 130
        for l in lines:
            draw.text((x + 14, ly), l, fill="#334155", font=f_text)
            ly += 20

        # Draw connecting arrow
        if x < 825:
            arrow_x = x + 235
            draw.line([(arrow_x, 150), (arrow_x + 30, 150)], fill="#64748B", width=3)
            draw.polygon([(arrow_x + 30, 144), (arrow_x + 40, 150), (arrow_x + 30, 156)], fill="#64748B")

    img.save(output_path, "PNG", quality=95)
    print(f"Order lifecycle diagram saved to: {output_path}")

if __name__ == "__main__":
    assets_dir = os.path.join(os.path.dirname(__file__), "data", "pdf_assets")
    os.makedirs(assets_dir, exist_ok=True)
    create_system_architecture_diagram(os.path.join(assets_dir, "arch_diagram.png"))
    create_chatbot_flow_diagram(os.path.join(assets_dir, "chatbot_diagram.png"))
    create_order_lifecycle_diagram(os.path.join(assets_dir, "order_flow_diagram.png"))
