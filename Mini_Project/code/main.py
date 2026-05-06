# main.py

import time, network
from config import WIFI_SSID, WIFI_PASSWORD
from state import state
from hardware.sensors   import car_at_entry, car_at_exit, read_ir_slots, read_dht
from hardware.actuators import set_gate, set_led
from hardware.displays  import update_tm1637, update_lcd, lcd_startup_message, lcd_online_message
from platforms.web_server import start_server, handle_request
from logic.parking_logic  import run_logic

lcd_startup_message()

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_SSID, WIFI_PASSWORD)
print("Connecting", end="")
while not wlan.isconnected():
    print(".", end="")
    time.sleep(0.5)
ip = wlan.ifconfig()[0]
print(f"\nOnline — IP: {ip}")

lcd_online_message(ip)

server       = start_server()
last_dht     = 0

while True:
    now = time.time()

    state["car_at_entry"] = car_at_entry()
    state["car_at_exit"]  = car_at_exit()
    state["slot_status"]  = read_ir_slots()

    if now - last_dht >= 3:
        temp, hum = read_dht()
        if temp is not None:
            state["temp"]     = temp
            state["humidity"] = hum
        last_dht = now

    run_logic(state, lambda msg: None)   # no alerts from ESP32 side

    set_gate(state["gate_open"])
    set_led(state["light_on"])

    update_tm1637(state["slots_available"])
    update_lcd(state)

    try:
        conn, _ = server.accept()
        handle_request(conn, state)
    except:
        pass

    time.sleep(0.1)