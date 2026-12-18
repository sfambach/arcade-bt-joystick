#include "gamepad.h"

// Hat values: the BLE library and the Arduino USB class number the directions the same way
// (0 = centre, 1 = up, clockwise), so one table serves both.
static uint8_t hatOf(const InputState &in) {
  if (in.up && in.right) return 2;
  if (in.right && in.down) return 4;
  if (in.down && in.left) return 6;
  if (in.left && in.up) return 8;
  if (in.up) return 1;
  if (in.right) return 3;
  if (in.down) return 5;
  if (in.left) return 7;
  return 0;
}

void gamepadBegin() {
  gamepadUsbBegin();
  gamepadBleBegin();
}

void gamepadSend(const InputState &in, bool force) {
  static InputState last = {0xFF, true, true, true, true};
  static uint32_t lastSent = 0;
  // Resend once a second so a host that missed a report catches up.
  if (!force && !(in != last) && millis() - lastSent < 1000) return;
  last = in;
  lastSent = millis();
  if (gamepadUsbActive()) gamepadUsbSend(in.buttons, hatOf(in));
  else if (gamepadBleConnected()) gamepadBleSend(in.buttons, hatOf(in));
}
