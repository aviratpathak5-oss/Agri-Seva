/* ================================================================
   ESP32 SMART GARDEN — FULL CODE
   DHT11 + GAS + SOIL1/2 (digital) + NPK (RS485) + 20x4 LCD + Firebase
   TDS derived from NPK, shown on LCD, sent to Firebase
   2-PAGE DISPLAY, STRICT 20-CHAR ROWS
   ================================================================ */

#include <WiFi.h>
#include <Firebase_ESP_Client.h>
#include <addons/TokenHelper.h>
#include <addons/RTDBHelper.h>
#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// -------------------- WiFi --------------------
#define WIFI_SSID "Airtel_Webdroid"
#define WIFI_PASSWORD "Web@edu2025#"

// -------------------- Firebase --------------------
#define API_KEY "AIzaSyALRf7GTaFU_1l_btBflbhtEJwZKsEDATw"
#define DATABASE_URL "https://project-2625a-default-rtdb.firebaseio.com/"
#define USER_EMAIL "namitsvinode@gmail.com"
#define USER_PASSWORD "123456"

// -------------------- Pins --------------------
#define MQ2_PIN       34
#define SOIL_PIN_1    35
#define SOIL_PIN_2    32
#define DHT_PIN       4
#define DHT_TYPE      DHT11

#define RELAY_PUMP    18
#define RELAY_LED1    19
#define RELAY_LED2    21
#define RELAY_FAN     22

#define LCD_SDA       23
#define LCD_SCL       25
#define LCD_ADDR      0x27
#define LCD_COLS      20
#define LCD_ROWS      4

// NPK via RS485 (MAX485) — hardware UART2
#define RS485_RX      16
#define RS485_TX      17
#define RS485_DE      5
#define SENSOR_BAUD   4800

// -------------------- Relay polarity (ACTIVE LOW) --------------------
const int RELAY_ON  = LOW;
const int RELAY_OFF = HIGH;

// -------------------- Soil sensor mode --------------------
#define SOIL_IS_DIGITAL    1        // 1 = digital module, 0 = analog
#define SOIL_DIGITAL_DRY   1        // 1 = dry, 0 = wet (flip if inverted)

// Analog thresholds (if SOIL_IS_DIGITAL == 0)
#define SOIL_DRY_RAW_MIN   3000
#define SOIL_WET_RAW_MAX   1800

// -------------------- Other thresholds --------------------
#define GAS_THRESHOLD        400
#define TEMP_THRESHOLD       35.0
#define TEMP_HYSTERESIS      2.0
#define HUM_THRESHOLD        80.0

// -------------------- TDS-from-NPK conversion --------------------
// Standard agronomic correlation:
//   TDS (ppm) ≈ (N + P + K) × K_factor
// Empirical: 1 mg/kg of NPK ≈ 1.0–1.5 ppm TDS in soil solution.
// We use 1.3 as a practical default — calibrate with a known sample.
#define NPK_TO_TDS_FACTOR   1.3f
#define TDS_MAX_PPM         5000.0f

// -------------------- Objects --------------------
DHT dht(DHT_PIN, DHT_TYPE);
HardwareSerial rs485(2);
LiquidCrystal_I2C lcd(LCD_ADDR, LCD_COLS, LCD_ROWS);

FirebaseData fbdo;
FirebaseData fbdoStream;
FirebaseAuth auth;
FirebaseConfig config;

// -------------------- NPK Modbus frames --------------------
const byte nitroCmd[] = {0x01, 0x03, 0x00, 0x1E, 0x00, 0x01, 0xE4, 0x0C};
const byte phosCmd[]  = {0x01, 0x03, 0x00, 0x1F, 0x00, 0x01, 0xB5, 0xCC};
const byte potaCmd[]  = {0x01, 0x03, 0x00, 0x20, 0x00, 0x01, 0x85, 0xC0};

#define ERR_TIMEOUT -1
#define ERR_FRAME   -2
#define ERR_CRC     -3

// -------------------- State --------------------
int   gasValue    = 0;
int   soil1Raw    = 0;
int   soil2Raw    = 0;
int   soil1Pct    = 0;
int   soil2Pct    = 0;
float temperature = NAN;
float humidity    = NAN;

int nValue = ERR_TIMEOUT;
int pValue = ERR_TIMEOUT;
int kValue = ERR_TIMEOUT;

float tdsPPM = 0.0;      // derived from NPK

bool pumpState = false;
bool fanState  = false;
bool led1State = true;
bool led2State = true;
bool pumpLatch = false;

String soil1Status = "UNKNOWN";
String soil2Status = "UNKNOWN";
String gasStatus   = "SAFE";
String fanReason   = "OFF";

unsigned long lastSensorRead  = 0;
unsigned long lastDhtRead     = 0;
unsigned long lastNpkRead     = 0;
unsigned long lastUpload      = 0;
unsigned long lastStatusPrint = 0;
unsigned long lastLcdPage     = 0;

const unsigned long READ_INTERVAL     = 2000;
const unsigned long DHT_READ_INTERVAL = 3000;
const unsigned long NPK_READ_INTERVAL = 5000;
const unsigned long UPLOAD_INTERVAL   = 5000;
const unsigned long STATUS_INTERVAL   = 2000;
const unsigned long LCD_PAGE_INTERVAL = 4000;

uint8_t lcdPage = 0;

// ================================================================
//  HELPERS
// ================================================================
void setRelay(int pin, bool on) {
  digitalWrite(pin, on ? RELAY_ON : RELAY_OFF);
}

int analogReadAvg(int pin, int samples = 10) {
  long sum = 0;
  for (int i = 0; i < samples; i++) {
    sum += analogRead(pin);
    delay(2);
    yield();
  }
  return (int)(sum / samples);
}

void lcdLine(uint8_t row, const char *text) {
  char buf[21];
  snprintf(buf, sizeof(buf), "%-20s", text);
  lcd.setCursor(0, row);
  lcd.print(buf);
}

String fmtTemp(float t) {
  if (isnan(t) || t <= 0.0 || t > 60.0) return "--.-";
  return String(t, 1);
}
String fmtHum(float h) {
  if (isnan(h) || h <= 0.0 || h > 100.0) return "--";
  return String((int)h);
}

// ================================================================
//  DHT11 SAFE READ
// ================================================================
bool readDHT11Safe(float &t, float &h) {
  unsigned long t0 = millis();
  t = dht.readTemperature();
  if (millis() - t0 > 100) return false;
  t0 = millis();
  h = dht.readHumidity();
  if (millis() - t0 > 100) return false;
  return (!isnan(t) && !isnan(h) && t > 0.0 && h > 0.0);
}

// ================================================================
//  NPK Modbus
// ================================================================
uint16_t modbusCRC(const byte *buf, byte len) {
  uint16_t crc = 0xFFFF;
  for (byte i = 0; i < len; i++) {
    crc ^= buf[i];
    for (byte b = 0; b < 8; b++) {
      crc = (crc & 1) ? (crc >> 1) ^ 0xA001 : crc >> 1;
    }
  }
  return crc;
}

int readNPKRegister(const byte *cmd) {
  byte response[7];
  byte index = 0;

  while (rs485.available()) rs485.read();

  digitalWrite(RS485_DE, HIGH);
  delay(10);
  rs485.write(cmd, 8);
  rs485.flush();
  delay(3);
  digitalWrite(RS485_DE, LOW);

  unsigned long start = millis();
  while (index < 7 && millis() - start < 500) {
    if (rs485.available()) response[index++] = rs485.read();
    yield();
  }

  if (index < 7) return ERR_TIMEOUT;
  if (response[0] != 0x01 || response[1] != 0x03 || response[2] != 0x02)
    return ERR_FRAME;

  uint16_t crc = modbusCRC(response, 5);
  if (response[5] != (crc & 0xFF) || response[6] != (crc >> 8))
    return ERR_CRC;

  return (response[3] << 8) | response[4];
}

void readNPK() {
  nValue = readNPKRegister(nitroCmd);
  delay(250);
  pValue = readNPKRegister(phosCmd);
  delay(250);
  kValue = readNPKRegister(potaCmd);
}

// ================================================================
//  TDS DERIVED FROM NPK
//  TDS(ppm) = (N + P + K) × NPK_TO_TDS_FACTOR
//  If any NPK is missing (negative), TDS = 0
// ================================================================
float computeTDSFromNPK() {
  if (nValue < 0 || pValue < 0 || kValue < 0) return 0.0f;
  float sum = (float)(nValue + pValue + kValue);
  float ppm = sum * NPK_TO_TDS_FACTOR;
  if (ppm < 0) ppm = 0;
  if (ppm > TDS_MAX_PPM) ppm = TDS_MAX_PPM;
  return ppm;
}

// ================================================================
//  Firebase + WiFi
// ================================================================
void streamCallback(FirebaseStream data) {
  String path = data.dataPath();
  if (path == "/led1" || path == "/") {
    if (data.dataType() == "int" || data.dataType() == "boolean") {
      led1State = data.intData() == 1;
      setRelay(RELAY_LED1, led1State);
    }
  }
  if (path == "/led2" || path == "/") {
    if (data.dataType() == "int" || data.dataType() == "boolean") {
      led2State = data.intData() == 1;
      setRelay(RELAY_LED2, led2State);
    }
  }
}
void streamTimeoutCallback(bool timeout) {}

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) {
    delay(500);
    yield();
  }
  if (WiFi.status() == WL_CONNECTED)
    Serial.printf("WiFi OK IP=%s\n", WiFi.localIP().toString().c_str());
}

void connectFirebase() {
  config.api_key      = API_KEY;
  config.database_url = DATABASE_URL;
  auth.user.email     = USER_EMAIL;
  auth.user.password  = USER_PASSWORD;
  config.token_status_callback = tokenStatusCallback;

  Firebase.reconnectWiFi(true);
  Firebase.begin(&config, &auth);
  Firebase.RTDB.setReadTimeout(&fbdo, 10000);
  Firebase.RTDB.setwriteSizeLimit(&fbdo, "tiny");

  unsigned long t0 = millis();
  while (!Firebase.ready() && millis() - t0 < 30000) {
    delay(500);
    yield();
  }
  if (!Firebase.ready()) {
    Serial.println("Firebase NOT ready");
    return;
  }

  Firebase.RTDB.setInt(&fbdo, "/smart_agri_container/controls/led1", 1);
  Firebase.RTDB.setInt(&fbdo, "/smart_agri_container/controls/led2", 1);
  Firebase.RTDB.setString(&fbdo, "/smart_agri_container/device/status", "online");

  if (!Firebase.RTDB.beginStream(&fbdoStream, "/smart_agri_container/controls"))
    Serial.printf("Stream err: %s\n", fbdoStream.errorReason().c_str());
  Firebase.RTDB.setStreamCallback(&fbdoStream, streamCallback, streamTimeoutCallback);
}

// ================================================================
//  SENSOR READ
// ================================================================
void readSensors() {
  gasValue = analogReadAvg(MQ2_PIN, 5);

#if SOIL_IS_DIGITAL
  int s1 = digitalRead(SOIL_PIN_1);
  int s2 = digitalRead(SOIL_PIN_2);
  soil1Status = (s1 == SOIL_DIGITAL_DRY) ? "DRY" : "WET";
  soil2Status = (s2 == SOIL_DIGITAL_DRY) ? "DRY" : "WET";
  soil1Pct = (soil1Status == "WET") ? 100 : 0;
  soil2Pct = (soil2Status == "WET") ? 100 : 0;
  soil1Raw = s1;
  soil2Raw = s2;
#else
  soil1Raw = analogReadAvg(SOIL_PIN_1, 10);
  soil2Raw = analogReadAvg(SOIL_PIN_2, 10);
  auto classify = [](int raw, String prev) -> String {
    if (raw >= SOIL_DRY_RAW_MIN) return "DRY";
    if (raw <= SOIL_WET_RAW_MAX) return "WET";
    if (prev == "WET" || prev == "DRY") return prev;
    return "DRY";
  };
  soil1Status = classify(soil1Raw, soil1Status);
  soil2Status = classify(soil2Raw, soil2Status);
  soil1Pct = constrain(map(soil1Raw, SOIL_DRY_RAW_MIN, SOIL_WET_RAW_MAX, 0, 100), 0, 100);
  soil2Pct = constrain(map(soil2Raw, SOIL_DRY_RAW_MIN, SOIL_WET_RAW_MAX, 0, 100), 0, 100);
#endif

  gasStatus = (gasValue > GAS_THRESHOLD) ? "GAS DETECTED" : "SAFE";

  // TDS from NPK
  tdsPPM = computeTDSFromNPK();
}

// ================================================================
//  PUMP / FAN LOGIC
// ================================================================
void updatePump() {
  bool anyDry  = (soil1Status == "DRY") || (soil2Status == "DRY");
  bool bothWet = (soil1Status == "WET") && (soil2Status == "WET");
  bool newPump = pumpState;
  if (anyDry)  { newPump = true;  pumpLatch = true;  }
  if (bothWet) { newPump = false; pumpLatch = false; }
  if (pumpLatch) newPump = true;
  if (newPump != pumpState) {
    pumpState = newPump;
    setRelay(RELAY_PUMP, pumpState);
    Serial.printf(">>> PUMP %s\n", pumpState ? "ON" : "OFF");
  }
}

void updateFan() {
  bool gasAlarm = (gasStatus == "GAS DETECTED");
  bool tempTrigger;
  if (fanState) tempTrigger = (temperature > (TEMP_THRESHOLD - TEMP_HYSTERESIS));
  else          tempTrigger = (temperature > TEMP_THRESHOLD);
  bool humTrigger = (humidity > HUM_THRESHOLD);
  bool newFan = gasAlarm || tempTrigger || humTrigger;

  String reason = "OFF";
  if (gasAlarm && tempTrigger) reason = "GAS+TEMP";
  else if (gasAlarm)           reason = "GAS";
  else if (tempTrigger)        reason = "TEMP";
  else if (humTrigger)         reason = "HUM";

  if (newFan != fanState || reason != fanReason) {
    fanState = newFan;
    fanReason = reason;
    setRelay(RELAY_FAN, fanState);
    Serial.printf(">>> FAN %s reason=%s\n", fanState ? "ON" : "OFF", fanReason.c_str());
  }
}

// ================================================================
//  Firebase upload (TDS included, derived from NPK)
// ================================================================
void uploadToFirebase() {
  if (!Firebase.ready()) return;
  FirebaseJson sensors;
  sensors.set("temperature", temperature);
  sensors.set("humidity", humidity);
  sensors.set("gas_value", gasValue);
  sensors.set("gas_status", gasStatus);
  sensors.set("soil1_raw", soil1Raw);
  sensors.set("soil2_raw", soil2Raw);
  sensors.set("soil1_percent", soil1Pct);
  sensors.set("soil2_percent", soil2Pct);
  sensors.set("soil1_status", soil1Status);
  sensors.set("soil2_status", soil2Status);
  sensors.set("tds_ppm", tdsPPM);
  sensors.set("tds_source", "NPK");
  sensors.set("N", nValue);
  sensors.set("P", pValue);
  sensors.set("K", kValue);
  Firebase.RTDB.setJSON(&fbdo, "/smart_agri_container/sensors", &sensors);

  FirebaseJson act;
  act.set("pump", pumpState ? 1 : 0);
  act.set("fan", fanState ? 1 : 0);
  act.set("fan_reason", fanReason);
  act.set("led1", led1State ? 1 : 0);
  act.set("led2", led2State ? 1 : 0);
  Firebase.RTDB.setJSON(&fbdo, "/smart_agri_container/actuators", &act);

  Firebase.RTDB.setString(&fbdo, "/smart_agri_container/device/status", "online");
}

// ================================================================
//  20x4 LCD — 2-PAGE DISPLAY, TDS FROM NPK SHOWN
//  Page 1: Temp + Hum, Soil1, Soil2, TDS(from NPK)
//  Page 2: NPK, Gas, Pump+Fan, LED1+LED2
// ================================================================
void updateLCD() {
  if (millis() - lastLcdPage < LCD_PAGE_INTERVAL) return;
  lastLcdPage = millis();
  lcdPage = (lcdPage + 1) % 2;

  char line[21];

  if (lcdPage == 0) {
    // ---------- PAGE 1 ----------
    snprintf(line, sizeof(line), "T:%s C  H:%s %%",
             fmtTemp(temperature).c_str(),
             fmtHum(humidity).c_str());
    lcdLine(0, line);

    snprintf(line, sizeof(line), "Soil1: %s", soil1Status.c_str());
    lcdLine(1, line);

    snprintf(line, sizeof(line), "Soil2: %s", soil2Status.c_str());
    lcdLine(2, line);

    // Row 3: TDS derived from NPK
    if (nValue < 0 || pValue < 0 || kValue < 0) {
      snprintf(line, sizeof(line), "TDS : --- ppm");
    } else {
      snprintf(line, sizeof(line), "TDS : %d ppm", (int)tdsPPM);
    }
    lcdLine(3, line);

  } else {
    // ---------- PAGE 2 ----------
    char nBuf[6], pBuf[6], kBuf[6];
    if (nValue >= 0) snprintf(nBuf, sizeof(nBuf), "%d", nValue); else snprintf(nBuf, sizeof(nBuf), "ERR");
    if (pValue >= 0) snprintf(pBuf, sizeof(pBuf), "%d", pValue); else snprintf(pBuf, sizeof(pBuf), "ERR");
    if (kValue >= 0) snprintf(kBuf, sizeof(kBuf), "%d", kValue); else snprintf(kBuf, sizeof(kBuf), "ERR");
    snprintf(line, sizeof(line), "N:%s P:%s K:%s", nBuf, pBuf, kBuf);
    lcdLine(0, line);

    const char *gShort = (gasStatus == "GAS DETECTED") ? "GAS!" : "SAFE";
    snprintf(line, sizeof(line), "Gas:%d %s", gasValue, gShort);
    lcdLine(1, line);

    snprintf(line, sizeof(line), "Pump:%s Fan:%s",
             pumpState ? "ON " : "OFF",
             fanState  ? "ON " : "OFF");
    lcdLine(2, line);

    snprintf(line, sizeof(line), "L1:%s L2:%s",
             led1State ? "ON " : "OFF",
             led2State ? "ON " : "OFF");
    lcdLine(3, line);
  }
}

// ================================================================
//  Serial status
// ================================================================
void printStatus() {
  Serial.println("=================================================");
  Serial.printf(" TIME %lu s  WiFi:%s  FB:%s\n",
                millis() / 1000,
                WiFi.status() == WL_CONNECTED ? "OK" : "DOWN",
                Firebase.ready() ? "OK" : "NO");
  Serial.printf(" DHT11 : Temp=%.1f C  Hum=%.0f %%\n", temperature, humidity);
  Serial.printf(" GAS   : raw=%4d [%s]\n", gasValue, gasStatus.c_str());
  Serial.printf(" SOIL1 : raw=%4d %3d%% [%s]\n", soil1Raw, soil1Pct, soil1Status.c_str());
  Serial.printf(" SOIL2 : raw=%4d %3d%% [%s]\n", soil2Raw, soil2Pct, soil2Status.c_str());
  Serial.printf(" NPK   : N=%d P=%d K=%d\n", nValue, pValue, kValue);
  Serial.printf(" TDS   : %.0f ppm  (from NPK)\n", tdsPPM);
  Serial.printf(" PUMP  : %s  FAN : %s (%s)\n",
                pumpState ? "ON " : "OFF",
                fanState ? "ON " : "OFF", fanReason.c_str());
  Serial.printf(" LED1  : %s  LED2 : %s\n",
                led1State ? "ON" : "OFF", led2State ? "ON" : "OFF");
  Serial.println("=================================================\n");
}

// ================================================================
//  SETUP
// ================================================================
void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\n=== ESP32 Smart Garden + DHT11 + NPK + TDS(from NPK) + LCD ===");

  digitalWrite(RELAY_PUMP, RELAY_OFF);
  digitalWrite(RELAY_FAN,  RELAY_OFF);
  digitalWrite(RELAY_LED1, RELAY_OFF);
  digitalWrite(RELAY_LED2, RELAY_OFF);
  pinMode(RELAY_PUMP, OUTPUT);
  pinMode(RELAY_LED1, OUTPUT);
  pinMode(RELAY_LED2, OUTPUT);
  pinMode(RELAY_FAN,  OUTPUT);

#if SOIL_IS_DIGITAL
  pinMode(SOIL_PIN_1, INPUT);
  pinMode(SOIL_PIN_2, INPUT);
#else
  analogReadResolution(10);
  analogSetPinAttenuation(MQ2_PIN, ADC_11db);
#endif

  dht.begin();

  Wire.begin(LCD_SDA, LCD_SCL);
  lcd.init();
  lcd.backlight();
  lcdLine(0, "Smart Garden v4.0");
  lcdLine(1, "Initializing...");
  delay(1000);
  lcd.clear();

  rs485.begin(SENSOR_BAUD, SERIAL_8N1, RS485_RX, RS485_TX);
  pinMode(RS485_DE, OUTPUT);
  digitalWrite(RS485_DE, LOW);

  connectWiFi();
  connectFirebase();

  Serial.println("=== SYSTEM READY ===\n");
}

// ================================================================
//  LOOP
// ================================================================
void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
    connectFirebase();
  }
  if (!Firebase.ready()) Firebase.begin(&config, &auth);

  unsigned long now = millis();

  if (now - lastDhtRead >= DHT_READ_INTERVAL) {
    lastDhtRead = now;
    float t, h;
    if (readDHT11Safe(t, h)) {
      temperature = t;
      humidity    = h;
    } else {
      Serial.println("!! DHT11 read failed");
    }
  }

  if (now - lastNpkRead >= NPK_READ_INTERVAL) {
    lastNpkRead = now;
    readNPK();
  }

  if (now - lastSensorRead >= READ_INTERVAL) {
    lastSensorRead = now;
    readSensors();
    updatePump();
    updateFan();
  }

  if (now - lastStatusPrint >= STATUS_INTERVAL) {
    lastStatusPrint = now;
    printStatus();
  }

  if (now - lastUpload >= UPLOAD_INTERVAL) {
    lastUpload = now;
    uploadToFirebase();
  }

  updateLCD();
  delay(20);
  yield();
}