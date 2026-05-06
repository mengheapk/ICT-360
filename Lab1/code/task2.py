# TASK 2
# ------------------------------------------------------
import network
import time
import urequests

# -------- WIFI SETTINGS --------
SSID = "YOUR_WIFI_NAME"
PASSWORD = "YOUR_WIFI_PASSWORD"

# -------- TELEGRAM SETTINGS --------
BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_GROUP_CHAT_ID"
URL = "https://api.telegram.org/bot{}/getUpdates".format(BOT_TOKEN)

# ---------- WIFI CONNECT ----------
def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    
    wifi.active(True)
    time.sleep(1)
    
    wifi.connect(SSID, PASSWORD)

    timeout = 15
    while not wifi.isconnected() and timeout > 0:
        print("Connecting to WiFi...")
        time.sleep(1)
        timeout -= 1

    if wifi.isconnected():
        print("WiFi connected:", wifi.ifconfig())
    else:
        print("WiFi connection failed")

    return wifi

def ensure_wifi(wifi):
    if not wifi.isconnected():
        print("WiFi lost, reconnecting...")
        wifi.active(True)
        wifi.connect(SSID, PASSWORD)
        time.sleep(3)

# ---------- TRY TO RECEIVE MESSAGE ----------
def send_message():
    global last_id

    try:
        r = urequests.get(URL + "?offset={}".format(last_id + 1))
        messages = r.json()["result"]
        r.close()

        for msg in messages:
            last_id = msg["update_id"]
            chat_id = msg["message"]["chat"]["id"]
            
            # Only process if message has text
            if "text" in msg["message"] and str(chat_id) == CHAT_ID:
                return msg["message"]["text"]
    
    except:
        return None
            
# -------- MAIN LOOP --------
wifi = connect_wifi()
last_id = 0

while True:
    ensure_wifi(wifi)
    
    text = send_message()
    if text:
        print("Received Message:", text)

    time.sleep(2)