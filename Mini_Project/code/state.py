# state.py

state = {
    "slots_total":     3,
    "slots_available": 3,
    "slot_status":     [False, False, False],

    "gate_open":       False,
    "gate_manual":     False,

    "temp":     0,
    "humidity": 0,

    "light_on":     False,
    "light_manual": False,

    "car_at_entry": False,
    "car_at_exit":  False,

    "gate_timer":      0,
    "full_alert_sent": False,
    "temp_alert_sent": False,
}