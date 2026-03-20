"""
Messenger Group Bot - Main Application
Webhook server using Flask + Facebook Messenger API
"""

import os
import json
import hmac
import hashlib
from flask import Flask, request, jsonify
from dotenv import load_dotenv

from handlers.message_handler import handle_message
from handlers.event_handler import handle_member_join, handle_member_leave
from utils.logger import log_info, log_error

load_dotenv()

app = Flask(__name__)

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
APP_SECRET = os.getenv("APP_SECRET")


def verify_signature(payload: bytes, signature: str) -> bool:
    """Xác thực webhook signature từ Facebook"""
    if not signature or not signature.startswith("sha256="):
        return False
    expected = hmac.new(
        APP_SECRET.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature[7:])


@app.route("/webhook", methods=["GET"])
def webhook_verify():
    """Xác thực webhook với Facebook"""
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        log_info("Webhook đã được xác thực thành công!")
        return challenge, 200
    else:
        log_error("Xác thực webhook thất bại.")
        return "Forbidden", 403


@app.route("/webhook", methods=["POST"])
def webhook_receive():
    """Nhận và xử lý sự kiện từ Facebook"""
    signature = request.headers.get("X-Hub-Signature-256", "")
    
    if APP_SECRET and not verify_signature(request.data, signature):
        log_error("Signature không hợp lệ!")
        return "Unauthorized", 401

    data = request.get_json()

    if data.get("object") != "page":
        return "Not a page event", 400

    for entry in data.get("entry", []):
        for messaging in entry.get("messaging", []):
            sender_id = messaging.get("sender", {}).get("id")
            thread_id = messaging.get("recipient", {}).get("id")

            # Xử lý tin nhắn thường
            if "message" in messaging:
                handle_message(messaging, sender_id, thread_id)

            # Xử lý sự kiện thành viên vào/ra nhóm
            elif "read" not in messaging and "delivery" not in messaging:
                postback = messaging.get("postback", {})
                referral = messaging.get("referral", {})
                
                if "optin" in messaging:
                    event_type = messaging["optin"].get("type", "")
                    if event_type == "one_time_notif_req":
                        pass

    return "EVENT_RECEIVED", 200


@app.route("/stats", methods=["GET"])
def get_stats():
    """Endpoint xem thống kê (dành cho admin)"""
    from utils.database import get_all_stats
    stats = get_all_stats()
    return jsonify(stats)


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "running", "bot": "Messenger Group Bot v1.0"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    log_info(f"Bot đang chạy trên port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False)
