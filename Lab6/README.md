# LAB 6: Smart RFID System with Cloud & SD Logging - Group 5

The objective of this lab is to design and implement a smart RFID-based attendance system using ESP32 and MicroPython (Thonny), consisting of RFID-RC522, SD card, Firestore, and a buzzer. It will identifies the users, logs attendance locally and remotely, and provides real-time feedback.

## System Tasks
The system follows a specific logic flow to manage student attendance.

* Read UID from RFID card

We will use card for detection and to retrieve its unique ID (UID)
* Match UID with student database: Valid Student if match found. If not, Unknown Card.

* Generate current datetime in format: YYYY-MM-DD HH:MM:SS

## Feedback and Data logging Logic

The system reacts differently based on the card status.

| Feature | Valid UID Status (Authorized) | Invalid UID Status (Unauthorized) |
|--------| -------|----------|
| Buzzer Feedback | 0.3 seconds (Short Beep) | 3 seconds (Long Beep) |
| Dispaly Output | Access Granted | "Unknown Card"|
| Local Logging | Saved to SD Card (CSV format) | No data saved |
| Remote Logging | Sent to Firestore | No data sent |
| Data Fields | UID, Name, SID, Major, Datetime | None |

## Hardware configuration:

The system uses the RFID-RC522 sensor connected via SPI 1 through SCK (GPIO18), MOSI (GPIO23), MISO (GPIO19), and CS (GPIO16) to continuously scan for card UIDs [cite: 8, 23-26]. The SD Card Module is connected via SPI 2 using SCK (GPIO14), MOSI (GPIO15), and MISO (GPIO2), with a dedicated CS (GPIO13) for local data logging. The Buzzer is connected to GPIO4 and powered by 5V to provide audio feedback for valid and invalid scans. The ESP32 communicates with Google Firestore via WiFi using HTTP POST requests for real-time remote attendance monitoring. The system automatically classifies the detected UID to trigger either a 0.3s beep for authorized students or a 3s beep for unknown cards while managing data storage accordingly.

## Flowchart:

![Evidence](assets/Lab6.png)

## CSV File: [Download or View CSV Data](./assets/lab6_records.csv)

## Firestore screenshot:
![Evidence](assets/firestore.png)

## Demo Video: https://www.youtube.com/watch?si=j9XpvZo3vhEamYRW&v=uZBBr0wYYyA&feature=youtu.be
