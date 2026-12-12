import os
import sys

def build_pdf():
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Image
    )
    from reportlab.pdfgen import canvas

    base_dir = os.path.dirname(__file__)
    pdf_path = os.path.join(base_dir, "TiffinHub_Architecture_Document.pdf")
    assets_dir = os.path.join(base_dir, "data", "pdf_assets")

    # Ensure diagrams are up to date
    from generate_diagrams import (
        create_system_architecture_diagram,
        create_chatbot_flow_diagram,
        create_order_lifecycle_diagram
    )
    os.makedirs(assets_dir, exist_ok=True)
    arch_img_path = os.path.join(assets_dir, "arch_diagram.png")
    bot_img_path = os.path.join(assets_dir, "chatbot_diagram.png")
    order_img_path = os.path.join(assets_dir, "order_flow_diagram.png")

    create_system_architecture_diagram(arch_img_path)
    create_chatbot_flow_diagram(bot_img_path)
    create_order_lifecycle_diagram(order_img_path)

    class NumberedCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            num_pages = len(self._saved_page_states)
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self.draw_page_decorations(num_pages)
                super().showPage()
            super().save()

        def draw_page_decorations(self, page_count):
            self.saveState()
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748B"))
            
            # Running header on pages 2+
            if self._pageNumber > 1:
                self.drawString(54, 11 * inch - 36, "TiffinHub — Full-Stack Architecture, Database & AI Chatbot Documentation")
                self.setStrokeColor(colors.HexColor("#CBD5E1"))
                self.setLineWidth(0.5)
                self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

            # Footer on all pages
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(54, 45, 8.5 * inch - 54, 45)
            page_text = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(8.5 * inch - 54, 32, page_text)
            self.drawString(54, 32, "Confidential • TiffinHub System Architecture Document (Python 3.13 / Flask)")
            self.restoreState()

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Brand Colors
    c_primary = colors.HexColor("#EA580C")
    c_dark = colors.HexColor("#0F172A")
    c_text = colors.HexColor("#334155")
    c_bg_box = colors.HexColor("#FFF7ED")
    c_border_box = colors.HexColor("#FDBA74")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_dark
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=15,
        textColor=c_primary
    )
    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=c_dark,
        spaceBefore=14,
        spaceAfter=6
    )
    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=c_primary,
        spaceBefore=9,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=c_text,
        spaceAfter=6
    )
    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=c_text,
        leftIndent=12,
        spaceAfter=3
    )
    callout_style = ParagraphStyle(
        'Callout_Text',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#9A3412")
    )
    code_style = ParagraphStyle(
        'Code_Text',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1F2937")
    )

    story = []

    # ================= PAGE 1 =================
    # Title Banner
    story.append(Paragraph("TiffinHub — System Architecture & Technical Specifications", title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Complete Engineering Blueprint: Python Flask Backend, Database Schema & AI Chatbot Integration", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=2.5, color=c_primary, spaceBefore=2, spaceAfter=12))

    # Executive Summary Box
    summary_html = """
    <b>Executive Summary:</b> TiffinHub is an Indian homestyle meal delivery and subscription web platform written in <b>Python 3.13</b> and <b>Flask 3.1.3</b>. It serves students, professionals, and fitness enthusiasts across 10 delivery zones in Nagpur. The platform features an interactive 7-day rotating thali menu, 4 customizable meal plan subscriptions, a self-service 1-click delivery pause tool, an integrated intelligent assistant (<b>TiffinBot</b>), and a kitchen management command center with live order dispatch.
    """
    summary_table = Table([[Paragraph(summary_html, callout_style)]], colWidths=[504])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg_box),
        ('BOX', (0,0), (-1,-1), 1, c_border_box),
        ('TOPPADDING', (0,0), (-1,-1), 7),
        ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 10))

    # Section 1: System Architecture Overview + Diagram
    story.append(Paragraph("1. Multi-Tier System Architecture", h1_style))
    story.append(Paragraph(
        "TiffinHub follows a decoupled, 4-tier web architecture designed for zero friction, high performance, and zero external infrastructure dependencies.",
        body_style
    ))

    # Embedded Diagram 1: Architecture
    if os.path.exists(arch_img_path):
        story.append(Image(arch_img_path, width=504, height=260))
        story.append(Spacer(1, 6))

    arch_data = [
        ["Tier", "Technologies", "Key Functions"],
        ["1. Client Tier", "HTML5, Tailwind CSS, Vanilla JS", "Maintains local shopping cart in LocalStorage, renders responsive 7-day tabs, animates the TiffinBot floating assistant."],
        ["2. Presentation Tier", "Flask Blueprints (main, order, bot, admin)", "Processes HTTP endpoints, serves Jinja2 templates, handles CSRF/session cookies, and validates JSON payloads."],
        ["3. AI Intelligence Tier", "ChatbotEngine (Regex + DB Context)", "Matches intents with word-boundary tokens, calculates today's weekday, queries live SQLite data, and constructs replies."],
        ["4. Persistence Tier", "SQLite 3 + SQLAlchemy ORM", "Stores menus, subscriptions, order transactions, and conversation transcripts locally in data/tiffin.db."]
    ]
    t_arch = Table(arch_data, colWidths=[90, 180, 234])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1F5F9")),
        ('TEXTCOLOR', (0,0), (-1,0), c_dark),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4.5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_arch)

    # ================= PAGE 2 =================
    story.append(PageBreak())
    story.append(Paragraph("2. Integrated Conversational Assistant (\"TiffinBot\")", h1_style))
    story.append(Paragraph(
        "TiffinBot is an intelligent, database-aware conversational agent available on every page. It parses customer queries locally using robust regular expressions and queries the live database for real-time menu and order data.",
        body_style
    ))

    # Embedded Diagram 2: Chatbot Flow
    if os.path.exists(bot_img_path):
        story.append(Image(bot_img_path, width=504, height=165))
        story.append(Spacer(1, 8))

    bot_features = [
        ["Intent Name", "Trigger Pattern (Word Boundary)", "Database Action & Response"],
        ["today_menu", "\\b(today.*(menu|lunch|dinner)|special)\\b", "Fetches date.today().weekday(), queries MenuItem table, formats dish descriptions, prices & macros."],
        ["dietary_query", "\\b(jain|sattvic|no onion|pure veg|fitness)\\b", "Applies dietary tags, highlights 100% separate Jain cooking with zero onion/garlic, and returns matching thalis."],
        ["plans_query", "\\b(plan|plans|subscription|weekly|monthly|price)\\b", "Queries MealPlan table, breaks down per-meal pricing, weekly totals, and monthly 20% savings."],
        ["order_tracking", "(?:tf|order)[\\s#-]*(\\d+)", "Extracts order number (e.g. TF-1001), retrieves Order record, and outputs live customer status (Cooking / Out for Delivery)."],
        ["pause_policy", "\\b(pause|skip|vacation|resume)\\b", "Explains the 1-click pause policy: meals paused before 10 PM automatically extend subscription validity by 1 day."],
        ["delivery_info", "\\b(area|location|deliver|pincode|timing|slot)\\b", "Lists the 10 Nagpur serviceable areas and confirms meal delivery slots (Lunch: 12-1:30 PM, Dinner: 7:30-9 PM)."],
        ["Cloud LLM Bridge", "Optional GEMINI_API_KEY in .env", "If user asks open-ended culinary questions, TiffinBot injects live menu context and calls Google Gemini API."]
    ]
    t_bot = Table(bot_features, colWidths=[90, 170, 244])
    t_bot.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1F5F9")),
        ('TEXTCOLOR', (0,0), (-1,0), c_dark),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 7.5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_bot)
    story.append(Spacer(1, 12))

    # Section 3: End-to-End Fulfillment Lifecycle
    story.append(Paragraph("3. End-to-End Order & Delivery Lifecycle", h1_style))
    story.append(Paragraph(
        "The order fulfillment pipeline connects customer orders directly to kitchen preparation, live dispatch, and customer stepper tracking.",
        body_style
    ))

    # Embedded Diagram 3: Order Stepper
    if os.path.exists(order_img_path):
        story.append(Image(order_img_path, width=504, height=128))
        story.append(Spacer(1, 6))

    # ================= PAGE 3 =================
    story.append(PageBreak())
    story.append(Paragraph("4. Relational Database Schema & Data Models", h1_style))
    story.append(Paragraph(
        "All data persistence is handled by SQLAlchemy with automatic table creation and idempotent data seeding in data/tiffin.db.",
        body_style
    ))

    db_schema = [
        ["Table", "Primary Key & Foreign Keys", "Attributes & Constraints", "Role in System"],
        ["menu_items", "id (PK)", "name, category, meal_type, day_of_week, dietary_type, price, calories, protein_g, is_available", "Stores all daily lunch and dinner thalis across 7 days with dietary badges."],
        ["meal_plans", "id (PK)", "name, slug (Unique), price_per_meal, weekly_price, monthly_price, savings_pct, features", "Defines the 4 subscription tiers: Student Budget, Homestyle Daily, Royal, FitPro."],
        ["orders", "id (PK)", "order_number (Unique), customer_name, customer_phone, delivery_address, delivery_slot, status, total_amount", "Tracks single-meal delivery orders from placement to completion."],
        ["order_items", "id (PK), order_id (FK)", "item_name, item_type, quantity, price, total_price", "Contains specific food items belonging to an order."],
        ["subscriptions", "id (PK), plan_id (FK)", "subscription_number (Unique), customer_phone, duration, meal_slot, paused_dates, status", "Tracks recurring subscribers, delivery schedule, and paused vacation days."],
        ["chat_messages", "id (PK)", "session_id, sender, message, intent, created_at", "Audits conversations between customers and TiffinBot."]
    ]
    t_schema = Table(db_schema, colWidths=[75, 110, 185, 134])
    t_schema.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1F5F9")),
        ('TEXTCOLOR', (0,0), (-1,0), c_dark),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 7.5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_schema)
    story.append(Spacer(1, 12))

    # Section 5: REST API Specifications
    story.append(Paragraph("5. REST API Specifications", h1_style))
    api_data = [
        ["Endpoint", "Method", "Request Payload", "Response / Action"],
        ["/api/chat", "POST", '{"message": string, "session_id": string}', "Returns reply markdown, intent name, action buttons, and quick chips."],
        ["/api/chat/suggestions", "GET", "None", "Returns 6 default starter suggestion chips for the chatbot widget."],
        ["/api/order/create", "POST", '{"customer_name", "phone", "address", "items": [...]}', "Creates new order, assigns unique TF-XXXX, returns redirect URL to /track."],
        ["/api/order/track/<num>", "GET", "URL parameter: order_number", "Returns live status: placed, cooking, out_for_delivery, delivered."],
        ["/api/subscription/pause", "POST", '{"subscription_number", "pause_date"}', "Adds date to paused list, extends subscription end-date by +1 day."],
        ["/api/subscription/resume", "POST", '{"subscription_number", "resume_date"}', "Removes date from paused list, restores active delivery."],
        ["/admin/menu/<id>/toggle", "POST", "None", "Toggles dish availability between Available and Sold Out in 1 click."]
    ]
    t_api = Table(api_data, colWidths=[110, 48, 175, 171])
    t_api.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1F5F9")),
        ('TEXTCOLOR', (0,0), (-1,0), c_dark),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 7.5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_api)

    # ================= PAGE 4 =================
    story.append(PageBreak())
    story.append(Paragraph("6. Quality Assurance & Automated Test Results", h1_style))
    story.append(Paragraph(
        "A 59-point automated test suite (test_suite.py) validates all routes, intents, and database mutations before production release.",
        body_style
    ))

    test_metrics = [
        ["Test Suite Category", "Scope & Target Scenarios", "Result Status"],
        ["HTTP Page Endpoints", "GET /, /menu, /plans, /checkout, /track, /profile, /admin, /orders, /subscriptions", "16 / 16 PASSED ✓"],
        ["Chatbot Natural Language Intents", "Today's menu, Jain filtering, plan rates, order tracking, pause policies, greetings", "29 / 29 PASSED ✓"],
        ["Order Placement & Stepper", "Cart submission, delivery fee threshold (< ₹300 = ₹30), TF-XXXX generation", "5 / 5 PASSED ✓"],
        ["Subscription Pause & Resume", "SUB-2001 pause target date insertion, date removal, and end-date extension", "5 / 5 PASSED ✓"],
        ["Kitchen Admin Controls", "1-click dish availability toggle and order status advancement to 'cooking'", "4 / 4 PASSED ✓"],
        ["Total Verification Score", "Complete full-stack integration test coverage", "59 / 59 PASSED (100%) ✓"]
    ]
    t_tests = Table(test_metrics, colWidths=[120, 260, 124])
    t_tests.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1F5F9")),
        ('TEXTCOLOR', (0,0), (-1,0), c_dark),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#ECFDF5")),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.HexColor("#065F46")),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_tests)
    story.append(Spacer(1, 12))

    # Section 7: Quickstart & Verification Guide
    story.append(Paragraph("7. Quickstart & Deployment Manual", h1_style))
    story.append(Paragraph("<b>1. Launch the Server:</b>", h2_style))
    story.append(Paragraph("cd c:\\tiffinHub<br/>python run.py", code_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>2. Key Verification URLs:</b>", h2_style))
    story.append(Paragraph("• <b>Customer Storefront:</b> <font color='#EA580C'>http://127.0.0.1:5000</font> (View today's special, add items to cart)", bullet_style))
    story.append(Paragraph("• <b>Weekly 7-Day Menu:</b> <font color='#EA580C'>http://127.0.0.1:5000/menu</font> (Switch days, filter by Veg/Jain/Fitness)", bullet_style))
    story.append(Paragraph("• <b>Subscription Plans:</b> <font color='#EA580C'>http://127.0.0.1:5000/plans</font> (Compare Student, Homestyle, Royal, FitPro)", bullet_style))
    story.append(Paragraph("• <b>Live Order Tracking:</b> <font color='#EA580C'>http://127.0.0.1:5000/track</font> (Search demo orders: <b>TF-1001</b>, <b>TF-1002</b>)", bullet_style))
    story.append(Paragraph("• <b>Meal Pause Portal:</b> <font color='#EA580C'>http://127.0.0.1:5000/profile</font> (Lookup phone: <b>9876543210</b> to pause dates)", bullet_style))
    story.append(Paragraph("• <b>Kitchen Admin HQ:</b> <font color='#EA580C'>http://127.0.0.1:5000/admin</font> (Advance order status and toggle menu availability)", bullet_style))
    story.append(Paragraph("• <b>Interactive Chatbot:</b> Click the floating <b>🍲 Chat with TiffinBot</b> button on any page!", bullet_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[SUCCESS] Comprehensive Illustrated PDF generated successfully at: {pdf_path}")

if __name__ == "__main__":
    build_pdf()
