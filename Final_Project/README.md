Final Project: Smart Door Access Control System

A multi-modal IoT door access system combining facial recognition and RFID card scanning with real-time Telegram notifications, local logging, and full hardware feedback.


## Table of Contents
- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Hardware Components](#hardware-components)
- [Pin Configuration](#pin-configuration)
- [Software Stack](#software-stack)
- [How It Works](#how-it-works)
  - [Face Recognition](#face-recognition)
  - [RFID Access](#rfid-access)
  - [Notifications & Logging](#notifications--logging)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Design Decisions](#design-decisions)
- [Challenges & Solutions](#challenges--solutions)
- [Future Improvements](#future-improvements)


## Overview

This project aims to tackle the issue of traditional door lock that rely heavily on physicla keys that can be lost, stolen, or duplicated by replacing that with a smart access control system that:

- Using dlib pretrained model for face recognition (no training required)
- Supports RFID card access for guests
- Sends real-time Telegram alers for every access attempt
- Logs all events locally to a CSV file with snapshots
- Provides hardware feedback via LCD display, servo motor, and buzzer

## System Architecture

```
ESP32-CAM
    |
    | MJPEG stream (WiFi)
    |
Python Server (Mac)
    |-- face_recognition library (dlib pretrained model)
    |-- PIR polling via HTTP
    |-- Telegram notifications
    |-- CSV logging + snapshots
    |
    | HTTP (GRANTED / DENIED)
    |
ESP32 #2
    |-- LCD display
    |-- Servo motor (door lock)
    |-- Buzzer
    |-- PIR sensor
    |-- RFID reader
```

Basically there are three components working together:

| Component | Role |
|---|---|
| ESP32-CAM | Streams live MJPEG video over WiFi |
| Python Server (Mac) | Brain — runs face recognition, decides access |
| ESP32 #2 | Muscles — controls all physical hardware |
 
 ## Hardware Components

| Component | Model | Purpose |
|---|---|---|
| ESP32-CAM | AI Thinker | Live video streaming |
| ESP32 Dev Board | Generic | Hardware control hub |
| ESP32 Expansion Shield | — | Power management |
| PIR Sensor | HC-SR501 | Motion detection |
| Servo Motor | SG90 | Door lock mechanism |
| RFID Reader | MFRC522 | Guest card scanning |
| LCD Display | 16x2 I2C | Status messages |
| Buzzer | Active | Audio feedback |

## Pin Configuration

| Component | Signal | GPIO |
|---|---|---|
| PIR Sensor | Signal | 27 |
| Servo Motor | Signal | 26 |
| Buzzer | Signal | 25 |
| LCD | SDA | 21 |
| LCD | SCL | 22 |
| RFID | MOSI | 23 |
| RFID | MISO | 19 |
| RFID | SCK | 18 |
| RFID | SDA/CS | 16 |
| RFID | RST | 17 |

## Software Stack
 
| Layer | Technology |
|---|---|
| Face Recognition | Python, `face_recognition`, `dlib` |
| Video Streaming | OpenCV, MJPEG over HTTP |
| ESP32 Firmware | Arduino C++ |
| Hardware Control | ESP32 WebServer, FreeRTOS tasks |
| Notifications | Telegram Bot API |
| RFID | MFRC522 Arduino library |
| LCD | LiquidCrystal I2C library |
| Logging | CSV (Python), Telegram group |

## How It Works
### Access Flow
```
Person approaches door
        |
        ▼
PIR detects motion
        |
        ▼
    Two paths:
 
FACE RECOGNITION              RFID CARD
Python captures frame         Card scanned by MFRC522
dlib generates encoding       UID compared to stored list
Compare to known faces
        |                           |
        ▼                           ▼
    MATCH?                      AUTHORIZED?
 
YES → GRANTED                 YES → GRANTED
NO  → DENIED                  NO  → DENIED
        |
        ▼
LCD shows result
Servo unlocks (if granted)
Buzzer beeps
Telegram notification sent
CSV log saved
```
### Face Recognition

The system uses dlib's pretrianed face recogniton model, meaning that no model training required. What the model does is:

- Faces are converted into **128-dimensional embeddings** (a unique numerical fingerprint for each face)
- During **enrollment**: reference photos are loaded from `known_faces/` and embeddings are cached in `face_encodings.pkl`
- During **recognition**: a live frame is captured, a new embedding is generated, and compared against stored ones
- **Match threshold**: Euclidean distance `< 0.45`
- **Confidence score**: `(1 - distance) × 100%`

If wanting to enroll a new person, create a new folder is needed under 'knowns_faces/' with their name and add their photos. Also, we need to delete face_encodings.pkl'to force re-encoding on next run.

## RFID Access

RFID runs as a **parallel, independent access method** — no Python server involved.
 
- Hardware: MFRC522 module communicating via SPI protocol
- Each authorized card has a unique **4-byte UID** hardcoded in ESP32 firmware
- Card scanned → UID extracted → compared to authorized list → instant result
- Named cards: system knows who each card belongs to (e.g., `Guest`, `Mengheap`)
To add a new card, find its UID via Serial Monitor and add it to the `authorizedUIDs` array in `esp32.ino`.

### Notifications & Logging

**Local CSV** ('local_log.csv') saved on the Python server:

| datetime | result | person | confidence | snapshot |
|---|---|---|---|---|
|2026-05-04 15:07:48 | DENIED | Unknown | 52.5% | snapshots/img_1.jpg |
| 2026-05-04 15:07:59 | GRANTE | boromey| 67.5% | snapshots/img_2.jpg |
| 2026-05-04 15:08:09 | GRANTED | dana | 62.9% | snapshots/img_3.jpg |

Snapshot images are saved automatically for every face recognitioin attempt.

Snapshot image:

 Unknown person: ![Evidence](snapshots/img_1.jpg)

Granted access-boromey: ![Evidence](snapshots/img_2.jpg)
Granted access-boromey
Granted access-dana: ![Evidence](snapshots/img_3.jpg)
