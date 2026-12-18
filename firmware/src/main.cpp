// Arcade BT Joystick: USB and Bluetooth LE gamepad, RGB buttons, retro port, Wi-Fi OTA.
// Hardware and pins: include/config.h, hardware/ in this repository.
#include <Arduino.h>
#include "config.h"
#include "gamepad.h"
#include "inputs.h"
#include "leds.h"
#include "power.h"
#include "retro.h"
#if defined(WIFI_SSID)
#include <ArduinoOTA.h>
#include <WiFi.h>
#endif

void setup() {
  powerBegin();
  inputsBegin();
  retroBegin();
  ledsBegin();
  gamepadBegin();
  Serial.begin(115200);
#if defined(WIFI_SSID)
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  ArduinoOTA.setHostname(OTA_HOSTNAME);
#if defined(OTA_PASSWORD)
  ArduinoOTA.setPassword(OTA_PASSWORD);
#endif
  ArduinoOTA.begin();
#endif
}

void loop() {
  powerLoop();
  InputState in = inputsRead();
  retroUpdate(in);
  gamepadSend(in, false);
  ledsUpdate(in, gamepadUsbActive() || gamepadBleConnected(), batteryPercent());
#if defined(WIFI_SSID)
  ArduinoOTA.handle();
#endif
  static uint32_t lastLog = 0;
  if (millis() - lastLog >= 5000) {
    lastLog = millis();
    Serial.printf("usb=%d ble=%d battery=%.2f V (%.0f %%)\n", gamepadUsbActive(), gamepadBleConnected(), batteryVolts(),
                  batteryPercent());
  }
  delay(1);
}
