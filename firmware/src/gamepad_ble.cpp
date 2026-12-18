// Bluetooth LE half. NimBLE and TinyUSB both define HID types, so they live in separate files.
#include <BleGamepad.h>
#include "config.h"
#include "gamepad.h"

static BleGamepad ble(DEVICE_NAME, DEVICE_MAKER, 100);

void gamepadBleBegin() {
  BleGamepadConfiguration cfg;
  cfg.setButtonCount(BUTTON_COUNT);
  cfg.setHatSwitchCount(1);
  cfg.setWhichAxes(false, false, false, false, false, false, false, false);
  cfg.setAutoReport(false);
  ble.begin(&cfg);
}

bool gamepadBleConnected() { return ble.isConnected(); }

void gamepadBleSend(uint8_t buttons, uint8_t hat) {
  for (int i = 0; i < BUTTON_COUNT; i++) {
    if (buttons & (1u << i)) ble.press(i + 1); else ble.release(i + 1);
  }
  ble.setHat1(hat);
  ble.sendReport();
}
