# TASK 1
# ------------------------------------------------------
from machine import Pin
import dht
import time

sensor = dht.DHT22(Pin(33))

# ---------- READ DHT22 ----------
def read_dht22():    
    sensor.measure()      
    temp = sensor.temperature()  # °C
    hum = sensor.humidity()      # %
    return temp, hum

print("DHT22 Sensor Reading Started...")

# ---------- MAIN LOOP ----------
while True:
    try:
        temp, hum = read_dht22()
        
        print(f"Temperature: {temp:.2f}°C")
        print(f"Humidity: {hum:.2f}%")
        print("---------------------------")
        
    except OSError:
        print("Failed to read from DHT22 sensor")
    
    time.sleep(5)  # repeats every 5 seconds