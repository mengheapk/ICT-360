# TASK 3
# ------------------------------------------------------
import network
import urequests
import time
from machine import Pin
import dht
import gc

# -------- WIFI SETTINGS --------
SSID = "YOUR_WIFI_NAME"
PASSWORD = "YOUR_WIFI_PASSWORD"

# -------- TELEGRAM SETTINGS --------
BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_GROUP_CHAT_ID"

COMMANDS = ["/status", "/status@iot_group5bot", 
            "/on", "/on@iot_group5bot", 
            "/off", "/off@iot_group5bot"]

URL_SEND = "https://api.telegram.org/bot{}/sendMessage".format(BOT_TOKEN)
URL = "https://api.telegram.org/bot{}/getUpdates".format(BOT_TOKEN)

# -------- HARDWARE --------
sensor = dht.DHT22(Pin(33))
relay = Pin(15, Pin.OUT)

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

# ---------- READ DHT22 ----------
def read_dht22():
    try:
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()
        return temp, hum
    except Exception as e:
        print("DHT22 read error:", e)
        return None, None

# ---------- RELAY STATE ----------
def relay_state():
    if relay.value() == 0:
        return "OFF"
    else:
        return "ON"

# ---------- TRY TO RECEIVE COMMAND ----------
def receive_command(last_id):
    try:
        r = urequests.get(URL + "?offset={}".format(last_id + 1))
        messages = r.json()["result"]
        r.close()

        for msg in messages:
            last_id = msg["update_id"]
            chat_id = msg["message"]["chat"]["id"]
            
            if "text" in msg["message"] and str(chat_id) == CHAT_ID:
                text = msg["message"]["text"].lower()
                if text in COMMANDS: # Only return if text is a command defined above
                    print("Received Command:", text)
                    return text, last_id
    
    except:
        return None
    
    return None
    
        
# ---------- SEND MESSAGE FROM BOT ----------
def send_message(text):
    try:
        data = {
            "chat_id": CHAT_ID,
            "text": text
        }
        
        r = urequests.post(URL_SEND, json=data)
        r.close()
        
        print("Message sent:", text)
        
    except Exception as e:
        print("Failed to send message:", e)

# ---------- MAIN LOOP ----------
wifi = connect_wifi()
last_id = 0

print("Ready to receive commands!\n")
send_message("\nBot is online.\nType one of the commands: /on, /off, /status\n")

while True:
    try:
        ensure_wifi(wifi)
        result = receive_command(last_id)
        
        text = None
        if result:
            text, last_id = result
        
        if text:
            temp, hum = read_dht22()       
            state = relay_state()
            message = ""
            
            if temp is None or hum is None:
                message = "Sensor error. Please try again."
            
            # /STATUS
            elif text in ["/status", "/status@iot_group5bot"]: 
                message = f"\nTemperature: {temp:.2f}°C\nHumidity: {hum:.2f}%\nRelay: {state}"                

            # /ON      
            elif text in ["/on", "/on@iot_group5bot"]: 
                if state == "OFF":
                    relay.value(1) # turn on relay
                    time.sleep(0.1)
                    state = relay_state() # update state
                    message = f"Relay module is turned {state}"    
                else: # if relay currently ON
                    message = f"Relay module is already {state}" 
            
            # /OFF
            elif text in ["/off", "/off@iot_group5bot"]:
                if state == "ON": 
                    relay.value(0) # turn off relay
                    state = relay_state() # update state
                    message = f"Relay module is turned {state}"  
                else:
                    message = f"Relay module is already {state}"

            # SEND MESSAGE
            send_message(message)
            print("\n")

    except Exception as e:
        print("Error:", e)
    
    time.sleep(5)   # tries every 5 seconds