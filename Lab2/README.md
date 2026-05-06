# Lab 2- Group 5

## Objective
In this lab, we aim to design an ESP32-based IoT system with MicroPython that integrates a web interface and an LCD display. The system will allow users to control an LED, read sensors, and send custom messages to the LCD through a webserver.

## Task1: LED control

• Add two button ON/OFF on the webpage
• LED on GPIO2 should turn ON or OFF when clicked either ON/OFF button

Evidence: [video showing button click → LED changes](https://youtu.be/yuRcFvDbZHk?si=fEy0RYkMAzvv_OA-)

## Task2: Sensor Read
• Read DHT11 temperature and ultrasonic distance.
• Show values on the web page (refresh every 1-2 seconds).

Screenshot of web page with sensor values: ![Evidence](assets/task2.png)

## Task3: Sensor → LCD

• Add two buttons:
• Show Distance → writes distance to LCD line 1.
• Show Temp → writes temperature to LCD line 2.

Photo of LCD showing correct sensor values after button clicks: ![Evidence](assets/task3.jpg)

## Task4: Textbox → LCD

• Add a textbox + “Send” button on the web page.
• User enters custom text → LCD displays it (scroll if >16 chars).

Evidence: [short video of typing text in browser → appears on LCD](https://youtube.com/shorts/O72cmjVd5oo?si=HBNIsFqDeDONtV2x)

Wiring Photo:
![](assets/wiring_photo.JPG)

• Setup instructions (Wi-Fi, running server)

We start by connecting the ESP32 baord to the sensors, LCD, and LED. The onboard LED is connected to pin 2. The DHT11 temperature and humidity sensor is connected to pin 4. The ultrasonic sensors uses pin 27 as TRIG and pin 26 as ECHO, and the LCD connect SDA to pin 21 and SCL to pin 22, using I2C communication.

After wiring, we open the code in Thonny IDE by update the Wi-Fi SSID and password as well, and later run it. The board will connect to Wi-Fi and display its IP address in the serial monitor. Once connected the web server will be active and able to use. Users can click on the link or copy the IP address paste in the the browser to start interacting with the web server.

• Usage instructions (LED control, sensor buttons, textbox → LCD)

After setup, users can access the IoT system through a web browser by entering the ESP32's IP address.
|Action| Result|
|---------| ------------|
| LED ON | Turn LED ON|
| LED OFF | Turn LED OFF|
| Show Distance| Display the distance on line 1|
| Show Temperature | Display the temperature on line 2| 
| Send| Display message from Textbox|

Flowchart of loop/state:![Evidence](assets/Flowchart_Lab2.png)

Full evidence for all tasks (1-4): [LAB2 - ESP32 IoT Web Server with LED, Sensors & LCD](https://youtu.be/G88ghic58UI?si=RnP9xhqu7Wcla7bV)
