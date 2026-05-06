# bridge/esp32_client.py

import requests

ESP32_IP = "http://your_esp32_ip"  

def get_status():
    try:
        r = requests.get(f"{ESP32_IP}/status", timeout=5)
        return r.json()
    except Exception as e:
        print("[ESP32 ERROR]", e)
        return None

def open_gate():
    try:
        r = requests.get(f"{ESP32_IP}/open", timeout=5)
        return r.status_code == 200
    except Exception as e:
        print("[ESP32 ERROR]", e)
        return False

def close_gate():
    try:
        r = requests.get(f"{ESP32_IP}/close", timeout=5)
        return r.status_code == 200
    except Exception as e:
        print("[ESP32 ERROR]", e)
        return False

def light_on():
    try:
        r = requests.get(f"{ESP32_IP}/light_on", timeout=5)
        return r.status_code == 200
    except Exception as e:
        print("[ESP32 ERROR]", e)
        return False

def light_off():
    try:
        r = requests.get(f"{ESP32_IP}/light_off", timeout=5)
        return r.status_code == 200
    except Exception as e:
        print("[ESP32 ERROR]", e)
        return False

def light_auto():
    try:
        r = requests.get(f"{ESP32_IP}/light_auto", timeout=5)
        return r.status_code == 200
    except Exception as e:
        print("[ESP32 ERROR]", e)
        return False