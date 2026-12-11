import os
import logging
import requests
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("rady-bot")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}" if BOT_TOKEN else ""
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip()
app = Flask(__name__)

REPLY_KEYBOARD = {
    "keyboard": [[{"text": "🏠 ទំព័រដើម"}, {"text": "ℹ️ ជំនួយ"}]],
    "resize_keyboard": True
}
INLINE_KEYBOARD = {
    "inline_keyboard": [
        [{"text": "🚀 ចាប់ផ្តើម", "callback_data": "start"}],
        [{"text": "ℹ️ អំពីកម្មវិធី", "callback_data": "about"}]
    ]
}

def telegram(method, payload):
    if not BOT_TOKEN:
        log.warning("BOT_TOKEN is not configured")
        return None
    try:
        response = requests.post(f"{BASE_URL}/{method}", json=payload, timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        log.exception("Telegram API request failed: %s", method)
        return None

def send_message(chat_id, text, reply_markup=None):
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return telegram("sendMessage", payload)

def handle_update(update):
    message = update.get("message") or update.get("edited_message")
    if message:
        chat_id = message.get("chat", {}).get("id")
        text = (message.get("text") or "").strip()
        if not chat_id:
            return
        if text in ("/start", "🏠 ទំព័រដើម"):
            send_message(
                chat_id,
                "សូមស្វាគមន៍មកកាន់ RADY Telegram Bot!\n\nសូមជ្រើសរើសមុខងារដែលអ្នកចង់ប្រើ៖",
                REPLY_KEYBOARD
            )
            send_message(chat_id, "ជ្រើសរើសពីម៉ឺនុយខាងក្រោម៖", INLINE_KEYBOARD)
        elif text in ("/help", "ℹ️ ជំនួយ"):
            send_message(chat_id, "ជំនួយ៖\n/start - ចាប់ផ្តើម\n/help - ជំនួយ\n/about - អំពីកម្មវិធី", REPLY_KEYBOARD)
        elif text == "/about":
            send_message(chat_id, "RADY Telegram Bot\nបង្កើតដោយ RADY។", REPLY_KEYBOARD)
        else:
            send_message(chat_id, "សូមជ្រើសរើសមុខងារពីម៉ឺនុយ ឬវាយ /help ដើម្បីមើលជំនួយ។", REPLY_KEYBOARD)
        return

    callback = update.get("callback_query")
    if callback:
        data = callback.get("data", "")
        chat_id = callback.get("message", {}).get("chat", {}).get("id")
        callback_id = callback.get("id")
        if callback_id:
            telegram("answerCallbackQuery", {"callback_query_id": callback_id})
        if chat_id and data == "start":
            send_message(chat_id, "សូមស្វាគមន៍! សូមវាយ /help ដើម្បីមើលមុខងារ។", REPLY_KEYBOARD)
        elif chat_id and data == "about":
            send_message(chat_id, "RADY Telegram Bot\nបង្កើតដោយ RADY។", REPLY_KEYBOARD)

@app.get("/")
def home():
    return jsonify({"ok": True, "service": "RADY Telegram Bot", "bot_configured": bool(BOT_TOKEN)})

@app.get("/health")
def health():
    return jsonify({"status": "healthy"})

@app.post("/webhook")
def webhook():
    if WEBHOOK_SECRET and request.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
        return jsonify({"ok": False}), 403
    update = request.get_json(silent=True) or {}
    handle_update(update)
    return jsonify({"ok": True})

@app.post("/setup-webhook")
def setup_webhook():
    setup_secret = os.getenv("SETUP_SECRET", "").strip()
    if not setup_secret or request.headers.get("X-Setup-Secret", "") != setup_secret:
        return jsonify({"ok": False}), 403
    host = os.getenv("VERCEL_URL", "").strip() or request.host
    if not host.startswith(("http://", "https://")):
        host = f"https://{host}"
    payload = {"url": f"{host.rstrip('/')}/webhook"}
    if WEBHOOK_SECRET:
        payload["secret_token"] = WEBHOOK_SECRET
    result = telegram("setWebhook", payload)
    if result and result.get("ok"):
        return jsonify({"ok": True, "webhook_configured": True})
    return jsonify({"ok": False, "webhook_configured": False}), 502


def configure_webhook():
    external_url = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
    if BOT_TOKEN and external_url:
        result = telegram("setWebhook", {
            "url": f"{external_url}/webhook",
            **({"secret_token": WEBHOOK_SECRET} if WEBHOOK_SECRET else {})
        })
        log.info("Webhook setup result: %s", result)

configure_webhook()
