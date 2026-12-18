// Step 7: Bluetooth gamepad only. Pair "Arcade BT Joystick (test)" with a PC or phone and
// open a gamepad tester (e.g. gamepad-tester.com). Buttons 1..6 and the D-pad must react.
#include <Arduino.h>
#include <BleGamepad.h>
#include "config.h"

static BleGamepad pad(DEVICE_NAME " (test)", DEVICE_MAKER, 100);

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < BUTTON_COUNT; i++) pinMode(BUTTON_PINS[i], INPUT);
  for (int p : {PIN_JOY_UP, PIN_JOY_DOWN, PIN_JOY_LEFT, PIN_JOY_RIGHT}) pinMode(p, INPUT);
  BleGamepadConfiguration cfg;
  cfg.setButtonCount(BUTTON_COUNT);
  cfg.setHatSwitchCount(1);
  cfg.setWhichAxes(false, false, false, false, false, false, false, false);
  pad.begin(&cfg);
  delay(1500);
  Serial.println("\n== t07_ble == waiting for a connection");
}

void loop() {
  static bool was = false;
  bool conn = pad.isConnected();
  if (conn != was) { was = conn; Serial.println(conn ? "connected" : "disconnected"); }
  if (!conn) { delay(50); return; }
  for (int i = 0; i < BUTTON_COUNT; i++) {
    if (digitalRead(BUTTON_PINS[i]) == LOW) pad.press(i + 1); else pad.release(i + 1);
  }
  bool u = !digitalRead(PIN_JOY_UP), d = !digitalRead(PIN_JOY_DOWN);
  bool l = !digitalRead(PIN_JOY_LEFT), r = !digitalRead(PIN_JOY_RIGHT);
  uint8_t hat = HAT_CENTERED;
  if (u && r) hat = HAT_UP_RIGHT; else if (u && l) hat = HAT_UP_LEFT; else if (d && r) hat = HAT_DOWN_RIGHT;
  else if (d && l) hat = HAT_DOWN_LEFT; else if (u) hat = HAT_UP; else if (d) hat = HAT_DOWN;
  else if (l) hat = HAT_LEFT; else if (r) hat = HAT_RIGHT;
  pad.setHat1(hat);
  pad.sendReport();
  delay(10);
}
