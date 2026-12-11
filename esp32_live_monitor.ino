#include <WiFi.h>
#include <HTTPClient.h>
#include <math.h>

const char* WIFI_SSID = "Inchara";
const char* WIFI_PASSWORD = "12345678";

// Replace this with your laptop's Wi-Fi IPv4 address from ipconfig.
// Keep the /api/hardware-reading path.
const char* SERVER_URL = "http://10.76.26.38:5000/api/hardware-reading";

const int sensorPin = 34;
const float sensitivity = 0.100;  // ACS712 20A version: 100 mV/A
const float adcReference = 3.3;
const float dividerRatio = 2.0;   // Two equal 10k resistors
float zeroCurrentVoltage = 0.0;

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.print("Wi-Fi connected. ESP32 IP: ");
  Serial.println(WiFi.localIP());
}

float readSensorVoltage() {
  // Average many ADC samples to reduce noise.
  const int samples = 500;
  uint32_t total = 0;

  for (int i = 0; i < samples; i++) {
    total += analogRead(sensorPin);
    delayMicroseconds(500);
  }

  float averageADC = total / (float)samples;
  float voltageAtPin = averageADC * adcReference / 4095.0;
  return voltageAtPin * dividerRatio; // Undo the 10k:10k divider
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(sensorPin, ADC_11db);

  // IMPORTANT: Keep the fan OFF during zero-current calibration.
  delay(1000);
  Serial.println("ACS712 Wi-Fi monitor starting...");
  zeroCurrentVoltage = readSensorVoltage();

  Serial.print("Zero-current sensor voltage: ");
  Serial.print(zeroCurrentVoltage, 3);
  Serial.println(" V");

  connectWiFi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }

  float sensorVoltage = readSensorVoltage();
  float signedCurrent = (sensorVoltage - zeroCurrentVoltage) / sensitivity;
  float currentA = fabs(signedCurrent); // Display current magnitude

  Serial.print("Sensor Voltage: ");
  Serial.print(sensorVoltage, 3);
  Serial.print(" V | Current: ");
  Serial.print(currentA, 3);
  Serial.println(" A");

  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(SERVER_URL);
    http.addHeader("Content-Type", "application/json");

    String payload = "{\"current_a\":";
    payload += String(currentA, 4);
    payload += ",\"sensor_voltage_v\":";
    payload += String(sensorVoltage, 4);
    payload += "}";

    int httpCode = http.POST(payload);

    Serial.print("Flask response code: ");
    Serial.println(httpCode);

    if (httpCode > 0) {
      Serial.println(http.getString());
    } else {
      Serial.print("POST failed: ");
      Serial.println(http.errorToString(httpCode));
    }

    http.end();
  } else {
    Serial.println("Wi-Fi disconnected; reading not sent.");
  }

  delay(1000);
}
