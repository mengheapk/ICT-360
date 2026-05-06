import network
import socket
import dht
import time
from machine import Pin, time_pulse_us, SoftI2C
from machine_i2c_lcd import I2cLcd

# =============================================
# WIFI SETUP
# =============================================
ssid = "your_wifi_name"
password = "your_wifi_password"

wifi = network.WLAN(network.STA_IF)
wifi.active(False)
time.sleep(0.5)
wifi.active(True)
wifi.connect(ssid, password)

print("Connecting to WiFi...")
while not wifi.isconnected():
    time.sleep(1)

ip = wifi.ifconfig()[0]
print("Connected!")
print("ESP32 IP address:", ip)


# =============================================
# LED SETUP
# =============================================
led = Pin(2, Pin.OUT)
led.off()

# =============================================
# SENSOR SETUP
# =============================================
# DHT11 setup
dht_sensor = dht.DHT11(Pin(4))

# Ultrasonic Sensor Pin configuration
TRIG = Pin(27, Pin.OUT)
ECHO = Pin(26, Pin.IN)

def get_distance_cm():
    # Ensure trigger is LOW
    TRIG.value(0)
    time.sleep_us(2)
 
    # Send 10µs pulse
    TRIG.value(1)
    time.sleep_us(10)
    TRIG.value(0)
 
    # Measure echo pulse duration
    duration = time_pulse_us(ECHO, 1, 30000)  # timeout = 30ms
 
    # Check for timeout or invalid readings
    if duration is None or duration <= 0:
        return 0.0
    
    # Distance calculation (cm)
    distance = (duration * 0.0343) / 2
    
    # Filter out unrealistic values
    if distance < 0 or distance > 400:  # Max range ~400cm
        return 0.0
        
    return distance


# =============================================
# WEB SERVER SETUP
# =============================================
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
s = socket.socket()
s.bind(addr)
s.listen(1)

print("Web server running...")

# =============================================
# HTML PAGE
# =============================================
def web_page(temp, hum, dist, show_distance, show_temp, custom_text="", led_state=False):
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ESP32 IoT Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f7fa;
            padding: 20px;
            color: #2d3748;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
        }}
        header {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        h1 {{
            font-size: 24px;
            font-weight: 600;
        }}
        .ip {{
            font-size: 14px;
            color: #718096;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
        }}
        .card {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .card h2 {{
            font-size: 14px;
            color: #718096;
            margin-bottom: 10px;
            text-transform: uppercase;
        }}
        .value {{
            font-size: 32px;
            font-weight: 700;
        }}
        .unit {{
            font-size: 16px;
            color: #a0aec0;
        }}
        .btn-group {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .btn {{
            flex: 1;
            padding: 12px;
            border-radius: 8px;
            font-weight: 600;
            text-align: center;
            text-decoration: none;
            color: white;
        }}
        .green {{ background: #48bb78; }}
        .red {{ background: #f56565; }}
        .blue {{ background: #4299e1; }}
        .orange {{ background: #ed8936; }}
        .gray {{ background: #cbd5e0; color: #2d3748; }}
        input {{
            width: 100%;
            padding: 10px;
            border-radius: 6px;
            border: 1px solid #cbd5e0;
        }}
    </style>
</head>

<body>
<div class="container">

<header>
    <h1>ESP32 IoT Dashboard</h1>
    <div class="ip">IP Address: {ip}</div>
</header>

<div class="card">
    <h2>LED Control</h2>
    <p>Status: <b>{'ON' if led_state else 'OFF'}</b></p>
    <div class="btn-group">
        <a href="/?led=on" class="btn green">LED ON</a>
        <a href="/?led=off" class="btn red">LED OFF</a>
    </div>
</div>

<br>

<div class="grid">
    <div class="card">
        <h2>Temperature</h2>
        <div class="value">{temp}<span class="unit"> °C</span></div>
    </div>
    <div class="card">
        <h2>Humidity</h2>
        <div class="value">{hum}<span class="unit"> %</span></div>
    </div>
    <div class="card">
        <h2>Distance</h2>
        <div class="value">{dist}<span class="unit"> cm</span></div>
    </div>
</div>

<br>

<div class="card">
    <h2>LCD Control</h2>
    <div class="btn-group">
        <a href="/?lcd=distance" class="btn blue">Show Distance</a>
        <a href="/?lcd=temp" class="btn orange">Show Temperature</a>
        <a href="/?lcd=clear" class="btn gray">Clear LCD</a>
    </div>
</div>

<br>

<div class="card">
    <h2>Custom LCD Message</h2>
    <form method="get">
        <input type="text" name="msg" placeholder="Type message..." value="{custom_text}">
        <br><br>
        <button class="btn blue" type="submit">Send</button>
    </form>
</div>

</div>
</body>
</html>"""
    return html

# =============================================
# URL DECODING FUNCTION
# =============================================
def url_decode(encoded_str):
    """Decode URL encoded string"""
    decoded = encoded_str.replace('+', ' ')
    # Handle %XX hex codes manually
    i = 0
    while i < len(decoded):
        if decoded[i] == '%' and i + 2 < len(decoded):
            try:
                hex_code = decoded[i+1:i+3]
                char_code = int(hex_code, 16)
                decoded = decoded[:i] + chr(char_code) + decoded[i+3:]
            except:
                i += 1
        i += 1
    return decoded

# =============================================
# LCD SCROLLING FUNCTIONS
# =============================================
def scroll_text(lcd, text, line=0, delay=0.3, iterations=2):
    """Scroll text on LCD line if longer than 16 characters"""
    if len(text) <= 16:
        # Text fits, just display it
        lcd.move_to(0, line)
        # Pad with spaces to fill 16 characters
        padded_text = text + " " * (16 - len(text))
        lcd.putstr(padded_text)
        return
    
    # Text is too long, scroll it
    padded_text = text + "   "  # Add spaces for smooth scrolling
    
    for _ in range(iterations):
        for i in range(len(padded_text)):
            lcd.move_to(0, line)
            chunk = padded_text[i:i+16]
            # Pad the chunk to 16 characters
            if len(chunk) < 16:
                chunk = chunk + " " * (16 - len(chunk))
            lcd.putstr(chunk)
            time.sleep(delay)

# =============================================
# MAIN LOOP
# =============================================
I2C_ADDR = 0x27
i2c = SoftI2C(sda=Pin(21), scl=Pin(22), freq=400000)
lcd = I2cLcd(i2c, I2C_ADDR, 2, 16)

# Store current LCD state and previous state
show_distance = False  # Track if distance is displayed
show_temp = False      # Track if temperature is displayed
prev_show_distance = False
prev_show_temp = False
custom_message = ""    # Store custom message
led_state = False      # Track LED state

while True:
    try:
        # Read DHT11
        dht_sensor.measure()
        temp = dht_sensor.temperature()
        hum = dht_sensor.humidity()
        
        # Read distance
        distance = round(get_distance_cm(), 2)
        
        print(f"Temperature: {temp} °C, Humidity: {hum} %, Distance: {distance} cm")
        
        # Wait for a client with timeout
        s.settimeout(1.0)  # 1 second timeout
        try:
            conn, addr = s.accept()
            conn.settimeout(0.5)
            request = conn.recv(1024).decode()
            
            # Parse LCD control requests
            if "GET /?lcd=distance" in request:
                show_distance = True  # Always turn ON distance
                custom_message = ""  # Clear custom message when showing sensors
                print(f"Distance turned ON: {show_distance}")
            elif "GET /?lcd=temp" in request:
                show_temp = True  # Always turn ON temperature
                custom_message = ""  # Clear custom message when showing sensors
                print(f"Temperature turned ON: {show_temp}")
            elif "GET /?lcd=clear" in request:
                show_distance = False  # Clear both states
                show_temp = False
                custom_message = ""
                print("LCD cleared - both states set to OFF")
            
            # Parse LED control requests
            elif "GET /?led=on" in request:
                led_state = True
                led.on()
                print("LED turned ON")
            elif "GET /?led=off" in request:
                led_state = False
                led.off()
                print("LED turned OFF")
            
            # Parse custom message request
            if "GET /?msg=" in request:
                # Extract message from URL parameter
                msg_start = request.find("msg=") + 4
                msg_end = request.find(" ", msg_start)
                if msg_end == -1:
                    msg_end = request.find("HTTP", msg_start)
                if msg_end > msg_start:
                    custom_message = request[msg_start:msg_end]
                    print(f"Raw message received: {custom_message}")
                    # Proper URL decode
                    custom_message = url_decode(custom_message)
                    print(f"Decoded message: {custom_message}")
                    # Clear sensor displays when custom message is sent
                    show_distance = False
                    show_temp = False
                    print(f"Custom message received: {custom_message}")
                else:
                    print("Failed to extract message from request")
            
            # Generate and send the web page
            response = web_page(temp, hum, distance, show_distance, show_temp, custom_message, led_state)
            conn.send("HTTP/1.1 200 OK\n")
            conn.send("Content-Type: text/html\n")
            conn.send("Connection: close\n\n")
            conn.sendall(response)
            conn.close()
        except OSError:
            # Timeout occurred - no client connected, continue loop
            pass

        # LCD Display - only update when state changes
        if show_distance != prev_show_distance or show_temp != prev_show_temp or custom_message != "":
            lcd.clear()
            prev_show_distance = show_distance
            prev_show_temp = show_temp
            print("LCD state changed, clearing display")
        
        if custom_message:
            # Display custom message (scroll if needed)
            print(f"Processing custom message: '{custom_message}' (length: {len(custom_message)})")
            if len(custom_message) <= 16:
                # Short message, display on first line
                lcd.move_to(0, 0)
                # Pad with spaces to fill 16 characters
                padded_msg = custom_message + " " * (16 - len(custom_message))
                lcd.putstr(padded_msg)
                print(f"LCD: Showing custom message: {custom_message}")
            else:
                # Long message, scroll on first line
                print(f"LCD: Scrolling long message: {custom_message}")
                scroll_text(lcd, custom_message, line=0, delay=0.2, iterations=1)
                print(f"LCD: Scrolling custom message: {custom_message}")
        elif show_distance and show_temp:
            # Show both values
            lcd.move_to(0, 0)
            dist_str = f"Dist: {distance} cm"
            # Pad to exactly 16 characters to clear any leftover characters
            dist_str = dist_str[:16] + " " * (16 - len(dist_str[:16]))
            lcd.putstr(dist_str)
            lcd.move_to(0, 1)
            temp_str = f"Temp: {temp} Celcius"
            # Pad to exactly 16 characters to clear any leftover characters
            temp_str = temp_str[:16] + " " * (16 - len(temp_str[:16]))
            lcd.putstr(temp_str)
            if show_distance != prev_show_distance or show_temp != prev_show_temp:
                print("LCD: Showing both distance and temperature")
        elif show_distance:
            # Show distance only on line 1
            lcd.move_to(0, 0)
            dist_str = f"Dist: {distance} cm"
            # Pad to exactly 16 characters to clear any leftover characters
            dist_str = dist_str[:16] + " " * (16 - len(dist_str[:16]))
            lcd.putstr(dist_str)
            if show_distance != prev_show_distance:
                print("LCD: Showing distance on line 1")
        elif show_temp:
            # Show temperature only on line 2
            lcd.move_to(0, 1)
            temp_str = f"Temp: {temp} Celcius"
            # Pad to exactly 16 characters to clear any leftover characters
            temp_str = temp_str[:16] + " " * (16 - len(temp_str[:16]))
            lcd.putstr(temp_str)
            if show_temp != prev_show_temp:
                print("LCD: Showing temperature on line 2")
        elif show_distance != prev_show_distance or show_temp != prev_show_temp or custom_message != "":
            # Both turned off - clear LCD once
            lcd.clear()
            print("LCD: Cleared (both off)")
        
        # Reset custom_message after displaying once
        if custom_message:
            print(f"Resetting custom_message after display")
            custom_message = ""
        
    except Exception as e:
        print("Error:", e)
        time.sleep(2)
