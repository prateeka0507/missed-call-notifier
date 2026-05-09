from flask import Flask, request
import requests
import os

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# These will be set as environment variables on Railway
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")
# Must match WhatsApp Manager exactly (name + language code, e.g. en_US)
TEMPLATE_NAME = os.environ.get("WA_TEMPLATE_NAME", "missed_call_notification")
TEMPLATE_LANGUAGE = os.environ.get("WA_TEMPLATE_LANGUAGE", "en")


def send_whatsapp(phone_number):
    """Send WhatsApp notification to missed caller."""

    phone_number = phone_number.strip()
    if phone_number.startswith("+"):
        phone_number = phone_number[1:]
    if phone_number.startswith("0"):
        phone_number = "91" + phone_number[1:]
    if not phone_number.startswith("91"):
        phone_number = "91" + phone_number

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone_number,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": TEMPLATE_LANGUAGE},
        },
    }

    response = requests.post(url, headers=headers, json=payload)
    print(f"WhatsApp API Response: {response.json()}")
    return response.json()


@app.route("/missed-call", methods=["POST"])
def missed_call_webhook():
    """Exotel hits this URL when a call event happens."""

    data = request.form

    caller_number = data.get("CallFrom", "")
    call_status = data.get("Status", "")
    call_sid = data.get("CallSid", "")

    print(f"📞 Incoming event:")
    print(f"   From   : {caller_number}")
    print(f"   Status : {call_status}")
    print(f"   SID    : {call_sid}")

    if call_status in ["no-answer", "busy", "failed"]:
        print(f"📵 Missed call from {caller_number} - Sending WhatsApp...")
        result = send_whatsapp(caller_number)
        print(f"✅ WhatsApp sent: {result}")
    else:
        print(f"✅ Call was answered - no WhatsApp needed")

    return "OK", 200


@app.route("/", methods=["GET"])
def home():
    """Health check - to verify server is running."""
    return "✅ Missed Call Notifier is Running!", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
