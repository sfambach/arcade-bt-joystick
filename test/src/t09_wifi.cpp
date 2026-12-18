// Step 9: Wi-Fi scan as antenna check. Run once with the PCB antenna and once with the
// external antenna (move the 0-ohm bridge on the module). Compare the RSSI of your own
// network: higher (less negative) is better; -50 dBm is very good, below -80 dBm is weak.
#include <Arduino.h>
#include <WiFi.h>
#include "config.h"

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n== t09_wifi ==");
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
}

void loop() {
  int n = WiFi.scanNetworks();
  Serial.printf("%d networks\n", n);
  for (int i = 0; i < n; i++) Serial.printf("  %4d dBm  ch %2d  %s\n", WiFi.RSSI(i), WiFi.channel(i), WiFi.SSID(i).c_str());
  WiFi.scanDelete();
  delay(5000);
}
