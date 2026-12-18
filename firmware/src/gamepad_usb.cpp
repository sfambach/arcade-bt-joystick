// USB half: HID gamepad, active while a host has mounted the device.
#include "USB.h"
#include "USBHIDGamepad.h"
#include "config.h"
#include "gamepad.h"

static USBHIDGamepad usb;
static volatile bool usbActive = false;

static void onUsbEvent(void *, esp_event_base_t base, int32_t id, void *) {
  if (base != ARDUINO_USB_EVENTS) return;
  if (id == ARDUINO_USB_STARTED_EVENT || id == ARDUINO_USB_RESUME_EVENT) usbActive = true;
  if (id == ARDUINO_USB_STOPPED_EVENT || id == ARDUINO_USB_SUSPEND_EVENT) usbActive = false;
}

void gamepadUsbBegin() {
  USB.onEvent(onUsbEvent);
  USB.productName(DEVICE_NAME);
  USB.manufacturerName(DEVICE_MAKER);
  usb.begin();
  USB.begin();
}

bool gamepadUsbActive() { return usbActive; }

void gamepadUsbSend(uint8_t buttons, uint8_t hat) { usb.send(0, 0, 0, 0, 0, 0, hat, buttons); }
