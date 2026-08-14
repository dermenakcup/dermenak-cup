import os
import requests
from flask import Flask, request, jsonify

BOT_TOKEN = os.environ.get("BOT_TOKEN")
PUBLIC_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is not set")

app = Flask(__name__)
API = f"https://api.telegram.org/bot{BOT_TOKEN}"

def tg(method, data=None):
    r = requests.post(f"{API}/{method}", json=data or {}, timeout=20)
    r.raise_for_status()
    return r.json()

def send(chat_id, text):
    return tg("sendMessage", {"chat_id": chat_id, "text": text})

@app.get("/")
def home():
    return "Dermenak Cup is running!"

@app.post("/webhook")
def webhook():
    update = request.get_json(silent=True) or {}
    message = update.get("message") or {}
    chat_id = (message.get("chat") or {}).get("id")
    text = (message.get("text") or "").strip()

    if not chat_id:
        return jsonify(ok=True)

    if text == "/start":
        send(chat_id,
             "🏆 به درمنک کاپ خوش آمدی!\n\n"
             "⚽ مسابقه پیش‌بینی خانوادگی ما آماده می‌شود.\n\n"
             "🎯 نتیجه دقیق: ۱۰ امتیاز\n"
             "⚽ برنده + اختلاف گل درست: ۷ امتیاز\n"
             "🤝 مساوی درست، نتیجه دقیق غلط: ۷ امتیاز\n"
             "🏆 برنده درست، اختلاف گل غلط: ۵ امتیاز\n"
             "📝 صرف شرکت: ۲ امتیاز")
    elif text == "/help":
        send(chat_id, "🏆 درمنک کاپ\n/start - شروع\n/help - راهنما")
    else:
        send(chat_id, "پیامت دریافت شد 😊 امکانات پیش‌بینی به‌زودی فعال می‌شود.")

    return jsonify(ok=True)

def setup_webhook():
    if PUBLIC_URL:
        try:
            print(tg("setWebhook", {"url": PUBLIC_URL + "/webhook"}))
        except Exception as e:
            print("Webhook setup failed:", e)

setup_webhook()
