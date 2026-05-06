# LAB 5 - Group 5

## Objective

The objective of this project is to design and implement a color-based IoT control system using ESP32 and MicroPython (Thonny), consisting of TCS34725 (color sensor), NeoPixel (RGB LED), and a DC motor. It will include the implementation of edge logic processing to classify colors and control outputs accordingly. For real-time monitoring and manual control will communicate using MIT App Inventor.

## Task1 - RGB Reading

Read values from TCS34725 (color sensor)
Print values to serial monitor

Evidence: ![Evidence](assets/task1.png)

## Task2 - Color Classification

Classification Rules:

| Condition | Color |
|-------|----------|
| R > G & R > B| RED |
| G > R & G > B| GREEN |
| B > R & B > G| BLUE |

Evidence: [Lab5 : Task 2 : Color Classification](https://youtube.com/shorts/-7FZH6Ylosw?si=fiFf_KbSGPDtUomF)

## Task3 - NeoPixel Control

* RED -> NeoPixel shows Red
* GREEN -> NeoPixel shows Green
* BLUE -> NeoPixel shows Blue

Evidence: [Lab5: Task 3 : NeoPixel Control](https://youtu.be/VruvXuBt600?si=Z59NpsFse1nazhYS)

## Task4 - Motor Control (PWM)

| Color | Speed |
|-------|----------|
| RED| PWM = 700 |
| GREEN | PWM = 500 |
| BLUE | PWM = 300 |

Evidence: [Lab5 : Task 4 : Motor Control (PWM)](https://youtu.be/UToWY-ortgU?feature=shared)

## Task5 - MIT App Integration

App requirements:
* Display detected color (Label)
* Buttons: Forward, Stop, Backward
* RGB input boxes (R,G,B)
* Button to set NeoPixel color manually

Evidence: ![Evidence](assets/task5.png)

## Flowchart
![Evidence](assets/flowchart.png)

## MIT App file or screenshots

MIT APP file is located inside the assets. You either click this [MIT APP file](assets/Lab_5.aia) or going to the assets foler manually to check the MIT App file.

## Demo video

Demo Video: [Lab5 : Smart Color Detection & Control with MIT App](https://youtube.com/shorts/gWtnxU7y_rA?si=9aF5M2xd51v6KBV2)

## System logic

| Component | Action | Details |
|-----------|--------|---------|
| TCS34725 | Read RGB values | Via I2C (SDA GPIO22, SCL GPIO21) |
| Color Classification | Classify detected color | R>G&R>B → RED, G>R&G>B → GREEN, B>R&B>G → BLUE |
| NeoPixel | Auto color control | RED → Red, GREEN → Green, BLUE → Blue |
| Motor (PWM) | Auto speed control | RED → 700, GREEN → 500, BLUE → 300 |
| WiFi (HTTP) | Send color to MIT App | Real-time monitoring via HTTP |
| MIT App | Manual override | Forward / Stop / Backward motor control |
| MIT App | Custom NeoPixel | User inputs R, G, B values manually |
| Manual LED Override | Priority control | Manual RGB input overrides auto NeoPixel color |

## Hardware configuration:

The system uses the TCS34725 color sensor connected via I2C through SDA (GPIO22) and SCL (GPIO21) to continuously read RGB values. The NeoPixel RGB LED ring is connected to GPIO23 and powered by 5V. The L298N motor driver is controlled through GPIO14 for PWM speed, and GPIO26 and GPIO27 for motor direction, with the motor powered by an external supply. The ESP32 classifies the detected color as RED, GREEN, or BLUE to automatically adjust both the NeoPixel color and motor speed. The ESP32 also communicates with MIT App Inventor via WiFi using HTTP for real-time monitoring and manual override control.

