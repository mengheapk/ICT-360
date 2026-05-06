# logic/parking_logic.py

import time
from config import GATE_AUTO_CLOSE_DELAY, TEMP_ALERT_THRESHOLD

def run_logic(state, send_alert):
    now = time.time()
    state["slots_available"] = state["slot_status"].count(False)

    if not state["gate_manual"]:
        if not state["gate_open"]:
            if state["car_at_exit"]:
                state["gate_open"]  = True
                state["gate_timer"] = now
            elif state["car_at_entry"]:
                if state["slots_available"] > 0:
                    state["gate_open"]  = True
                    state["gate_timer"] = now
                else:
                    if not state["full_alert_sent"]:
                        send_alert("Lot FULL - gate blocked.")
                        state["full_alert_sent"] = True

        if state["slots_available"] > 0:
            state["full_alert_sent"] = False

        if state["gate_open"]:
            elapsed = now - state["gate_timer"]
            no_car  = not state["car_at_entry"] and not state["car_at_exit"]
            if elapsed >= GATE_AUTO_CLOSE_DELAY and no_car:
                state["gate_open"] = False

    if not state["light_manual"]:
        state["light_on"] = (state["slots_available"] < state["slots_total"])

    if state["temp"] and state["temp"] > TEMP_ALERT_THRESHOLD:
        if not state["temp_alert_sent"]:
            send_alert(f"High temp alert: {state['temp']}C!")
            state["temp_alert_sent"] = True
    else:
        state["temp_alert_sent"] = False