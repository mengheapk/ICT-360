from machine import Pin, I2C, PWM
import time
import tcs34725
import neopixel
import network
import socket

# ── Wi-Fi credentials ──────────────────────────────────────────────────────────
SSID     = "your_wifi_name"
PASSWORD = "your_wifi_password"
PORT     = 8080
# ───────────────────────────────────────────────────────────────────────────────

# Hardware setup
led    = neopixel.NeoPixel(Pin(23), 24)
i2c    = I2C(0, scl=Pin(22), sda=Pin(21))
sensor = tcs34725.TCS34725(i2c)

IN1 = Pin(27, Pin.OUT)
IN2 = Pin(26, Pin.OUT)
ENA = PWM(Pin(14))
ENA.freq(1000)

# State
current_color = "UNKNOWN"
current_speed = 0
direction     = "forward"
manual_led    = False         # True = MIT app controls speed/LED
manual_pwm    = False         # False = color controls speed/LED


# ── Motor ──────────────────────────────────────────────────────────────────────
def apply_motor():
    if direction == "forward":
        IN1.value(1)
        IN2.value(0)
        ENA.duty(current_speed)
    elif direction == "backward":
        IN1.value(0)
        IN2.value(1)
        ENA.duty(current_speed)
    else:
        IN1.value(0)
        IN2.value(0)
        ENA.duty(0)


# ── NeoPixel ───────────────────────────────────────────────────────────────────
def set_neopixel(r, g, b):
    for i in range(24):
        led[i] = (r, g, b)
    led.write()


# ── Color classification ───────────────────────────────────────────────────────
def classify_color(r, g, b):
    if r > g and r > b:
        return "RED"
    elif g > r and g > b:
        return "GREEN"
    elif b > r and b > g:
        return "BLUE"
    else:
        return "UNKNOWN"


def color_logic(r, g, b):
    global current_color, current_speed
    color = classify_color(r, g, b)
    current_color = color

    if not manual_pwm:
        # Only let color set speed when not in manual speed mode
        if color == "RED":
            current_speed = 700
        elif color == "GREEN":
            current_speed = 500
        elif color == "BLUE":
            current_speed = 300
        else:
            current_speed = 0

    if not manual_led:
        if color == "RED":
            set_neopixel(255, 0, 0)
        elif color == "GREEN":
            set_neopixel(0, 255, 0)
        elif color == "BLUE":
            set_neopixel(0, 0, 255)
        else:
            set_neopixel(0, 0, 0)

    print("{} | speed:{} | dir:{}".format(current_color, current_speed, direction))
    apply_motor()


# ── Wi-Fi ──────────────────────────────────────────────────────────────────────
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)
    print("Connecting to Wi-Fi", end="")
    for _ in range(20):
        if wlan.isconnected():
            break
        print(".", end="")
        time.sleep(0.5)
    if wlan.isconnected():
        ip = wlan.ifconfig()[0]
        print("\nConnected! ESP32 IP:", ip)
        return ip
    print("\nWi-Fi failed")
    return None


# ── HTTP ───────────────────────────────────────────────────────────────────────
def parse_request(raw):
    try:
        path_part = raw.split("\r\n")[0].split(" ")[1]
        if "?" in path_part:
            path, qs = path_part.split("?", 1)
            params = {}
            for kv in qs.split("&"):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    params[k] = v
            return path, params
        return path_part, {}
    except:
        return "/", {}

def http_ok(body):
    return (
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: text/plain\r\n"
        "Access-Control-Allow-Origin: *\r\n"
        "Connection: close\r\n\r\n" + body
    )

def handle(path, params):
    global direction, manual_led, manual_pwm, current_speed

    if path == "/status":
        body = "{}|{}|{}".format(current_color, current_speed, direction)

    elif path == "/forward":
        direction = "forward"
        apply_motor()
        body = "OK:forward"

    elif path == "/backward":
        direction = "backward"
        apply_motor()
        body = "OK:backward"

    elif path == "/stop":
        direction = "stop"
        apply_motor()
        body = "OK:stop"

    elif path == "/color":
        r = int(params.get("r", 0))
        g = int(params.get("g", 0))
        b = int(params.get("b", 0))
        set_neopixel(r, g, b)
        manual_led = True
        body = "OK:color"

    elif path == "/autoled":
        manual_led = False
        body = "OK:autoled"

    elif path == "/pwm":
        val = int(params.get("val", 0))
        val = max(0, min(1023, val))   # clamp to valid PWM range
        current_speed = val
        manual_pwm  = True
        apply_motor()
        body = "OK:pwm:{}".format(val)

    elif path == "/autopwm":
        manual_pwm = False
        body = "OK:autopwm"

    else:
        body = "ERROR:unknown"

    return http_ok(body)


# ── Main ───────────────────────────────────────────────────────────────────────
ip = connect_wifi()

if not ip:
    print("Exiting — no WiFi connection.")
    raise SystemExit

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("", PORT))
server.listen(1)
server.setblocking(False)
print("HTTP server on http://{}:{}".format(ip, PORT))

while True:
    r, g, b, c = sensor.read_raw()
    color_logic(r, g, b)

    try:
        conn, addr = server.accept()
        conn.settimeout(2)
        try:
            raw = conn.recv(1024).decode("utf-8")
            path, params = parse_request(raw)
            conn.send(handle(path, params))
        except:
            pass
        finally:
            conn.close()
    except OSError:
        pass

    time.sleep(1)