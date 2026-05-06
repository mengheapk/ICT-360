# Mini-Project Smart IoT Parking Management System — Group 5

## Table of Contents
1. Introduction
2. Hardware Description
3. System Architecture
4. Software Architecture
5. IoT Integration
6. Working Process Explanation
7. Challenges Faced
8. Future Improvements
9. Conclusion

---

## 1. Introduction

### 1.1 Project Objectives

The objective of this project is to design and implement a complete smart IoT parking management system using an ESP32 microcontroller. The system uses an ultrasonic sensor at the entry point to detect incoming vehicles and a dedicated IR sensor at the exit gate to detect vehicles that are leaving. Additionally, three IR sensors monitor each individual parking slot in real time. A servo motor is used to control the shared gate barrier. The availability of slots is displayed through a TM1637 7-segment display and an LCD I2C screen, so that drivers can get immediate feedback. A DHT11 sensor is also used for measuring the temperature inside the parking area. Lastly, the system integrates three IoT platforms — Telegram Bot, Blynk, and a Web Server Dashboard — providing comprehensive remote monitoring and control from anywhere.

### 1.2 Scope

This project covers the complete hardware design, firmware development, and cloud platform integration of a three-slot smart parking system with a single shared entry and exit gate. The system is implemented as a working prototype using a single ESP32 development board and physical components, making it suitable for scaling to real-world deployments.

---

## 2. Hardware Description

Our system consists of the following hardware components:

### 2.1 ESP32 Board

The ESP32 is the central processing unit of the entire system, providing dual-core processing, built-in Wi-Fi connectivity, multiple GPIO pins, I2C, and PWM output — all of which are vital for connecting every sensor, actuator, and display simultaneously.

All sensors (3 slot IR sensors, 1 exit IR sensor, 1 ultrasonic sensor, 1 DHT11), the servo motor, TM1637, and LCD I2C are all managed by this ESP32 board. Cloud communication with Telegram Bot, Blynk, and the Web Dashboard is handled by a separate laptop bridge that communicates with the ESP32 over HTTP.

### 2.2 Ultrasonic Sensor — HC-SR04

This sensor is positioned at the entry side of the shared gate. It detects incoming vehicles by measuring distance — when an object is detected within 15 cm, the system registers a vehicle at the entry lane. If a parking slot is available, the gate opens automatically.

### 2.3 IR Sensors

Four IR sensors are used in this project:

- **Parking Slot IR Sensors (x3):** Each slot has one IR sensor that emits an infrared beam. When a vehicle is present, the beam is interrupted and the output pin goes LOW (occupied). The output stays HIGH when the slot is empty. The ESP32 tracks real-time occupancy per slot and updates the available count on both displays (TM1637 and LCD I2C).

- **Exit Lane IR Sensor (x1):** One IR sensor is installed at the shared gate on the exit side. When a departing vehicle interrupts the beam, the system immediately opens the gate.

**Full Gate Logic:**

| Car Direction | Step 1 | Step 2 | Step 3 |
|---|---|---|---|
| Entry | Ultrasonic detects car → gate opens (if any available slots)| Car drives through | Both sensors clear for 3 seconds → gate closes |
| Exit | Exit IR detects car → gate opens | Car drives through | Both sensors clear for 3 seconds → gate closes |

Before closing, the system checks that neither the ultrasonic nor the exit IR sensor is detecting a vehicle. This ensures the gate never closes while a car is still passing through.

### 2.4 Servo Motor — SG90

A single SG90 servo motor controls the shared gate barrier, which serves as both the entry and exit point of the parking lot. The servo rotates to 90° to raise the barrier (open) and returns to 0° to lower it (closed).

The gate opens automatically when the ultrasonic sensor detects an incoming vehicle with available slots, or when the exit IR sensor detects a departing vehicle. It can also be operated manually through Telegram Bot, Blynk, and the Web Dashboard.

### 2.5 Temperature & Humidity Sensor — DHT11

The DHT11 monitors ambient temperature inside the parking lot. Readings are shown on the LCD, reported via the Telegram `/temp` and `/status` commands, pushed to the Blynk app, and displayed on the Web Dashboard. If the temperature exceeds 35°C, a high temperature alert is automatically sent to the Telegram group once.

### 2.6 LED Indicator — Onboard GPIO2 (D2)

Parking light control is handled using the built-in LED on the ESP32 board at GPIO2 (D2). The ESP32 sets D2 HIGH to turn the LED on and LOW to turn it off. The light operates in three modes:

- **AUTO mode:** The LED turns on automatically when at least one slot is occupied and turns off when the lot is empty.
- **Manual ON mode:** The LED stays on regardless of slot occupancy.
- **Manual OFF mode:** The LED stays off regardless of slot occupancy.

The mode is controlled via Telegram commands (`/light_on`, `/light_off`, `/light_auto`) and the Web Dashboard buttons.

### 2.7 TM1637 LED Display

The TM1637 is a 4-digit 7-segment LED display that shows the real-time count of available parking slots. It updates immediately whenever a slot status changes. It connects to the ESP32 via CLK and DIO pins.

Display format:
- `F3` — 3 slots free
- `F2` — 2 slots free
- `F1` — 1 slot free
- `FULL` — no slots available

### 2.8 LCD I2C — 16x2

The LCD I2C is used to display detailed system status. It connects to the ESP32 via SDA and SCL pins and shows two lines of information:

- **Line 1:** Individual slot occupancy symbols and available count (e.g., `[X][ ][ ] 2/3`; this means only Slot 1 is occupied)
- **Line 2:** Temperature, humidity, and gate state (e.g., `28C 65% GT:CLS`)

---

## 3. System Architecture

### 3.1 Block Diagram Overview

The system architecture consists of three main layers: the cloud/IoT layer, the processing layer, and the physical layer. The cloud layer consists of the Telegram Bot, Blynk mobile application, and Web Server Dashboard, which allow users to remotely monitor and control the parking system. The ESP32 serves as the central unit running the MicroPython application, managing system logic, device state, and Wi-Fi communication. The physical layer contains sensors, actuators, and display devices.

A key architectural decision is the two-device split: the ESP32 handles only hardware at a 100ms loop speed, while a laptop bridge handles all cloud communication. This ensures the gate responds to vehicles instantly without being delayed by network calls.

![Block Diagram](assets/block-diagram.png)

### 3.2 System Flow Diagram

This flowchart represents the main execution loop of the smart parking system, showing how the firmware continuously manages hardware initialisation, sensor polling, gate control, display updates, and network communication from startup through each iteration of the main loop. Upon startup, the system first verifies Wi-Fi connectivity, continuously attempting to reconnect if the connection is unavailable. Once connected, all hardware components are initialised, including the IR slot sensors, DHT11 temperature sensor, servo motor, and TM1637 display.

The system then enters its main loop, beginning each iteration by reading all sensors — the ultrasonic sensor, IR slot sensors, exit IR sensor, and DHT11. The gate logic is evaluated next: if the exit IR detects a departing vehicle, the gate opens immediately. Otherwise, if the ultrasonic sensor detects a car at the entry point (distance < 15 cm), the system checks slot availability — opening the gate if slots are free, or keeping it closed if the lot is full.

Following the gate logic, the system automatically controls the parking light (LED D2) based on occupancy, updates the TM1637 counter and LCD display, and handles any incoming HTTP requests. The loop concludes with a 0.1-second delay before repeating.

![System Flow Diagram](assets/3.2.png)

### 3.3 Feature Logic

| Feature | Trigger | Action |
|---|---|---|
| Auto gate open (entry) | Ultrasonic detects car, slots available | Servo opens gate |
| Auto gate deny (entry) | Ultrasonic detects car, lot full | Gate stays closed |
| Auto gate open (exit) | Exit IR detects car | Servo opens gate |
| Auto gate close | At least 3 seconds elapsed AND neither sensor detects a vehicle | Servo closes gate |
| Slot occupied | IR sensor beam broken | Slot marked occupied, displays updated |
| Lot full alert | All 3 slots occupied | Telegram alert sent once |
| Temperature alert | Temp exceeds 35C | Telegram alert sent once |
| Auto lighting | Any slot occupied | LED turns on automatically |
| Manual lighting | Telegram command or Web Dashboard button | LED turns on / off |

---

## 4. Software Architecture

### 4.1 Overview

The software is organized into a modular folder structure running on MicroPython on the ESP32, and standard Python on the laptop bridge. Each file has a single responsibility, making the system easy to debug and extend.

**ESP32 (MicroPython):**
```
hardware/
  __init__.py      - marks folder as importable package (required by MicroPython)
  sensors.py       - ultrasonic, IR, and DHT11 readings
  actuators.py     - servo and LED control
  displays.py      - TM1637 and LCD I2C drivers
logic/
  __init__.py      - marks folder as importable package (required by MicroPython)
  parking_logic.py - gate decisions, auto-light, and alert logic
platforms/
  __init__.py      - marks folder as importable package (required by MicroPython)
  web_server.py    - HTTP API serving JSON status and accepting commands
config.py          - all pin assignments and system constants
state.py           - shared state dictionary
main.py            - main hardware loop
```

**Laptop (Python):**
```
bridge/
  esp32_client.py     - HTTP calls to ESP32
  telegram_handler.py - Telegram bot commands
  blynk_handler.py    - Blynk sync and alerts
  dashboard.py        - Web Dashboard server
  index.html          - dashboard frontend (HTML/CSS/JS)
  main_bridge.py      - entry point, starts all services
```

Note: The `__init__.py` files are empty files required by MicroPython to treat subfolders as importable packages. Without them, import statements like `from hardware.sensors import car_at_entry` would fail. They must be present on the ESP32 filesystem even though they contain no code.

### 4.2 Main Control Layer

`main.py` is the entry point on the ESP32. It connects to Wi-Fi, initializes all hardware, starts the web server, and runs the main loop. The loop executes every 100 milliseconds and performs the following steps in order:

1. Read fast sensors every loop iteration (ultrasonic, IR slots, exit IR)
2. Read DHT11 every 3 seconds on a separate timer
3. Run `parking_logic.run_logic()` to update gate and light state
4. Apply actuator states via `set_gate()` and `set_led()`
5. Update TM1637 and LCD displays
6. Accept and handle any incoming HTTP requests

The loop never blocks on network calls — all cloud communication is handled by the laptop bridge separately.

### 4.3 Hardware Layer

The hardware layer abstracts all physical components into clean function calls:

**sensors.py**
- `car_at_entry()` — reads ultrasonic sensor, returns True if distance < 15 cm
- `car_at_exit()` — reads exit IR on GPIO34, returns True if beam is broken
- `read_ir_slots()` — returns a list of 3 booleans for slot occupancy
- `read_dht()` — returns a (temperature, humidity) tuple

**actuators.py**
- `set_gate(bool)` — rotates servo to 90° (open) or 0° (closed)
- `set_led(bool)` — sets GPIO2 HIGH or LOW

**displays.py**
- `update_tm1637()` — shows F3/F2/F1/FULL on the 7-segment display
- `update_lcd()` — shows slot symbols, available count, gate state, and temperature on LCD
- `lcd_startup_message()` — shows connecting screen on boot
- `lcd_online_message()` — shows IP address after Wi-Fi connects

### 4.4 Logic Layer

`parking_logic.py` contains the `run_logic()` function, which is called every main loop iteration. It handles:

**Gate logic:**
- If the gate is closed and the exit IR detects a car, open the gate
- If the gate is closed and the ultrasonic detects a car with slots available, open the gate
- If the gate is closed, the ultrasonic detects a car, but the lot is full, keep the gate closed and trigger a full alert once
- If the gate is open, at least 3 seconds have elapsed since it opened, and neither the ultrasonic nor the exit IR sensor is detecting a vehicle, close the gate
- If the `gate_manual` flag is True, skip all automatic gate logic and respect the manually set state

**Light logic:**
- If the `light_manual` flag is False, automatically set `light_on` based on whether any slot is occupied
- If the `light_manual` flag is True, preserve the manually set state

**Alert logic:**
- Temperature alerts are triggered when temp exceeds 35°C, sent once until the temperature drops back below the threshold

![Evidence](assets/4.4.png)

**Note:**This flowchart illustrates the complete decision flow of the run_logic() function, summarising the gate, light, and temperature alert logic described above.

---

## 5. IoT Integration

### 5.1 Telegram Bot

The Telegram bot runs on the laptop bridge via `telegram_handler.py`. Commands are sent by users in a Telegram group and processed by the bot, which then forwards HTTP requests to the ESP32 where necessary.

**Implemented Commands:**

| Command | Description | Response |
|---|---|---|
| /start | Lists all available commands | Command list |
| /status | Displays the full system status | Slots, gate, light mode, temp, humidity |
| /open | Manually opens the parking gate | Gate opened |
| /close | Manually closes the parking gate | Gate closed |
| /slots | Shows the status of each parking slot | Slot 1, Slot 2, Slot 3 — Free or Occupied |
| /temp | Displays temperature and humidity | Temp (C) and humidity (%) |
| /light_on | Turns the light on | Lights ON |
| /light_off | Turns the light off | Lights OFF |
| /light_auto | Switches LED to auto mode | Lights set to AUTO |

**Automatic Notifications:**
- When all three slots become occupied: "Lot FULL - all slots occupied."
- When temperature exceeds 35°C: "High temp alert: {T}C!"

Note: Gate open/close notifications are sent by the laptop bridge when it detects a state change during its 5-second polling cycle, so there may be a short delay between the physical gate movement and the notification.

**Setup Steps:**
1. Create a bot via BotFather on Telegram and copy the Bot Token
2. Add the token to `bridge/telegram_handler.py` as `TELEGRAM_TOKEN`
3. Send any message to the bot and call getUpdates to retrieve your Chat ID
4. Add the Chat ID to `bridge/telegram_handler.py` as `CHAT_ID`
5. Run `bridge/main_bridge.py` on the laptop to start the bot

**Screenshots:**

- First image: `/start`, `/status`, `/open`, `/close`

![Telegram Bot 1](assets/bot1.png)

- Second image: `/slots`, `/temp`, `/light_off`, `/light_on`

![Telegram Bot 2](assets/bot2.png)

- Third image: `/light_auto` and the automatic lot full notification

![Telegram Bot 3](assets/bot3.png)

### 5.2 Blynk App

The Blynk integration runs on the laptop bridge via `blynk_handler.py`, which polls the ESP32 every 5 seconds and pushes updated values to the Blynk cloud.

**Virtual Pin Mapping:**

| Virtual Pin | Widget | Direction | Description |
|---|---|---|---|
| V0 | Switch | App <-> Bridge | Gate open/close control |
| V1 | Gauge | Bridge -> App | Live temperature reading |
| V2 | Label | Bridge -> App | Available slot count |
| V3 | LED | Bridge -> App | Slot 1 occupancy indicator |
| V4 | LED | Bridge -> App | Slot 2 occupancy indicator |
| V5 | LED | Bridge -> App | Slot 3 occupancy indicator |
| V6 | Label | Bridge -> App | LED status indicator |

**Setup Steps:**
1. Create a Blynk account at blynk.cloud
2. Create a new template — set hardware to ESP32 and connection to Wi-Fi
3. Add datastreams for each virtual pin as per the table above
4. Build the dashboard and assign widgets to each virtual pin
5. Copy the Auth Token from Device Info and paste it into `bridge/blynk_handler.py` as `BLYNK_TOKEN`
6. Run `bridge/main_bridge.py` on the laptop to start syncing

![Blynk Dashboard](assets/blynk.png)

### 5.3 Web Server Dashboard

The ESP32 hosts a lightweight HTTP API on port 8080, accessible by any device on the same Wi-Fi network. It serves a JSON status endpoint at `/status` and accepts control commands via GET requests (`/open`, `/close`, `/light_on`, `/light_off`, `/light_auto`). The full visual dashboard is served by the laptop bridge via `dashboard.py`, which hosts `index.html`.

**Dashboard Features:**

| Section | Element | Description |
|---|---|---|
| Parking Slots | Available count | Shows X/3 in large text, displays FULL when 0 slots remain |
| Individual Slots | Slot 1, 2, 3 | Each slot shows Occupied or Free with a color indicator |
| Gate | Gate status | Shows OPEN or CLOSED |
| Parking Light | Light status | Shows ON, OFF, or AUTO |
| Entry Sensor | Entry sensor | Shows Clear or Detected |
| Exit Sensor | Exit sensor | Shows Clear or Detected |
| Temperature | Live readings | Temperature in °C with NORMAL or ALERT status |
| Gate Control | Buttons | Open Gate and Close Gate buttons |
| Lighting Control | Buttons | Lights ON, Lights OFF, and AUTO buttons |

**Setup Steps:**
1. Flash MicroPython onto the ESP32 and upload all project files
2. Boot the ESP32 and note the IP address printed in the Thonny shell
3. Fill in the ESP32 IP address in `bridge/esp32_client.py` as `ESP32_IP`
4. Run `bridge/main_bridge.py` on the laptop
5. Access the dashboard from any browser on the same Wi-Fi network

![Web Dashboard](assets/web.png)

---

## 6. Working Process Explanation

### 6.1 System Boot Sequence

When the ESP32 powers on and the script `main.py` is run from Thonny IDE, the system begins by displaying a startup message using `lcd_startup_message()`, which shows "Smart Parking / Connecting..." on the LCD screen. The ESP32 then connects to the Wi-Fi network. Once the connection is successful, the device retrieves its IP address and displays it on the LCD using `lcd_online_message(ip)`.

After the connection is established, all hardware components are initialized. The servo motor moves to 0° (closed position), the D2 LED is turned off, and the TM1637 display shows F3 (3 slots free). The web server then starts on port 80.

The Telegram Bot, Blynk Dashboard, and Web Dashboard are launched by running a separate script manually on the laptop by executing, in the terminal at directory `/code/bridge`, the following command: `python main_bridge.py`.

### 6.2 Vehicle Entry Sequence

The system monitors the entry area using an ultrasonic sensor through the `car_at_entry()` function. The sensor is read every 100ms and the system registers a vehicle when the measured distance drops below 15 cm.

At this point, the `run_logic()` function checks whether a manual gate override (`gate_manual`) is active. If manual control is not enabled, the system checks the number of available parking slots (`slots_available`).

If at least one slot is available, the system sets `gate_open = True`, records the current time in `gate_timer`, and calls `set_gate(True)` to rotate the servo motor to 90°, opening the gate.

The gate stays open for a minimum of 3 seconds. After 3 seconds have elapsed, the system checks that neither the ultrasonic nor the exit IR sensor is detecting a vehicle — only when both conditions are met will the gate close. This ensures the gate never closes while a car is still in the middle of passing through.

If all parking slots are occupied, the gate remains closed when a vehicle is detected at the entry lane.

### 6.3 Vehicle Exit Sequence

The `car_at_exit()` function handles exit detection using the IR sensor connected to GPIO34, which is monitored every 100ms. When a departing vehicle interrupts the infrared beam, the system immediately opens the gate by rotating the servo to 90°.

After 3 seconds have elapsed, the system checks that neither the exit IR sensor nor the ultrasonic sensor is detecting a vehicle — only when both conditions are met will the gate close.

### 6.4 Slot Tracking

Each parking slot is monitored by one IR sensor. The `read_ir_slots()` function reads all three sensors every 100 milliseconds.

When a sensor detects a vehicle (signal goes LOW), the corresponding element in the `slot_status[]` array is set to True, indicating the slot is occupied. When the signal returns to HIGH, the slot is marked as False, indicating the space is free.

The TM1637 and LCD displays update automatically whenever slot status changes. If all three slots become occupied, the bridge sends a "Lot FULL - all slots occupied." alert via Telegram Bot.

### 6.5 LED Lighting Control

The D2 LED operates in three modes:

- **Auto mode:** The system automatically controls the LED based on parking activity. The logic sets `light_on = (slots_available < slots_total)`, meaning the LED turns on whenever at least one vehicle is parked and turns off when the lot is completely empty.
- **Manual ON mode:** The LED stays on regardless of how many vehicles are parked. Activated via `/light_on` or the Lights ON button on the dashboard.
- **Manual OFF mode:** The LED stays off regardless of parking activity. Activated via `/light_off` or the Lights OFF button on the dashboard.

Manual modes set the `light_manual` flag to True, which prevents `run_logic()` from overwriting the state. Sending `/light_auto` clears the flag and returns the LED to automatic control.

### 6.6 Remote Control Flow

The system supports remote control through three platforms:

- Commands from Telegram and the Web Dashboard are routed through `esp32_client.py`, which sends HTTP GET requests to the ESP32's API endpoints (`/open`, `/close`, `/light_on`, `/light_off`, `/light_auto`).
- Blynk uses `blynk_handler.py` to poll virtual pins for incoming commands and push updated state values every 5 seconds.

This allows users to monitor and control the parking system through Telegram Bot, Blynk, and the Web Dashboard from any device on the same network.

### 6.7 Temperature and Humidity

The DHT11 is read every 3 seconds using the `last_dht` timer in `main.py`. Temperature and humidity values are stored in the shared state dictionary in `state.py` and served via the `/status` JSON endpoint. Additionally, `parking_logic.py` checks if `temp > 35` and `temp_alerted != True` — if so, it sends "High temp alert: {T}C!" via Telegram Bot and sets `_last['temp_alerted'] = True`. The flag resets when the temperature drops to 35°C or below.

---

## 7. Challenges Faced

Throughout the development of the Smart Parking system, several significant challenges were encountered. One of the most fundamental was managing all hardware components — 3 IR sensors, 1 exit IR sensor, 1 DHT11, 1 servo motor, 1 TM1637, and 1 LCD I2C — on a single ESP32, which required careful GPIO pin planning to avoid conflicts between I2C, PWM, and digital I/O signals. Certain pins such as GPIO12 were found to cause boot failures when connected to components that pull them LOW during startup, requiring rewiring.

Another major challenge was the freezing and gate delay caused by running Telegram and Blynk network calls directly on the ESP32 in the initial design. Network requests blocked the main hardware loop, causing noticeable delays in gate response. This was resolved by adopting a two-device architecture where the ESP32 handles only hardware and a laptop bridge handles all cloud communication.

Maintaining stable Wi-Fi connectivity during long operation was also a challenge, as the network connection occasionally dropped. Additionally, time management was difficult due to different schedules among team members, but the project was still completed on time.

---

## 8. Future Improvements

While the current Smart Parking system has successfully demonstrated a functional prototype, there are several directions in which it can be expanded and improved.

One of the most impactful improvements would be the integration of an RFID reader such as the MFRC522 at the gate, which would allow the system to authenticate individual vehicles before entry, with features such as:

- Reserved slots for registered vehicles
- Blacklist support to deny access to unauthorized vehicles
- Subscription-based parking access

Adding an ESP32-CAM at the gate and integrating license plate recognition would enable the system to automatically capture and log license plates on every entry and exit.

Integrating a QR code scanner or NFC reader at the exit gate would enable the system to calculate the duration of each parking session and process payment automatically before the gate opens.

Finally, replacing the laptop bridge with a cloud-hosted server such as a Raspberry Pi or a VPS would make the system fully autonomous — removing the dependency on a laptop being on and connected during operation.

---

## 9. Conclusion

This project successfully demonstrates a fully functional smart IoT parking management system built on an ESP32 microcontroller running MicroPython. The system integrates real-time vehicle detection, automated gate control, slot occupancy monitoring, environmental sensing, and remote control through three IoT platforms.

A key design decision was the two-device architecture that separates hardware control on the ESP32 from cloud communication on the laptop bridge. This ensures the gate responds to vehicles instantly without being delayed by network calls, which was a significant improvement over the single-device approach tested during development.

All project requirements were met — mandatory hardware components are used, all three IoT platforms are functional, and the system runs reliably as a live prototype. The modular code structure also makes the system straightforward to extend, and several directions for future improvement have been identified including RFID authentication, license plate recognition, and automated payment processing.

### Link to Video Demonstration: [Smart Parking System Demonstration](https://youtu.be/2b-KAelsINI?feature=shared)
