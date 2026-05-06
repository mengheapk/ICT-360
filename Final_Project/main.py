import face_recognition
import cv2
import numpy as np
import os
import requests
import time
import pickle
import threading
import csv
from datetime import datetime
import signal
import sys

# ===========================
# CONFIG
# ===========================
ESP32_CAM_URL        = "http://esp32_cam_ip"
ESP32_2_URL          = "http://esp32_ip"
KNOWN_FACES_DIR      = "known_faces"
SNAPSHOT_DIR         = "snapshots"
ENCODINGS_FILE       = "face_encodings.pkl"
LOG_FILE             = "local_log.csv"
TOLERANCE            = 0.45
COOLDOWN             = 10
TELEGRAM_TOKEN       = "your_telegram_token"
TELEGRAM_CHAT_ID     = "your_telegram_chat_id"

# ===========================
# SIGNAL HANDLER
# ===========================
def signal_handler(sig, frame):
    print("\nStopping...")
    cv2.destroyAllWindows()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

# ===========================
# SETUP
# ===========================
os.makedirs(SNAPSHOT_DIR, exist_ok=True)

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["datetime", "result", "person", "confidence", "snapshot"])

# ===========================
# LOAD KNOWN FACES
# ===========================
known_encodings = []
known_names = []

if os.path.exists(ENCODINGS_FILE):
    print("Loading saved encodings from cache...")
    with open(ENCODINGS_FILE, "rb") as f:
        data = pickle.load(f)
        known_encodings = data["encodings"]
        known_names = data["names"]
    print(f"Loaded {len(known_encodings)} encodings from cache")
else:
    print("Loading known faces from photos...")
    for person_name in os.listdir(KNOWN_FACES_DIR):
        person_folder = os.path.join(KNOWN_FACES_DIR, person_name)
        if not os.path.isdir(person_folder):
            continue
        for photo in os.listdir(person_folder):
            if photo.startswith("."):
                continue
            photo_path = os.path.join(person_folder, photo)
            image = face_recognition.load_image_file(photo_path)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                known_encodings.append(encodings[0])
                known_names.append(person_name)
                print(f"  Loaded: {person_name} - {photo}")
            else:
                print(f"  No face found in {photo} - skipping")

    with open(ENCODINGS_FILE, "wb") as f:
        pickle.dump({"encodings": known_encodings, "names": known_names}, f)
    print(f"Saved {len(known_encodings)} encodings to cache")

print(f"Total: {len(known_encodings)} face encodings loaded")
print()
print("Press Q to quit")
print()

# ===========================
# HELPERS
# ===========================
snapshot_counter = 0

def log_locally(result, name, confidence, snapshot):
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            result,
            name,
            f"{confidence:.1f}%",
            snapshot
        ])

def save_snapshot(frame):
    global snapshot_counter
    snapshot_counter += 1
    filename = f"{SNAPSHOT_DIR}/img_{snapshot_counter}.jpg"
    def write():
        cv2.imwrite(filename, frame)
        print(f"Snapshot saved: {filename}")
    threading.Thread(target=write, daemon=True).start()
    return filename

def notify_esp32(result, name="Unknown"):
    try:
        if result == "GRANTED":
            url = f"{ESP32_2_URL}/granted?name={name}"
        else:
            url = f"{ESP32_2_URL}/denied"
        response = requests.get(url, timeout=5)
        print(f"ESP32 notified: {result} - {name} -> {response.status_code}")
    except Exception as e:
        print(f"Failed to notify ESP32: {e}")

def send_telegram(message):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, data={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message
        }, timeout=5)
        print(f"Telegram sent: {message}")
    except Exception as e:
        print(f"Telegram failed: {e}")

def recognize_face(frame):
    small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    locations = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, locations)
    results = []
    for (top, right, bottom, left), encoding in zip(locations, encodings):
        top *= 2; right *= 2; bottom *= 2; left *= 2
        matches = face_recognition.compare_faces(known_encodings, encoding, tolerance=TOLERANCE)
        name = "Unknown"
        confidence = 0.0
        distances = face_recognition.face_distance(known_encodings, encoding)
        if len(distances) > 0:
            best = np.argmin(distances)
            confidence = (1 - distances[best]) * 100
            if matches[best]:
                name = known_names[best]
        results.append((name, confidence, (top, right, bottom, left)))
    return results

def boost_saturation(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype("float32")
    h, s, v = cv2.split(hsv)
    s = s * 1.3
    s = np.clip(s, 0, 255)
    hsv = cv2.merge([h, s, v]).astype("uint8")
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

# ===========================
# PIR CHECKER THREAD
# ===========================
pir_triggered = False

def pir_checker():
    global pir_triggered
    while True:
        try:
            response = requests.get(f"{ESP32_2_URL}/motion", timeout=3)
            if response.text.strip() == "MOTION":
                pir_triggered = True
        except:
            pass
        time.sleep(0.5)

threading.Thread(target=pir_checker, daemon=True).start()

# ===========================
# THREADED FRAME READER
# ===========================
latest_frame = None
frame_lock = threading.Lock()
stream_running = True

def stream_reader():
    global latest_frame, stream_running
    bytes_data = b""

    while stream_running:
        try:
            stream = requests.get(
                f"{ESP32_CAM_URL}/stream",
                stream=True,
                timeout=(5, 60)
            )
            print("Stream reader connected!")

            for chunk in stream.iter_content(chunk_size=65536):
                if not stream_running:
                    break
                bytes_data += chunk

                a = bytes_data.find(b'\xff\xd8')
                b = bytes_data.find(b'\xff\xd9')

                if a != -1 and b != -1 and b > a:
                    jpg = bytes_data[a:b+2]
                    bytes_data = bytes_data[b+2:]

                    if len(jpg) > 1000:
                        frame = cv2.imdecode(
                            np.frombuffer(jpg, dtype=np.uint8),
                            cv2.IMREAD_COLOR
                        )
                        if frame is not None and frame.size > 0:
                            frame = boost_saturation(frame)
                            with frame_lock:
                                latest_frame = frame

                if len(bytes_data) > 100000:
                    bytes_data = bytes_data[-50000:]

        except Exception as e:
            print(f"Stream error: {e}, retrying in 3s...")
            time.sleep(3)

# ===========================
# START THREADS
# ===========================
print("Connecting to ESP32-CAM stream...")
t = threading.Thread(target=stream_reader, daemon=True)
t.start()

print("Waiting for first frame...")
while True:
    with frame_lock:
        if latest_frame is not None:
            break
    time.sleep(0.1)

print("Stream connected!")
print("System running - waiting for motion...")
print()

# ===========================
# MAIN LOOP
# ===========================
last_recognition_time = 0
system_active = False
frame_count = 0
results = []

while True:
    with frame_lock:
        if latest_frame is None:
            continue
        frame = latest_frame.copy()

    current_time = time.time()
    display_frame = frame.copy()
    frame_count += 1

    # Check PIR from thread
    if pir_triggered and not system_active:
        pir_triggered = False
        print(">>> Motion detected! Starting face recognition...")
        system_active = True

    # Run recognition every 3rd frame always
    if frame_count % 3 == 0:
        results = recognize_face(frame)

    # Always draw boxes on display
    for name, confidence, box in results:
        top, right, bottom, left = box
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(display_frame, (left, top), (right, bottom), color, 2)
        label = f"{name} ({confidence:.1f}%)"
        cv2.putText(display_frame, label, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # Only trigger door when PIR active and cooldown passed
    if system_active and results and current_time - last_recognition_time > COOLDOWN:
        last_recognition_time = current_time
        system_active = False
        name, confidence, box = results[0]
        snapshot = save_snapshot(frame)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if name != "Unknown":
            print(f">>> GRANTED: {name} ({confidence:.1f}% confidence)")
            notify_esp32("GRANTED", name)
            log_locally("GRANTED", name, confidence, snapshot)
            threading.Thread(
                target=send_telegram,
                args=(f"GRANTED: {name}\nConfidence: {confidence:.1f}%\nTime: {timestamp}",),
                daemon=True
            ).start()
        else:
            print(f">>> DENIED: Unknown ({confidence:.1f}% confidence)")
            notify_esp32("DENIED")
            log_locally("DENIED", "Unknown", confidence, snapshot)
            threading.Thread(
                target=send_telegram,
                args=(f"DENIED: Unknown face\nConfidence: {confidence:.1f}%\nTime: {timestamp}",),
                daemon=True
            ).start()

    cv2.imshow("Face Recognition System", display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        stream_running = False
        break

cv2.destroyAllWindows()
print("System stopped")