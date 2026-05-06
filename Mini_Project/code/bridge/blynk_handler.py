# bridge/blynk_handler.py 

import requests
import esp32_client as esp32

BLYNK_TOKEN  = "your_blynk_token"
BLYNK_SERVER = "https://blynk.cloud/external/api"

_last = {}

def _set(pin, value):
    try:
        requests.get(f"{BLYNK_SERVER}/update?token={BLYNK_TOKEN}&{pin}={value}", timeout=5)
    except Exception as e:
        print("[BLYNK SET ERROR]", e)

def _get(pin):
    try:
        r = requests.get(f"{BLYNK_SERVER}/get?token={BLYNK_TOKEN}&{pin}", timeout=5)
        val = r.json()
        if isinstance(val, list):
            return str(val[0])
        return str(val)
    except Exception as e:
        print("[BLYNK GET ERROR]", e)
        return None

def sync(send_alert):
    s = esp32.get_status()
    if not s:
        return
    light = s["light"]   # push "ON" or "OFF" directly as string
    if light != _last.get("light"):
        _set("v6", light)
        _last["light"] = light

    temp  = s["temp"]
    slots = s["slots"]
    gate  = 1 if s["gate"] == "OPEN" else 0

    if temp != _last.get("temp"):
        _set("v1", temp)
        _last["temp"] = temp

    if slots != _last.get("slots"):
        _set("v2", slots)
        _last["slots"] = slots

    if gate != _last.get("gate"):
        _set("v0", gate)
        _last["gate"] = gate

    for i, occupied in enumerate(s["slot_status"]):
        val = 1 if occupied else 0
        key = f"slot{i}"
        if val != _last.get(key):
            _set(f"v{3+i}", val)
            _last[key] = val

    cmd = _get("v0")
    if cmd is not None and cmd != _last.get("gate_cmd"):
        _last["gate_cmd"] = cmd
        if cmd == "1":
            esp32.open_gate()
        else:
            esp32.close_gate()

    if slots == 0 and _last.get("full_alerted") != True:
        send_alert("Lot FULL - all slots occupied.")
        _last["full_alerted"] = True
    elif slots > 0:
        _last["full_alerted"] = False

    if isinstance(temp, (int, float)) and temp > 35 and _last.get("temp_alerted") != True:
        send_alert(f"High temp alert: {temp}C!")
        _last["temp_alerted"] = True
    elif isinstance(temp, (int, float)) and temp <= 35:
        _last["temp_alerted"] = False