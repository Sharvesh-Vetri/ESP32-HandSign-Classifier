#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 mpu;

// FLEX SENSOR SETTINGS
const int flexPin = 34;                // ESP32 ADC pin
const float R_fixed = 100000.0;        // 100kΩ fixed resistor (you have this)

// ---- Calibration values (update after re-measuring if needed) ----
float R0  = 51780.0;    // measured resistance when flat (open)
float R90 = 134000.0;   // representative resistance when closed (approx)
// ------------------------------------------------------------------

// Angle thresholds for classification (tune later if needed)
float OPEN_THRESH   = 25.0;  // <= this => OPEN
float CLOSED_THRESH = 60.0;  // >= this => CLOSED

// Simple exponential filter for resistance to stabilize reading
const float alpha = 0.18;   // 0..1 (lower = smoother)
float R_filt = R0;

// Gesture state
enum GestureState {OPEN, CLOSED, UNKNOWN};
GestureState currentState = UNKNOWN;

void setup() {
  Serial.begin(115200);
  while (!Serial) { delay(1); }

  // Init MPU6050
  if (!mpu.begin()) {
    Serial.println("MPU6050 NOT FOUND! Check wiring.");
    while (1) { delay(10); }
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  mpu.setGyroRange(MPU6050_RANGE_250_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  delay(100);
  Serial.println("Starting gesture monitor. Calibrate if readings look off.");
}

void loop() {
  // read raw
  int adc = analogRead(flexPin);
  float voltage = adc * (3.3 / 4095.0);
  // protect against /0 if voltage is near zero
  if (voltage < 0.001) voltage = 0.001;

  // compute raw sensor resistance from voltage divider: Rflex = R_fixed * ((Vcc / V) - 1)
  float R_raw = R_fixed * ((3.3 / voltage) - 1.0);

  // exponential smoothing on resistance
  R_filt = R_filt + alpha * (R_raw - R_filt);

  // map filtered resistance to angle (linear interpolation)
  float angle = mapFloat(R_filt, R0, R90, 0.0, 90.0);
  if (angle < 0.0) angle = 0.0;
  if (angle > 90.0) angle = 90.0;

  // orientation from MPU (basic up/down by accel z)
  String orientation = getOrientation();

  // classify gesture
  GestureState newState = classifyGesture(angle, orientation);

  // print all values every loop for debugging (you can reduce frequency later)
  printDebug(adc, voltage, R_raw, R_filt, angle, orientation, newState);

  // only print 'gesture change' summary if state changes (already printed above each loop)
  currentState = newState;

  delay(150); // 150 ms loop is polite and reduces serial spam
}

// ---------------- Helper functions ----------------

float mapFloat(float x, float in_min, float in_max, float out_min, float out_max) {
  // avoid divide by zero
  if (fabs(in_max - in_min) < 1e-6) return out_min;
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
}

String getOrientation() {
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  // a.acceleration.z is positive when sensor 'sees' gravity along positive z.
  // You may want to inspect actual values; for now we return simple up/down.
  if (a.acceleration.z > 0.0) return "FACING UP";
  else return "FACING DOWN";
}

GestureState classifyGesture(float angle, String orientation) {
  // require facing up to decide; if facing down we ignore
  if (orientation == "FACING_DOWN") return UNKNOWN;

  if (angle >= CLOSED_THRESH) return CLOSED;
  if (angle <= OPEN_THRESH)   return OPEN;
  return UNKNOWN;
}

void printDebug(int adc, float voltage, float R_raw, float R_filt_local, float angle, String orientation, GestureState state) {
  Serial.println(F("-------------------------------------------------"));
  Serial.print(F("ADC: ")); Serial.print(adc);
  Serial.print(F("  Voltage: ")); Serial.print(voltage, 3); Serial.println(F(" V"));

  Serial.print(F("Raw R: ")); Serial.print(R_raw, 1); Serial.println(F(" ohms"));
  Serial.print(F("Filt R: ")); Serial.print(R_filt_local, 1); Serial.println(F(" ohms"));

  Serial.print(F("Angle (est): ")); Serial.print(angle, 1); Serial.println(F(" deg"));

  Serial.print(F("Orientation: ")); Serial.println(orientation);

  Serial.print(F("Gesture: "));
  if (state == OPEN) Serial.println(F("OPEN PALM"));
  else if (state == CLOSED) Serial.println(F("CLOSED FIST"));
  else Serial.println(F("UNKNOWN / TRANSITION"));

  Serial.println(F("-------------------------------------------------\n"));
}


