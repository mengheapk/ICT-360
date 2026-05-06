import network
import time
from machine import Pin, PWM
import urequests as requests
from tm1637 import TM1637

# -------- CONFIGS --------
BLYNK_TOKEN = "YOUR_BLYNK_TOKEN"
BLYNK_API = "http://blynk.cloud/external/api"
ssid = "your_wifi_ssid"
password = "your_wifi_password"

# -------- HARDWARE --------
ir_sensor = Pin(12, Pin.IN)
servo = PWM(Pin(13), freq=50)
tm = TM1637(clk_pin=17, dio_pin=16, brightness=5)

# -------- WIFI --------
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(ssid, password)

print("Connecting to WiFi...")
timeout = 20
while not wifi.isconnected() and timeout > 0:
    time.sleep(1)
    timeout -= 1

if wifi.isconnected():
    print("WiFi connected! IP:", wifi.ifconfig()[0])
else:
    print("Failed to connect to WiFi.")

# -------- BLYNK FUNCTIONS --------
def get_value(vpin):
    if not wifi.isconnected():
        return None
    try:
        url = f"{BLYNK_API}/get?token={BLYNK_TOKEN}&{vpin}"
        response = requests.get(url, timeout=5)
        val = response.text.strip()
        response.close()
        return val
    except Exception as e:
        print(f"Error getting {vpin}: {e}")
        return None

def update_blynk(vpin, value):
    if not wifi.isconnected():
        return
    try:
        val_str = str(value).replace(" ", "%20")
        url = f"{BLYNK_API}/update?token={BLYNK_TOKEN}&{vpin}={val_str}"
        response = requests.get(url, timeout=5)
        response.close()
    except Exception as e:
        print(f"Blynk update failed: {e}")

# -------- SERVO --------
def set_angle(angle):
    if not 0 <= angle <= 180:
        print(f"Invalid angle: {angle}")
        return
    
    # Linear interpolation from min to max duty cycle (using 16 bits)
    duty = int(1638 + (7864 - 1638) * (angle / 180)) 
    servo.duty_u16(duty)
    print(f"Servo: {angle}°")
    time.sleep(0.3)

# -------- STATE VARIABLES --------
set_angle(0)
ir_count = 0
last_ir_state = -1
last_slider_angle = -1
auto_close_time = None 

# -------- MAIN LOOP --------
while True:
    current_time = time.time()
    
    # Get current states from Blynk
    ir_mode_val = get_value("V3")
    slider_val = get_value("V1")
    
    # Skip this iteration if network error
    if ir_mode_val is None:
        print("Network error - retrying...")
        time.sleep(0.5)
        continue
    
    ir_mode = "AUTO" if ir_mode_val == "1" else "MANUAL"
    
    # Parse slider angle
    slider_angle = None
    if slider_val is not None and slider_val != '':
        try:
            slider_angle = int(slider_val)
        except ValueError:
            pass
    
    # Read IR sensor
    ir_value = ir_sensor.value()
    
    # -------- IR DETECTION --------
    if ir_value != last_ir_state:
        if ir_value == 0:  # Detected
            ir_count += 1
            update_blynk("V2", ir_count)
            tm.show_number(ir_count)
            update_blynk("V0", "Detected")
            
            if ir_mode == "AUTO":
                print("AUTO: Opening gate...")
                set_angle(90)
                update_blynk("V0", "Gate Open")
                auto_close_time = current_time + 3  # Close automatically after 3 seconds
        else:  # Not detected
            update_blynk("V0", "Not Detected")
        
        last_ir_state = ir_value
    
    # -------- AUTO CLOSE --------
    if auto_close_time and current_time >= auto_close_time:
        print("AUTO: Closing gate")
        set_angle(0)
        update_blynk("V0", "Gate Closed")
        auto_close_time = None
    
    # -------- MANUAL CONTROL --------
    if slider_angle is not None and slider_angle != last_slider_angle:
        if 0 <= slider_angle <= 180:
            if ir_mode == "MANUAL":
                print(f"MANUAL: Moving to {slider_angle}°")
                set_angle(slider_angle)
                auto_close_time = None  # Cancel any pending auto-close
            else:
                print("Manual control blocked (AUTO mode ON)")
            
            last_slider_angle = slider_angle
    
    time.sleep(0.5)
