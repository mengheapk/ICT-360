# bridge/telegram_handler.py

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import esp32_client as esp32

TELEGRAM_TOKEN = "your_telegram_token"
CHAT_ID        = "your_chat_id"

def send_alert(text):
    try:
        import requests
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": text},
            timeout=5
        )
    except Exception as e:
        print("[ALERT ERROR]", e)

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Commands:\n"
        "/status\n/open\n/close\n"
        "/slots\n/temp\n"
        "/light_on\n/light_off\n/light_auto"
    )

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = esp32.get_status()
    if not s:
        await update.message.reply_text("ESP32 not reachable.")
        return
    await update.message.reply_text(
        f"Smart Parking Status\n"
        f"Slots: {s['slots']}/{s['slots_max']}\n"
        f"Gate: {s['gate']}\n"
        f"Light: {s['light']}\n"
        f"Temp: {s['temp']}C  Humidity: {s['hum']}%\n"
        f"Entry: {'Car detected' if s['car_entry'] else 'Clear'}\n"
        f"Exit:  {'Car detected' if s['car_exit']  else 'Clear'}"
    )

async def slots_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = esp32.get_status()
    if not s:
        await update.message.reply_text("ESP32 not reachable.")
        return
    slot_lines = "\n".join([
        f"  Slot {i+1}: {'Occupied' if occupied else 'Free'}"
        for i, occupied in enumerate(s["slot_status"])
    ])
    await update.message.reply_text(f"Slot Status:\n{slot_lines}\n\nFree: {s['slots']}/{s['slots_max']}")

async def temp_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = esp32.get_status()
    if not s:
        await update.message.reply_text("ESP32 not reachable.")
        return
    await update.message.reply_text(f"Temp: {s['temp']}C\nHumidity: {s['hum']}%")

async def open_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = esp32.open_gate()
    await update.message.reply_text("Gate opened." if ok else "Failed to open gate.")

async def close_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = esp32.close_gate()
    await update.message.reply_text("Gate closed." if ok else "Failed to close gate.")

async def light_on_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = esp32.light_on()
    await update.message.reply_text("Lights ON." if ok else "Failed.")

async def light_off_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = esp32.light_off()
    await update.message.reply_text("Lights OFF." if ok else "Failed.")

async def light_auto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = esp32.light_auto()
    await update.message.reply_text("Lights set to AUTO." if ok else "Failed.")

def build_app():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start",      start_cmd))
    app.add_handler(CommandHandler("status",     status_cmd))
    app.add_handler(CommandHandler("slots",      slots_cmd))
    app.add_handler(CommandHandler("temp",       temp_cmd))
    app.add_handler(CommandHandler("open",       open_cmd))
    app.add_handler(CommandHandler("close",      close_cmd))
    app.add_handler(CommandHandler("light_on",   light_on_cmd))
    app.add_handler(CommandHandler("light_off",  light_off_cmd))
    app.add_handler(CommandHandler("light_auto", light_auto_cmd))
    return app