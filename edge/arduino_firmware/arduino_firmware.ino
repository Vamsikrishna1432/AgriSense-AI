#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <DHT.h>

// -------------------------------------------------------------
// Pin Definitions
// -------------------------------------------------------------
#define DHTPIN 2
#define DHTTYPE DHT22

#define LDR_PIN A0
#define SOIL_PIN A1

// -------------------------------------------------------------
// Global Objects and Variables
// -------------------------------------------------------------
DHT dht(DHTPIN, DHTTYPE);
LiquidCrystal_I2C lcd(0x27, 16, 2); // Set the LCD address to 0x27 for a 16 chars and 2 line display

// Calibration and Thresholds
const int SOIL_DRY_THRESHOLD = 600; // Adjust based on your sensor
const int LIGHT_DARK_THRESHOLD = 800; // Adjust based on your LDR
const unsigned long UPLOAD_INTERVAL_MS = 5000;

unsigned long lastUploadTime = 0;
bool isPumpOn = false;

// -------------------------------------------------------------
// Setup Function
// -------------------------------------------------------------
void setup() {
  Serial.begin(9600);
  
  // Initialize DHT Sensor
  dht.begin();
  
  // Initialize LCD
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("AgriSense AI");
  lcd.setCursor(0, 1);
  lcd.print("Initializing...");
  
  // Initialize Pins
  pinMode(LDR_PIN, INPUT);
  pinMode(SOIL_PIN, INPUT);
  
  delay(2000);
}

// -------------------------------------------------------------
// Main Loop
// -------------------------------------------------------------
void loop() {
  unsigned long currentMillis = millis();
  
  // Check if it's time to read sensors and upload data
  if (currentMillis - lastUploadTime >= UPLOAD_INTERVAL_MS) {
    lastUploadTime = currentMillis;
    
    // Read Sensors
    float h = dht.readHumidity();
    float t = dht.readTemperature();
    int lightAnalog = analogRead(LDR_PIN);
    int soilAnalog = analogRead(SOIL_PIN);
    
    // Check if DHT read failed
    if (isnan(h) || isnan(t)) {
      h = -1.0;
      t = -1.0;
    }
    
    // ---------------------------------------------------------
    // Fail-Safe Logic (Offline Decision Engine)
    // ---------------------------------------------------------
    // If the soil is dry, virtually turn on the pump
    if (soilAnalog > SOIL_DRY_THRESHOLD) {
      isPumpOn = true;
    } else {
      isPumpOn = false;
    }
    
    // ---------------------------------------------------------
    // Update LCD
    // ---------------------------------------------------------
    lcd.clear();
    
    // Top Row: T:33 H:40 P:OFF  (Max 15 chars)
    lcd.setCursor(0, 0);
    lcd.print("T:"); lcd.print((int)t); lcd.print(" H:"); lcd.print((int)h);
    if (isPumpOn) {
      lcd.print(" P:ON ");
    } else {
      lcd.print(" P:OFF");
    }
    
    // Bottom Row: S:1023 L:1023 (Max 13 chars)
    lcd.setCursor(0, 1);
    lcd.print("S:"); lcd.print(soilAnalog); lcd.print(" L:"); lcd.print(lightAnalog);
    
    // ---------------------------------------------------------
    // Send JSON over Serial for Edge Gateway
    // ---------------------------------------------------------
    Serial.print("{\"device_id\":\"farm_001\",");
    Serial.print("\"temperature\":"); Serial.print(t); Serial.print(",");
    Serial.print("\"humidity\":"); Serial.print(h); Serial.print(",");
    Serial.print("\"soil\":"); Serial.print(soilAnalog); Serial.print(",");
    Serial.print("\"light\":"); Serial.print(lightAnalog); Serial.print(",");
    Serial.print("\"pump_status\":\""); Serial.print(isPumpOn ? "ON" : "OFF"); Serial.print("\"}");
    Serial.println();
  }
}
