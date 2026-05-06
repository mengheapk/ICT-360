# Lab 3 - Group 5

## Objective
In this lab, we designed and implemented an ESP32-based IoT system using Micropython and the Blynk platform, including IR sensor for object detection, a servo motor (SG 90) for physical actuation, and a TM1637 7-segment to dispaly real-time local feedback. We also used the Blynk cloud as well as the mobile application version to remotely control and observe the system behavior.

## Task1: IR Sensor Reading
Using ESP32 to read the digital output from IR Sensor\
The status of the IR Sensor will be displayed as Detected / Not Detected on Blynk.

Evidence showing "Detected" on Blynk:
![Evidence](assets/task1.png)

Evidence showing "Not Detected" on Blynk:
![Evidence](assets/task1.1.png)

## Task2: Servo Motor Control via Blynk
We added a blynk slider widget to control servo position.\
The range that the servo motor can rotate is from 0 to 180 degrees.\
The servo will move according to the slider's instruction.

## ***Note:
For the evidence of this task, we will include it in the video demonstration (at the end of the file).

## Task3: Automatic IR - Servo Action
When this Automatic IR Mode is enabled (controlled via another Blynk widget) and when the IR sensor detects an object, the servo motor will automatically move to 90 degrees position (simulating open gate), and after a 3-second delay, will return back to 0 degrees (simulating close gate).

## ***Note:
Just like task2, the evidence of this task will be included in the video demonstration (at the end of the file).

## Task4: TM1637 Display Integration

The number of times that the IR Sensor detects an object was recorded, displayed on the TM1637, and sent to Blynk to display on a numeric display widget (sent via API).\
For evidence, we also include it in the video demonstration.

## Task5: Manual Override Mode

We implement a Blynk switch to enable / disable `Automatic IR Mode`. When `Automatic IR Mode` is disabled (in Manual Mode), the IR sensor is ignored (will not affect the servo motor, but its count will continue to increment on the TM1637 and Blynk numeric display).

## ***Note
Evidence will be include in video demonstration.

| Required Equipment|
|-----------------|
| ESP32 Dev Board|
| IR sensor |
| Servo Motor |
| TM1637 7-segment dispaly|
| jumper wires |
| USB cable + Laptop with Thonny |
| Wi-Fi |

Configuration steps:\
The system begin with the IR Sensor connected to GPIO 12, functioning as the primary input by monitoring for physical obstacles; when the object is detected, it will send a signal change to the board. Also, it will update a count variable in memory. For the Servo Motor, we connected it to GPIO 13 to send the PWM signal to rotate to a specified angle. The TM1637 7-segment display was connected to two-wire serial protocol which is GPIO 16 and GPIO 17 to refresh the new numerical value.

Wiring Photo:
![Evidence](assets/wiring.jpeg)

Screenshot of Blynk Dashboard:
![Evidence](assets/blynk_dashboard.png)

### Wi-Fi settings

| ssid | "your_wifi_ssid" |
|-------|----------|
| password | "your_wifi_password"|

### Blynk Settings

| BLYNK_TOKEN | "YOUR_BLYNK_TOKEN" |
|-------|----------|
| BLYNK_API | "http://blynk.cloud/external/api"|

### System Access

After setup and running main.py, the ESP32 will connect to Wi-Fi and the Blynk cloud platform.\
Users can control and monitor this using the Blynk mobile or web application.

### System Usage

|Action| Result|
|---------| ------------|
| Switch AUTO Mode ON | Enable automatic IR detection |
| Switch AUTO Mode OFF | Enable manual control |
| Object detected by IR sensor (AUTO Mode) | Servo opens gate (90°) |
| After 3 seconds (AUTO Mode) | Servo closes gate (0°) | 
| Move Slider (0–180) in MANUAL Mode | Servo rotates to selected angle |
| IR detection event | Counter increases by 1 |
| Detection count update | Value displayed on TM1637 |
| Detection count update | Value updated on Blynk (V2) |
| IR detected | Status shows Detected |
| No object detected | Status shows Not Detected |

### How to Run the System

- Connect ESP32 to laptop via USB.
- Open Thonny and run main.py.
- Wait until the message “WiFi connected!” appears.
- Open the Blynk mobile or web application.
- Use the switch to select AUTO or MANUAL mode.
- Observe Servo Motor movement, TM1637 display, and Blynk updates.


Short demo video: this will include the evidence for all tasks (1 to 5)
Evidence: [https://www.youtube.com/shorts/IL1kMNBL1r4?feature=share](https://www.youtube.com/shorts/IL1kMNBL1r4?feature=share)
