// Debounced buttons and joystick.
#pragma once
#include <Arduino.h>

struct InputState {
  uint8_t buttons;  // bit n = button n+1 pressed
  bool up, down, left, right;
  bool operator!=(const InputState &o) const {
    return buttons != o.buttons || up != o.up || down != o.down || left != o.left || right != o.right;
  }
};

void inputsBegin();
InputState inputsRead();
