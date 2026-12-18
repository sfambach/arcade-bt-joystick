// Step 1: does the module start? Prints chip, flash and PSRAM over the native USB port.
// Expect: "ESP32-S3", flash 8 MB, PSRAM 2 MB, a counter every second.
#include <Arduino.h>
#include "config.h"

void setup() {
  Serial.begin(115200);
  delay(1500);  // give the PC time to open the USB serial port
  Serial.println("\n== t01_esp ==");
  Serial.printf("Chip: %s rev %d, %d cores, %lu MHz\n", ESP.getChipModel(), ESP.getChipRevision(), ESP.getChipCores(),
                (unsigned long)ESP.getCpuFreqMHz());
  Serial.printf("Flash: %lu MB\n", (unsigned long)(ESP.getFlashChipSize() / (1024 * 1024)));
  Serial.printf("PSRAM: %lu KB (%s)\n", (unsigned long)(ESP.getPsramSize() / 1024), psramFound() ? "ok" : "MISSING");
  Serial.printf("MAC: %012llX\n", ESP.getEfuseMac());
}

void loop() {
  static uint32_t n = 0;
  Serial.printf("alive %lu\n", (unsigned long)n++);
  delay(1000);
}
