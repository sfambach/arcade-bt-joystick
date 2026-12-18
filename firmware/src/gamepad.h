// Gamepad reports over USB (when a host has mounted the device) or else Bluetooth LE.
#pragma once
#include "inputs.h"

void gamepadBegin();
void gamepadSend(const InputState &in, bool force);
bool gamepadUsbActive();
bool gamepadBleConnected();

// Transport halves (gamepad_usb.cpp, gamepad_ble.cpp).
void gamepadUsbBegin();
void gamepadUsbSend(uint8_t buttons, uint8_t hat);
void gamepadBleBegin();
void gamepadBleSend(uint8_t buttons, uint8_t hat);
