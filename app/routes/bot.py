from flask import Blueprint, request, jsonify
from app.models import db, ChatMessage
from app.chatbot.engine import ChatbotEngine

bot_bp = Blueprint("bot", __name__)

@bot_bp.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    session_id = data.get("session_id", "guest_session")
    
    # Process with ChatbotEngine
    response = ChatbotEngine.process_message(user_message, session_id)
    
    # Save to chat history
    try:
        if user_message:
            msg_user = ChatMessage(session_id=session_id, sender="user", message=user_message, intent="")
            db.session.add(msg_user)
            
        msg_bot = ChatMessage(session_id=session_id, sender="bot", message=response.get("reply", ""), intent=response.get("intent", ""))
        db.session.add(msg_bot)
        db.session.commit()
    except Exception:
        db.session.rollback()

    return jsonify({
        "success": True,
        "reply": response.get("reply", ""),
        "intent": response.get("intent", "general"),
        "action_buttons": response.get("action_buttons", []),
        "quick_chips": response.get("quick_chips", [])
    })

@bot_bp.route("/api/chat/suggestions", methods=["GET"])
def suggestions():
    return jsonify({
        "success": True,
        "suggestions": ChatbotEngine.get_quick_suggestions()
    })
