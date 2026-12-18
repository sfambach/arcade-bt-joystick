#include "power.h"
#include <Arduino.h>
#include "config.h"

static float volts = 0;
static uint32_t lastPulse = 0, lastMeasure = 0;

void powerBegin() {
  pinMode(PIN_PWR_HOLD, OUTPUT);
  digitalWrite(PIN_PWR_HOLD, LOW);
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_BAT_SENSE, ADC_11db);
  lastPulse = millis();
}

void powerLoop() {
  // A short KEY press keeps the boost on; the pulse is long enough to count and far from a
  // double press, which would switch the IP5306 off.
  if (millis() - lastPulse >= PWR_HOLD_PERIOD_MS) {
    digitalWrite(PIN_PWR_HOLD, HIGH);
    delay(PWR_HOLD_PULSE_MS);
    digitalWrite(PIN_PWR_HOLD, LOW);
    lastPulse = millis();
  }
  if (volts == 0 || millis() - lastMeasure >= 2000) {
    lastMeasure = millis();
    uint32_t mv = 0;
    for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(PIN_BAT_SENSE);
    float v = mv / 16.0f / 1000.0f * BAT_DIVIDER;
    volts = volts == 0 ? v : volts * 0.8f + v * 0.2f;
  }
}

float batteryVolts() { return volts; }

float batteryPercent() {
  return constrain((volts - BAT_EMPTY_V) / (BAT_FULL_V - BAT_EMPTY_V) * 100.0f, 0.0f, 100.0f);
}
