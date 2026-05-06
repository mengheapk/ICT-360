# TASK 4
# ------------------------------------------------------
import network
import urequests
import time
import machine
from machine import Pin
import dht

# -------- WIFI --------
SSID = "your_wifi_name"
PASSWORD = "your_wifi_password"

# -------- GLOBAL STATE VARIABLE --------
alert_active = False
relay_state = False
last_alert_time = 0
last_update_time = 0  # For updates while cooling
update_interval = 5  # seconds for cooling updates
alert_interval = 5  # seconds
last_temp = 0
auto_off_sent = False
last_update_id = 0
cooling_mode = False 

# -------- TELEGRAM SETTINGS --------
BOT_TOKEN = "your_telegram_bot_token"
CHAT_ID = "your_telegram_chat_id"

URL_SEND = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
URL_GET = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"

# -------- HARDWARE --------
sensor = dht.DHT22(Pin(33))
relay = Pin(15, Pin.OUT)
relay.off()

# -------- TEMPERATURE THRESHOLD --------
T = 30 # celcius

# ---------- WIFI CONNECT ----------
def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    
    if not wifi.isconnected():
        print("Connecting to Wifi...")    
        wifi.connect(SSID, PASSWORD)

        timeout = 15
        while not wifi.isconnected() and timeout > 0:
            print('.', end='')
            time.sleep(1)
            timeout -= 1
    
    if wifi.isconnected():
        print("\nWiFi connected:", wifi.ifconfig())
        return True
    else:
        print('\nFailed to connect to WiFi')
        return False

def ensure_wifi():
    wifi = network.WLAN(network.STA_IF)
    if not wifi.isconnected():
        print("WiFi disconnected, attempting to reconnect...")
        return connect_wifi()
    return True

# ---------- READ DHT22 ----------
def read_dht22():
    global last_temp
    try:
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()

        if temp is not None:
            last_temp = temp
            print(f"Temperature: {temp:.2f}°C, Humidity: {hum:.2f}%")
            return temp, hum
        else:
            print("Failed to read from DHT22")
            return None, None
    except Exception as e:
        print("DHT22 read error:", e)
        return None, None

# ---------- TRY TO RECEIVE COMMAND ----------
def receive_command():
    global alert_active, relay_state, auto_off_sent, last_update_id

    if not ensure_wifi():
        return
    
    try:
        url = f"{URL_GET}?offset={last_update_id + 1}"
        r = urequests.get(url)
        data = r.json()
        r.close()

        if data["ok"] and "result" in data:
            for update in data["result"]:
                # Update the last processed update ID
                current_id = update["update_id"]
                if current_id > last_update_id:
                    last_update_id = current_id
                
                # Check if message contains text
                if "message" in update and "text" in update["message"]:
                    message_text = update["message"]["text"].strip()
                    print(f"Received message: {message_text}")

                    # Only process /on and /status commands
                    if message_text.lower() in ["/on", "/on@iot_group5bot"]:
                        process_on_command()
                    
                    elif message_text.lower() in ["/status", "/status@iot_group5bot"]:
                        process_status_command()
                    
                    # All other messages are ignored
                    else:
                        print(f"Ignored message: {message_text}")
        
    except Exception as e:
        print(f"Failed to get Telegram updates: {e}")

# ---------- SEND MESSAGE FROM BOT ----------
def send_message(message):
    if not ensure_wifi():
        print("Wifi disconnected, cannot send message")
        return False
    
    data = {
        "chat_id": CHAT_ID,
        "text": message
    }
    
    try:
        r = urequests.post(URL_SEND, json=data)
        r.close()
        print(f"\nTelegram Message sent:\n{message}\n")
        return True         
    except Exception as e:
        print(f"Failed to send Telegram message: {e}")
        return False

# ---------- SEND COOLING UPDATE ----------
def send_cooling_update():
    temp, hum = read_dht22()
    
    if temp is None:
        temp = last_temp
        hum = "N/A"
    
    update_msg = "**SYSTEM COOLING DOWN**\n"
    update_msg += f"Current Temperature: {temp:.2f}°C\n"
    update_msg += f"Current Humidity: {hum:.2f}%\n"
    
    send_message(update_msg)
    print(f"Cooling update sent - Temp: {temp:.2f}°C, Hum: {hum:.2f}%")

# ---------- PROCESS /ON COMMAND ----------
def process_on_command():
    global alert_active, relay_state, auto_off_sent, cooling_mode, last_update_time
    
    relay.on()
    relay_state = True
    alert_active = False  # Stop alerts
    auto_off_sent = False  # Reset auto-off flag
    cooling_mode = True # Activate cooling mode
    last_update_time = time.time()
    
    # Send initial cooling started message
    temp, hum = read_dht22()
    if temp is None:
        temp = last_temp
        hum = "N/A"

    start_msg = "**COOLING SYSTEM ACTIVATED**\n"
    start_msg += f"Starting Temperature: {temp:.2f}°C\n"
    start_msg += f"Starting Humidity: {hum:.2f}%\n"
    start_msg += "Updating every 5 seconds..."
    
    send_message(start_msg)
    print("Cooling System turned ON via Telegram /on command")

# ---------- PROCESS /STATUS COMMAND ----------
def process_status_command():
    temp, hum = read_dht22()
    
    # Use last valid reading if current read fails
    if temp is None:
        temp = last_temp
    
    status_msg = f"Temperature: {temp:.2f}°C\n"
    
    if hum is not None:
        status_msg += f"Humidity: {hum}%\n"
    
    status_msg += f"Relay: {'ON' if relay_state else 'OFF'}\n"
    
    send_message(status_msg)
    print("Status sent via Telegram\n")

# ========== ALERT AND CONTROL FUNCTIONS ==========
def check_temp_conditions():
    global alert_active, relay_state, last_alert_time, auto_off_sent, cooling_mode, last_update_time
    
    temp, hum = read_dht22()
    
    if temp is None:
        return  # Skip if sensor read failed
    
    current_time = time.time()
    
    # Condition 1: Temperature below 30°C
    if temp < T:
        # Turn relay OFF if it was ON
        if relay_state:
            relay.off()
            relay_state = False
            cooling_mode = False # Deactivate cooling mode
            
            # Send auto-OFF notice once
            if not auto_off_sent:
                send_message(f"auto-OFF: Temperature below {T}°C")
                auto_off_sent = True
                print("Auto-OFF notice sent")
        
        # Deactivate alerts when temperature drops below threshold
        if alert_active:
            alert_active = False
            send_message("Temperature back to below 30°C")
            print("Alerts stopped - Temperature below 30°C")
    
    # Condition 2: Temperature at or above 30°C
    elif temp >= T:
        # Reset auto-off flag when temp rises
        auto_off_sent = False
        
        # If relay is OFF, activate alert
        if not relay_state:
            alert_active = True
            
            # Send alert every 5 seconds if alert is active
            if alert_active and (current_time - last_alert_time >= alert_interval):
                send_message(f"WARNING, Current Temperature is {temp:.2f}°C. Send /on to turn ON Cooling System!")
                last_alert_time = current_time
                print(f"Alert sent - Temperature: {temp:.2f}°C")
        else:
            # Relay is ON, no alerts needed
            alert_active = False

             # Send cooling updates every 5 seconds
            if cooling_mode and (current_time - last_update_time >= update_interval):
                send_cooling_update()
                last_update_time = current_time


# ---------- MAIN LOOP ----------
def main_loop():
    print("System starting...")
    
    # Initial WiFi connection
    if not connect_wifi():
        print("Failed to connect to WiFi. Retrying in 10 seconds...")
        time.sleep(10)
        machine.reset()  # Restart ESP32
    
    # Send startup message
    send_message("Temperature Monitoring System Activated!\n\n"
                         "**Available Commands:**\n"
                         "/on - Turn relay ON\n"
                         "/status - Check system status\n\n")
    
    while True:
        try:
            # Ensure WiFi is connected
            ensure_wifi()
            
            # Check Telegram for commands (only /on and /status)
            receive_command()
            
            # Check temperature and control system
            check_temp_conditions()
            
            time.sleep(1)
            
        except Exception as e:
            print(f"Error in main loop: {e}")
            time.sleep(5)

# Start the main loop
if __name__ == "__main__":
    main_loop()