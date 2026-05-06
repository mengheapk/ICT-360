# bridge/main_bridge.py

import threading
import time
import esp32_client as esp32
from telegram_handler import build_app, send_alert
from blynk_handler import sync
from dashboard import start_dashboard

def blynk_loop():
    while True:
        try:
            sync(send_alert)
        except Exception as e:
            print("[BLYNK LOOP ERROR]", e)
        time.sleep(5)

def main():
    print("Starting bridge...")
    print("Checking ESP32 connection...")
    s = esp32.get_status()
    if s:
        print(f"ESP32 online - IP: {esp32.ESP32_IP}")
        print(f"Slots: {s['slots']} | Temp: {s['temp']}C | Gate: {s['gate']}")
    else:
        print("ESP32 not reachable - check IP in esp32_client.py")

    t = threading.Thread(target=blynk_loop, daemon=True)
    t.start()
    print("Blynk sync started.")

    start_dashboard()

    app = build_app()
    print("Telegram bot started.")
    app.run_polling()

if __name__ == "__main__":
    main()