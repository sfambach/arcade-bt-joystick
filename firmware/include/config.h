// All settings of the arcade joystick firmware and the bring-up tests live here.
#pragma once

// ---- Board: define exactly one ----------------------------------------------------------
#define BOARD_JOYSTICK_MAIN_V02

#if defined(BOARD_JOYSTICK_MAIN_V02)
// Main board 0.2 (hardware/hauptplatine), ESP32-S3-N8R2 in WROOM-1 size
#define PIN_LED_DATA      4      // SK6812 chain via 74AHCT1G125 + 330R
#define PIN_BAT_SENSE     1      // battery via 100k/100k divider (ADC1)
#define PIN_PWR_HOLD      2      // Q1 pulls IP5306 KEY low while HIGH
#define PIN_RETRO_DS      12     // 74HC595 serial data
#define PIN_RETRO_SH      13     // 74HC595 shift clock
#define PIN_RETRO_ST      14     // 74HC595 storage (latch) clock
#define PIN_RETRO_OE      41     // 74HC595 output enable, active LOW (10k pull-up keeps it off)
#define PIN_RETRO_RX1     18     // return channel 1 from the host (10k/20k divider)
#define PIN_RETRO_RX2     21     // return channel 2 from the host
#define PIN_I2C_SDA       47     // ADS1115 module U11, also on J8 pin 18
#define PIN_I2C_SCL       48     // also on J8 pin 19
// Spare pins on J8 (2x10, pins 11-17) for later add-ons: IO35 IO36 IO37 IO38 IO40 IO42 (pin 15 free)
#define BAT_DIVIDER       2.0f   // R6/R7 = 100k/100k
#else
#error "Define exactly one BOARD_... in config.h"
#endif

#if defined(BOARD_JOYSTICK_MAIN_V02) + 0 != 1
#error "Define exactly one BOARD_... in config.h"
#endif

// ---- Inputs (active LOW, external 4k7 pull-up + 100 nF) ---------------------------------
// Order = gamepad button number 1..6, sockets J1..J6
static const uint8_t BUTTON_PINS[] = {5, 6, 7, 15, 16, 17};
#define BUTTON_COUNT      6
#define PIN_JOY_UP        8      // socket J7
#define PIN_JOY_DOWN      9
#define PIN_JOY_LEFT      10
#define PIN_JOY_RIGHT     11
#define PIN_JOY_FIRE      39     // socket J7 pin 6, R9 4k7 + C30
#define PIN_ANA_BUTTON    3      // socket J11 pin 5 (analog stick button), R10 4k7 + C31
#define DEBOUNCE_MS       5      // on top of the RC filter

// ---- Analog inputs (optional ADS1115 module U11, Stefan 22.12.) ----------------------------
// Without the module the firmware finds no device at the address and runs digital only.
#define ADS_I2C_ADDR      0x48   // ADDR pin to GND
#define ANALOG_CHANNELS   4      // A0 = J11 X, A1 = J11 Y, A2 = J12, A3 = J13

// ---- LED chain ----------------------------------------------------------------------------
#define LEDS_PER_BUTTON   2      // RGB button board 0.3: 2x SK6812MINI
#define LED_COUNT         (BUTTON_COUNT * LEDS_PER_BUTTON)
#define LED_BRIGHTNESS    60     // 0..255, global limit
#define LED_MAX_MA        300    // current budget for the whole chain
#define LED_MA_PER_CHANNEL 12    // SK6812MINI at full drive, per colour channel

// ---- Power --------------------------------------------------------------------------------
#define PWR_HOLD_PERIOD_MS 20000 // IP5306 switches its boost off after ~32 s below ~50 mA
#define PWR_HOLD_PULSE_MS  100   // short KEY press (> 50 ms, < 2 s, never two within 1 s)
#define BAT_EMPTY_V        3.30f
#define BAT_FULL_V         4.15f

// ---- Retro port ---------------------------------------------------------------------------
#define RETRO_ENABLED     1      // 0 when no add-on board is fitted
// Bit (0..15) on the 2x 74HC595 = line RP1..RP16 on J2 of the add-on board.
// A line is pulled LOW while its input is pressed (74LVC07A open drain).
#define RETRO_BIT_UP      0
#define RETRO_BIT_DOWN    1
#define RETRO_BIT_LEFT    2
#define RETRO_BIT_RIGHT   3
#define RETRO_BIT_BUTTON1 4      // buttons 1..6 -> bits 4..9

// ---- Gamepad ------------------------------------------------------------------------------
#define DEVICE_NAME       "Arcade BT Joystick"
#define DEVICE_MAKER      "fambach.net"

// ---- Wi-Fi / OTA (credentials only in secrets.h, which is not in the repository) ----------
#if __has_include("secrets.h")
#include "secrets.h"         // #define WIFI_SSID "..." / WIFI_PASSWORD "..." / OTA_PASSWORD "..."
#endif
#define OTA_HOSTNAME      "arcade-joystick"
