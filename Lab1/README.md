# Lab 1- Group 5

## Objective

This lab is to build a tiny IOT monitoring node with an ESP32, DHT22 temperature/humidity sensor, and a relay. The ESP32 will send an alerts when the temperature rises above a threshold and lets users control the relay via chat commands. The relay turns off automatically if the temperature drops below the threshold.

## Task 1: Sensor read and print

Every 5 seconds, the sensor will read the DHT22 and print the temperature and humidity with 2 decimals
Evidence:

![Evidence](assets/task1.png)

## Task 2: Telegram Send (Recieve message from telegram)

Implement send_message() and post a test message to your group.
Evidence:

![Evidence](assets/task2.png)

## Task 3: Bot Command

Users instruction:

| Command | Function |
|-------|----------|
| /status | Show temperature, humidity, relay state |
| /on | Turn relay ON |
| /off | Turn relay OFF |

![Evidence](assets/task3.png)

## Task 4: Bot Command (Continue)
When the system is activated, a message will be sent via Telegram bot to notify the users. It will also show a list of available commands (/on and /status) and the temperature will begin to be monitored regularly.

If the temperature is less than 30 degrees celcius and the relay is currently off, there will be no messages sent and nothing to do. Temperature will continue to be monitored regularly.

If the temperature is higher than or equal to 30 degrees celcius and the relay is currently off, alerts or warning messages will be sent via Telegram bot every 5 seconds. Temperature will continue to be monitored regularly. The alert will stop after user enters /on command or after the temperature returns to below 30 degrees celcius by itself (without having to turn on relay).

When the system is cooling down; /on command was received from user, updates of current temperature will be sent every 5 seconds via Telegram bot.

If the temperature becomes less than 30 degrees celcius and the relay is currently on, the relay will turn off automatically and a one-time "auto-OFF" notice will be sent via Telegram bot. Temperature will continue to be monitored regularly.

Evidence: [Click here to visit our Demo](https://youtu.be/sWJ2oLW2hig?si=DK-1rSb4zdRm2def)

Evidence Wiring photo:
![Evidence](assets/wiring_photo.jpg)

| Required Equipment|
|-----------------|
| ESP32 Dev Board|
| DHT22 sensor |
| Relay module |
| jumper wires |
| USB cable + Laptop with Thonny |
| Wi-Fi |

Configuration steps:

First, jumper wires (female to male) connect to the ESP32 to the relay module. The signal wire is connected from D2 (on the ESP32) to the IN pin of the relay. The 5V pin of the ESP32 is connected to DC+ on the relay module, and the GND pin of the ESP32 is connected to DC- on the relay module. This connection allows the ESP32 to control the relay for turning devices ON and OFF.

Second, the female to female jumper wires are used to connect the ESP32 to the DHT22 temperature and humidity sensor. The data wire is connected from ESP32 to the DHT22 sensor. The pin of the ESP32 is connected to the GND pin of the sensor. This enables the ESP32 to read temperature and humidity values from the DHT22 sensor.

Last step will be connect the USB-C to ESP32 and the USB-B to the port of our laptop, running the code using Thonny IDE.

## Wi-Fi settings

| SSID | "YOUR_WIFI_NAME" |
|-------|----------|
| PASSWORD | "YOUR_WIFI_PASSWORD"|

## Telegram Settings

| Bot token | "YOUR_BOT_TOKEN" |
|-------|----------|
| Chat ID | "YOUR_GROUP_CHAT_ID"|

The setup inside the source code with the telegram bot token and chat ID of the group telegram are configured, allowing the ESP32 to send temperature and humidity readings to Telegram and enables remote control of the relay through Telegram command such as turning the relay ON and OFF.

## Instructions for Users:

There will be two command
1. "/status"command: show the status of temperature and humidity and the state of the relay (ON or OFF)
2. "/on" command: to turn the relay ON
3. When the DDHT22 sensor read the temperature to be higher than or equal to 30 celcius (the temperture threshold we set), the relay turn OFF, and will send the alert every 5 seconds until we send the "/on" command in telegram bot.
4. The alerts will stop and the relay will turn ON after recieving the command "/on""
5. It will turn off the relay automaticallly and send one "Auto-off" message once the temperature drop to below 30 celcius.

## Flowchart of loop/state

![Evidence](assets/flowchart.png)

That's the end of Lab1. Thank you.