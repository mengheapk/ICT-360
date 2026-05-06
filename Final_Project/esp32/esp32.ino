#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <ESP32Servo.h>
#include <WiFi.h>
#include <WebServer.h>
#include <HTTPClient.h>
#include <SPI.h>
#include <MFRC522.h>
#include <time.h>
#include <WiFiClientSecure.h>
// ===========================
// PIN DEFINITIONS
// ===========================
#define PIR_PIN      27
#define SERVO_PIN    26
#define BUZZER_PIN   25
#define RFID_CS_PIN  16
#define RFID_RST_PIN 17

// ===========================
// WIFI SETTINGS
// ===========================
const char* ssid     = "your_wifi_name";
const char* password = "your_wifi_password";

// ===========================
// TELEGRAM SETTINGS
// ===========================
const char* TELEGRAM_TOKEN   = "your_telegram_token";
const char* TELEGRAM_CHAT_ID = "your_telegram_chat_id";

// ===========================
// NTP SETTINGS
// ===========================
const char* ntpServer          = "pool.ntp.org";
const long  gmtOffset_sec      = 25200;
const int   daylightOffset_sec = 0;

// ===========================
// AUTHORIZED RFID CARDS
// ===========================
const byte authorizedUIDs[][4] = {
  {0x49, 0xEC, 0x02, 0x07},
  {0xCE, 0xEB, 0x07, 0xB5}
};
const char* cardNames[] = {
  "Guest",
  "Mengheap"
};
const int numAuthorized = 2;

// ===========================
// OBJECTS
// ===========================
LiquidCrystal_I2C lcd(0x27, 16, 2);
Servo servo;
WebServer server(80);
MFRC522 rfid(RFID_CS_PIN, RFID_RST_PIN);

// ===========================
// STATE
// ===========================
bool pirTriggered = false;
int snapshotCounter = 0;

// ===========================
// TELEGRAM
// ===========================
void sendTelegramTask(void* param) {
  String* message = (String*)param;

  WiFiClientSecure* client = new WiFiClientSecure;
  client->setInsecure();

  HTTPClient* http = new HTTPClient;
  String url = "https://api.telegram.org/bot" + String(TELEGRAM_TOKEN) + "/sendMessage";

  if (http->begin(*client, url)) {
    http->addHeader("Content-Type", "application/x-www-form-urlencoded");
    String body = "chat_id=" + String(TELEGRAM_CHAT_ID) + "&text=" + *message;
    int code = http->POST(body);
    Serial.println("Telegram code: " + String(code));
    http->end();
  }

  delete http;
  delete client;
  delete message;
  vTaskDelete(NULL);
}

void sendTelegram(String message) {
  // Wait if heap is too low
  if (ESP.getFreeHeap() < 30000) {
    Serial.println("Heap too low for Telegram, skipping");
    return;
  }
  String* msg = new String(message);
  xTaskCreate(sendTelegramTask, "telegram", 8192, msg, 1, NULL);
}

// ===========================
// HELPERS
// ===========================
String getTimestamp() {
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo)) {
    return "unknown";
  }
  char buf[30];
  strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S", &timeinfo);
  return String(buf);
}

void shortBeep() {
  digitalWrite(BUZZER_PIN, HIGH);
  delay(200);
  digitalWrite(BUZZER_PIN, LOW);
}

void longBeep() {
  digitalWrite(BUZZER_PIN, HIGH);
  delay(1000);
  digitalWrite(BUZZER_PIN, LOW);
}

void unlockDoor() {
  servo.write(90);
  delay(5000);
  servo.write(0);
}

int getAuthorizedIndex(byte* uid, byte uidSize) {
  if (uidSize != 4) return -1;
  for (int i = 0; i < numAuthorized; i++) {
    bool match = true;
    for (int j = 0; j < 4; j++) {
      if (uid[j] != authorizedUIDs[i][j]) {
        match = false;
        break;
      }
    }
    if (match) return i;
  }
  return -1;
}

String uidToString(byte* uid, byte uidSize) {
  String result = "";
  for (byte i = 0; i < uidSize; i++) {
    if (uid[i] < 0x10) result += "0";
    result += String(uid[i], HEX);
    if (i < uidSize - 1) result += ":";
  }
  result.toUpperCase();
  return result;
}

// ===========================
// HTTP HANDLERS
// ===========================
void handleGranted() {
  String name = "Unknown";
  if (server.hasArg("name")) {
    name = server.arg("name");
  }

  Serial.println("ACCESS GRANTED: " + name);
  server.send(200, "text/plain", "OK");

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Welcome,");
  lcd.setCursor(0, 1);
  lcd.print(name);

  shortBeep();
  unlockDoor();

  snapshotCounter++;

  sendTelegram("GRANTED (Face): " + name + "\nTime: " + getTimestamp());

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Face or ID card");
}

void handleDenied() {
  Serial.println("ACCESS DENIED");
  server.send(200, "text/plain", "OK");

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Access Denied");
  lcd.setCursor(0, 1);
  lcd.print("Try again");

  longBeep();

  sendTelegram("DENIED (Face): Unknown\nTime: " + getTimestamp());

  delay(3000);
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Face or ID card");
}

void handleMotion() {
  if (pirTriggered) {
    pirTriggered = false;
    server.send(200, "text/plain", "MOTION");
  } else {
    server.send(200, "text/plain", "CLEAR");
  }
}

// ===========================
// SETUP
// ===========================
void setup() {
  Serial.begin(115200);

  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);

  servo.setPeriodHertz(50);
  servo.attach(SERVO_PIN, 500, 2500);
  servo.write(0);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Connecting...");

  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");
  Serial.println("ESP32 IP: " + WiFi.localIP().toString());

  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);
  Serial.println("Time synced via NTP");

  SPI.begin(18, 19, 23, RFID_CS_PIN);
  rfid.PCD_Init();
  Serial.println("RFID ready");

  server.on("/motion", handleMotion);
  server.on("/granted", handleGranted);
  server.on("/denied", handleDenied);
  server.begin();
  Serial.println("HTTP server started");

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("System Ready");
  lcd.setCursor(0, 1);
  lcd.print(WiFi.localIP().toString());
  delay(3000);
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Face or ID card");
}

// ===========================
// LOOP
// ===========================
void loop() {
  server.handleClient();

  // PIR check
  if (digitalRead(PIR_PIN) == HIGH) {
    if (!pirTriggered) {
      pirTriggered = true;
      Serial.println("Motion detected!");
    }
  }

  // RFID check
  if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
    String uid = uidToString(rfid.uid.uidByte, rfid.uid.size);
    Serial.println("Card scanned: " + uid);

    int index = getAuthorizedIndex(rfid.uid.uidByte, rfid.uid.size);

    if (index >= 0) {
      String name = String(cardNames[index]);
      Serial.println("RFID GRANTED: " + name);

      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Welcome,");
      lcd.setCursor(0, 1);
      lcd.print(name);

      shortBeep();
      unlockDoor();

      sendTelegram("GRANTED (RFID): " + name + "\nTime: " + getTimestamp());

      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Face or ID card");

    } else {
      Serial.println("RFID DENIED: Unknown card - " + uid);

      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Unknown Card");
      lcd.setCursor(0, 1);
      lcd.print("Access Denied");

      longBeep();

      sendTelegram("DENIED (RFID): Unknown card\nUID: " + uid + "\nTime: " + getTimestamp());

      delay(3000);
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Face or ID card");
    }

    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
  }

  delay(100);
}