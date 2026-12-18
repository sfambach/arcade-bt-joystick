# Firmware

ESP32-S3 (N8R2, 8 MB flash) firmware for the main board 0.2. Build with PlatformIO:

```
cd firmware
pio run -t upload        # first upload over USB-C; hold BOOT while plugging in if the port does not show up
pio device monitor       # status line every 5 s: usb / ble / battery
```

## What it does

| Part | Behaviour |
|---|---|
| Gamepad | USB HID while a host has mounted the device, otherwise Bluetooth LE ("Arcade BT Joystick"). 6 buttons + hat switch (joystick). |
| Button lights | SK6812 chain, 2 LEDs per button. Idle colour per button, white while pressed, blinking until USB or BLE is connected, red blinking below 5 % battery. Brightness is scaled down so the chain stays under `LED_MAX_MA`. |
| Power | Short pulse on the IP5306 KEY every 20 s so the boost converter does not switch off at low load. Battery voltage on IO1. |
| Retro port | With the add-on board (`RETRO_ENABLED`), every input is mirrored to J2 as an open-drain line (pulled LOW = pressed). |
| Wi-Fi OTA | Only if `include/secrets.h` exists (copy `secrets.h.example`). Hostname `OTA_HOSTNAME`. |

All settings and pins are in `include/config.h`, which must define exactly one `BOARD_…`.

## Bring-up

Run the step-by-step tests in [`../test`](../test) before flashing this firmware on a new board.
