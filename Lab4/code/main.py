import network, time, machine, ujson
from umqtt.simple import MQTTClient
import mlx90614
import bmp280 
import ds3231
import time

# ── WiFi & MQTT config ──────────────────────────────────────────────
SSID       = "your_wifi_name"
PASSWORD   = "your_wifi_password"
BROKER     = "broker.hivemq.com"
PORT       = 1883
CLIENT_ID  = b"esp32_lab4_group5"
TOPIC      = b"/aupp/esp32/group5"
KEEPALIVE  = 30

# ── I2C & Sensor init ───────────────────────────────────────────────
i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21), freq=100000)
mlx = mlx90614.MLX90614(i2c)
bmp = bmp280.BMP280(i2c)
rtc = ds3231.DS3231(i2c)

# ── MQ-5 ────────────────────────────────────────────────────────────
adc = machine.ADC(machine.Pin(33))
adc.atten(machine.ADC.ATTN_11DB)

# ── Moving average buffer (Task 1) ──────────────────────────────────
GAS_WINDOW  = 5
gas_samples = []

# ── Logic functions ─────────────────────────────────────────────────
def moving_average(new_val):
    gas_samples.append(new_val)
    if len(gas_samples) > GAS_WINDOW:
        gas_samples.pop(0)
    return sum(gas_samples) / len(gas_samples)

def classify_gas(avg):
    if avg < 2100:
        return "SAFE"
    elif avg < 2600:
        return "WARNING"
    else:
        return "DANGER"

def fever_detect(body_temp):
    return 1 if body_temp >= 32.5 else 0

def get_timestamp():
    try:
        dt = rtc.get_time()
        return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
            dt[0], dt[1], dt[2], dt[3], dt[4], dt[5]
        )
    except:
        return "0000-00-00 00:00:00"

# ── WiFi ─────────────────────────────────────────────────────────────
def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to WiFi...")
        wlan.connect(SSID, PASSWORD)
        t0 = time.ticks_ms()
        while not wlan.isconnected():
            if time.ticks_diff(time.ticks_ms(), t0) > 20000:
                raise RuntimeError("Wi-Fi connect timeout")
            time.sleep(0.3)
    print("WiFi Connected:", wlan.ifconfig())

# ── MQTT ─────────────────────────────────────────────────────────────
def make_client():
    return MQTTClient(client_id=CLIENT_ID, server=BROKER, port=PORT, keepalive=KEEPALIVE)

def connect_mqtt(c):
    time.sleep(0.5)
    c.connect()
    print("MQTT connected")

# ── Main loop ─────────────────────────────────────────────────────────
def main():
    wifi_connect()
    client = make_client()

    while True:
        try:
            connect_mqtt(client)

            while True:
                # --- MLX90614 (Task 3) ---
                body_temp  = mlx.read_object_temp()
                fever_flag = fever_detect(body_temp)

                # --- MQ-5 (Task 1 & 2) ---
                raw_gas    = adc.read()
                avg_gas    = moving_average(raw_gas)
                risk_level = classify_gas(avg_gas)

                # --- BMP280 ---
                pressure   = bmp.pressure / 100     # hPa
                altitude   = bmp.altitude           # meters
                room_temp  = bmp.temperature        # °C

                # --- DS3231 timestamp ---
                timestamp  = get_timestamp()

                # --- Print ---
                print("─" * 45)
                print(f"[{timestamp}]")
                print(f"Body Temp : {body_temp:.2f}°C  | Fever    : {fever_flag}")
                print(f"Gas Raw   : {raw_gas}      | Gas Avg  : {avg_gas}")
                print(f"Risk Level: {risk_level}")
                print(f"Room Temp : {room_temp:.2f}°C  | Pressure : {pressure:.2f} hPa")
                print(f"Altitude  : {altitude:.2f} m")

                # --- Build JSON packet ---
                msg = ujson.dumps({
                    "timestamp"  : timestamp,
                    "body_temp"  : round(body_temp, 2),
                    "fever_flag" : fever_flag,
                    "gas_raw"    : raw_gas,
                    "gas_avg"    : avg_gas,
                    "risk_level" : risk_level,
                    "room_temp"  : round(room_temp, 2),
                    "pressure"   : round(pressure, 2),
                    "altitude"   : round(altitude, 2)
                })

                client.publish(TOPIC, msg)
                print("\n" + "Sent:", msg, "\n")

                time.sleep(2)

        except OSError as e:
            print("MQTT error:", e)
            try:
                client.close()
            except:
                pass
            print("Retrying in 3s...")
            time.sleep(3)

<<<<<<< HEAD
main()
=======
main()
>>>>>>> cd3f2f105e7099fc8de5d78243aa73202c17e898
