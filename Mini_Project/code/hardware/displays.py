# hardware/displays.py
# Controls: TM1637 (4-digit 7-segment) + LCD I2C 16x2

from machine import Pin, SoftI2C
import time
from config import PIN_TM_CLK, PIN_TM_DIO, PIN_LCD_SDA, PIN_LCD_SCL

_SEG = [
    0x3F, 0x06, 0x5B, 0x4F, 0x66,
    0x6D, 0x7D, 0x07, 0x7F, 0x6F,
]
_SEG_LETTERS = {
    'A': 0x77, 'b': 0x7C, 'C': 0x39, 'd': 0x5E,
    'E': 0x79, 'F': 0x71, 'H': 0x76, 'L': 0x38,
    'n': 0x54, 'O': 0x3F, 'P': 0x73, 'S': 0x6D,
    'U': 0x3E, ' ': 0x00, '-': 0x40,
}

class TM1637:
    def __init__(self, clk_pin, dio_pin, brightness=7):
        self.clk = Pin(clk_pin, Pin.OUT)
        self.dio = Pin(dio_pin, Pin.OUT)
        self.brightness = min(7, max(0, brightness))
        self._start()
        self.clear()

    def _delay(self): time.sleep_us(10)

    def _start(self):
        self.dio.value(1); self.clk.value(1); self._delay()
        self.dio.value(0); self._delay()
        self.clk.value(0); self._delay()

    def _stop(self):
        self.dio.value(0); self._delay()
        self.clk.value(1); self._delay()
        self.dio.value(1); self._delay()

    def _write_byte(self, byte):
        for _ in range(8):
            self.dio.value(byte & 1)
            byte >>= 1
            self._delay()
            self.clk.value(1); self._delay()
            self.clk.value(0); self._delay()
        self.dio.value(1)
        self.clk.value(1); self._delay()
        self.clk.value(0); self._delay()

    def _write_segments(self, segs):
        self._start()
        self._write_byte(0x40)
        self._stop()
        self._start()
        self._write_byte(0xC0)
        for seg in segs: self._write_byte(seg)
        self._stop()
        self._start()
        self._write_byte(0x88 | self.brightness)
        self._stop()

    def clear(self):
        self._write_segments([0x00, 0x00, 0x00, 0x00])

    def show_text(self, text):
        while len(text) < 4:
            text = text + ' '
        text = text[:4]
        segs = []
        for ch in text:
            if ch.isdigit():
                segs.append(_SEG[int(ch)])
            else:
                segs.append(_SEG_LETTERS.get(ch.upper(), 0x00))
        self._write_segments(segs)

    def show_slots(self, available):
        if available == 0:
            self.show_text("FULL")
        else:
            self.show_text("F" + str(available) + "  ")


LCD_BACKLIGHT  = 0x08
LCD_ENABLE_BIT = 0x04

class LCD_I2C:
    def __init__(self, sda_pin, scl_pin, addr=0x27, freq=400000):
        self.i2c  = SoftI2C(sda=Pin(sda_pin), scl=Pin(scl_pin), freq=freq)
        self.addr = addr
        time.sleep_ms(200)
        self._init_lcd()

    def _write_i2c(self, data):
        self.i2c.writeto(self.addr, bytes([data | LCD_BACKLIGHT]))

    def _pulse_enable(self, data):
        self._write_i2c(data | LCD_ENABLE_BIT); time.sleep_us(1)
        self._write_i2c(data & ~LCD_ENABLE_BIT); time.sleep_us(50)

    def _send(self, value, mode=0):
        high = (value & 0xF0) | mode
        low  = ((value << 4) & 0xF0) | mode
        self._pulse_enable(high)
        self._pulse_enable(low)

    def _command(self, cmd): self._send(cmd, mode=0)
    def _char(self, ch):     self._send(ord(ch), mode=1)

    def _init_lcd(self):
        time.sleep_ms(50)
        for _ in range(3):
            self._pulse_enable(0x30); time.sleep_ms(5)
        self._pulse_enable(0x20); time.sleep_ms(1)
        self._command(0x28); self._command(0x0C)
        self._command(0x01); time.sleep_ms(2)
        self._command(0x06)

    def clear(self):
        self._command(0x01); time.sleep_ms(2)

    def set_cursor(self, col, row):
        self._command(0x80 | (col + [0x00, 0x40][row]))

    def print(self, text, col=0, row=0):
        self.set_cursor(col, row)
        while len(text) < 16:
            text = text + ' '
        text = text[:16]
        for ch in text: self._char(ch)

    def show_status(self, line1, line2):
        self.print(line1, col=0, row=0)
        self.print(line2, col=0, row=1)


tm  = TM1637(clk_pin=PIN_TM_CLK, dio_pin=PIN_TM_DIO, brightness=7)
lcd = LCD_I2C(sda_pin=PIN_LCD_SDA, scl_pin=PIN_LCD_SCL)


def update_tm1637(slots_available):
    tm.show_slots(slots_available)

def update_lcd(state):
    slots    = state["slot_status"]
    avail    = state["slots_available"]
    total    = state["slots_total"]
    gate     = "OPN" if state["gate_open"] else "CLS"
    temp     = str(state["temp"])
    hum      = str(state["humidity"])

    slot_str = "".join(["[X]" if s else "[ ]" for s in slots])
    free_str = "FULL" if avail == 0 else (str(avail) + "/" + str(total))
    line1    = slot_str + " " + free_str
    line2    = temp + "C " + hum + "% GT:" + gate

    lcd.show_status(line1, line2)

def lcd_startup_message():
    lcd.show_status(" Smart Parking  ", " Connecting...  ")

def lcd_online_message(ip):
    lcd.show_status(" System Online! ", ip[:16])