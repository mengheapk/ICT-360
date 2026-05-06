# platforms/web_server.py

import socket
import ujson

def _status_json(state):
    return ujson.dumps({
        "slots":     state["slots_available"],
        "slots_max": state["slots_total"],
        "slot_status": state["slot_status"],
        "gate":      "OPEN" if state["gate_open"] else "CLOSED",
        "light":     "ON"   if state["light_on"]  else "OFF",
        "temp":      state["temp"],
        "hum":       state["humidity"],
        "car_entry": state["car_at_entry"],
        "car_exit":  state["car_at_exit"],
    })

def handle_request(conn, state):
    try:
        req = conn.recv(1024).decode()

        if   "GET /open"       in req: state["gate_open"]    = True;  state["gate_manual"]  = True
        elif "GET /close"      in req: state["gate_open"]    = False; state["gate_manual"]  = False
        elif "GET /light_on"   in req: state["light_on"]     = True;  state["light_manual"] = True
        elif "GET /light_off"  in req: state["light_on"]     = False; state["light_manual"] = True
        elif "GET /light_auto" in req: state["light_manual"] = False
        if "GET /status" in req:
            body = _status_json(state)
            conn.send("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n" + body)
        else:
            conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nOK")
    except:
        pass
    finally:
        conn.close()

def start_server():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('', 80))
    s.listen(3)
    s.setblocking(False)
    return s