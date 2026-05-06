# hardware/actuators.py

from machine import Pin, PWM
import time
from config import PIN_SERVO, PIN_LED, SERVO_OPEN_ANGLE, SERVO_CLOSE_ANGLE

servo = PWM(Pin(PIN_SERVO), freq=50)
led   = Pin(PIN_LED, Pin.OUT)

def angle_to_duty(angle):
    return int(1638 + (7864 - 1638) * (angle / 180))

def set_gate(open: bool):
    angle = SERVO_OPEN_ANGLE if open else SERVO_CLOSE_ANGLE
    servo.duty_u16(angle_to_duty(angle))
    time.sleep(0.3)

def set_led(on: bool):
    led.value(1 if on else 0)