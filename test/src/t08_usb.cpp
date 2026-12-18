// Step 8: USB gamepad only. Plug into a PC; it must show up as a game controller
// (Windows: joy.cpl, Linux: jstest-gtk). Buttons 1..6 and the D-pad must react.
// Serial output stays available on the same USB port.
#include <Arduino.h>
#include "USB.h"
#include "USBHIDGamepad.h"
#include "config.h"

static USBHIDGamepad pad;

void setup() {
  for (int i = 0; i < BUTTON_COUNT; i++) pinMode(BUTTON_PINS[i], INPUT);
  for (int p : {PIN_JOY_UP, PIN_JOY_DOWN, PIN_JOY_LEFT, PIN_JOY_RIGHT}) pinMode(p, INPUT);
  USB.productName(DEVICE_NAME " (test)");
  USB.manufacturerName(DEVICE_MAKER);
  pad.begin();
  USB.begin();
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n== t08_usb ==");
}

void loop() {
  static uint32_t lastButtons = 0xFFFFFFFF;
  uint32_t buttons = 0;
  for (int i = 0; i < BUTTON_COUNT; i++) if (digitalRead(BUTTON_PINS[i]) == LOW) buttons |= 1u << i;
  bool u = !digitalRead(PIN_JOY_UP), d = !digitalRead(PIN_JOY_DOWN);
  bool l = !digitalRead(PIN_JOY_LEFT), r = !digitalRead(PIN_JOY_RIGHT);
  uint8_t hat = HAT_CENTER;
  if (u && r) hat = HAT_UP_RIGHT; else if (u && l) hat = HAT_UP_LEFT; else if (d && r) hat = HAT_DOWN_RIGHT;
  else if (d && l) hat = HAT_DOWN_LEFT; else if (u) hat = HAT_UP; else if (d) hat = HAT_DOWN;
  else if (l) hat = HAT_LEFT; else if (r) hat = HAT_RIGHT;
  pad.send(0, 0, 0, 0, 0, 0, hat, buttons);
  if (buttons != lastButtons) { lastButtons = buttons; Serial.printf("buttons %02lX hat %d\n", (unsigned long)buttons, hat); }
  delay(10);
}
