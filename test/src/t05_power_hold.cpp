// Step 5: IP5306 keep-alive. Run on battery only (USB unplugged) and with little load.
// Mode 1 (default): KEY pulse every PWR_HOLD_PERIOD_MS -> board must stay on for minutes.
// Type "0" + Enter: pulses stop -> the IP5306 should switch off after about 30 s.
// Type "2" + Enter: two pulses 0.5 s apart -> should switch off at once (double press).
// The serial port only works with USB, so watch the LED of button 1 instead: it blinks
// green on every pulse and red when pulses are stopped.
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "config.h"

static Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);
static bool hold = true;

static void pulse() {
  digitalWrite(PIN_PWR_HOLD, HIGH);
  delay(PWR_HOLD_PULSE_MS);
  digitalWrite(PIN_PWR_HOLD, LOW);
}

static void flash(uint32_t c) {
  strip.setPixelColor(0, c);
  strip.show();
  delay(150);
  strip.setPixelColor(0, 0);
  strip.show();
}

void setup() {
  pinMode(PIN_PWR_HOLD, OUTPUT);
  digitalWrite(PIN_PWR_HOLD, LOW);
  Serial.begin(115200);
  strip.begin();
  strip.setBrightness(LED_BRIGHTNESS);
  delay(1500);
  Serial.println("\n== t05_power_hold ==");
}

void loop() {
  static uint32_t last = 0;
  if (Serial.available()) {
    int c = Serial.read();
    if (c == '0') { hold = false; Serial.println("pulses stopped"); }
    if (c == '1') { hold = true; Serial.println("pulses on"); }
    if (c == '2') { Serial.println("double press -> off"); pulse(); delay(500); pulse(); }
  }
  if (millis() - last >= PWR_HOLD_PERIOD_MS) {
    last = millis();
    if (hold) { pulse(); Serial.printf("KEY pulse at %lu s\n", (unsigned long)(millis() / 1000)); flash(0x00FF00); }
    else flash(0xFF0000);
  }
}
