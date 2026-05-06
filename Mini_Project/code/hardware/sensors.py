# hardware/sensors.py

from machine import Pin, time_pulse_us
import dht, time
from config import (PIN_TRIG, PIN_ECHO, PIN_IR_SLOTS,
                    PIN_IR_EXIT, PIN_DHT, ULTRASONIC_THRESHOLD_CM)

trig       = Pin(PIN_TRIG, Pin.OUT)
echo       = Pin(PIN_ECHO, Pin.IN)
ir_slots   = [Pin(p, Pin.IN) for p in PIN_IR_SLOTS]
ir_exit    = Pin(PIN_IR_EXIT, Pin.IN)
dht_sensor = dht.DHT11(Pin(PIN_DHT))

def read_ultrasonic():
    trig.off()
    time.sleep_us(2)
    trig.on()
    time.sleep_us(10)
    trig.off()
    duration = time_pulse_us(echo, 1, 30000)
    if duration < 0:
        return 999
    return (duration / 2) / 29.1

def car_at_entry():
    return read_ultrasonic() < ULTRASONIC_THRESHOLD_CM

def car_at_exit():
    return not ir_exit.value()

def read_ir_slots():
    return [not ir.value() for ir in ir_slots]

def read_dht():
    try:
        dht_sensor.measure()
        return dht_sensor.temperature(), dht_sensor.humidity()
    except:
        return None, None