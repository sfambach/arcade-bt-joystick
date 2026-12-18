// Step 4: battery voltage on IO1 (100k/100k divider). Compare with a multimeter at the
// battery pads; the difference should stay below about 0.05 V.
#include <Arduino.h>
#include "config.h"

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n== t04_battery ==");
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_BAT_SENSE, ADC_11db);
}

void loop() {
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(PIN_BAT_SENSE);
  float v = mv / 16.0f / 1000.0f * BAT_DIVIDER;
  float pct = constrain((v - BAT_EMPTY_V) / (BAT_FULL_V - BAT_EMPTY_V) * 100.0f, 0.0f, 100.0f);
  Serial.printf("pin %.3f V  battery %.2f V  ~%.0f %%\n", v / BAT_DIVIDER, v, pct);
  delay(1000);
}
