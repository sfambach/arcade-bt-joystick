#include "leds.h"
#include <Adafruit_NeoPixel.h>
#include "config.h"

static Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);
// Idle colour per button (1..6); pressed buttons light white.
static const uint32_t IDLE[BUTTON_COUNT] = {0xFF0000, 0x00FF00, 0x0000FF, 0xFFFF00, 0xFF00FF, 0x00FFFF};
static uint32_t frame[LED_COUNT];

static uint8_t limitedBrightness() {
  // Estimate the chain current at full brightness and scale down to the budget.
  uint32_t sum = 0;  // sum of channel values 0..255
  for (uint32_t c : frame) sum += ((c >> 16) & 0xFF) + ((c >> 8) & 0xFF) + (c & 0xFF);
  float ma = sum / 255.0f * LED_MA_PER_CHANNEL * LED_BRIGHTNESS / 255.0f;
  if (ma <= LED_MAX_MA) return LED_BRIGHTNESS;
  return (uint8_t)(LED_BRIGHTNESS * LED_MAX_MA / ma);
}

void ledsBegin() {
  strip.begin();
  strip.clear();
  strip.show();
}

void ledsUpdate(const InputState &in, bool linked, float batteryPercent) {
  static uint32_t lastShow = 0;
  if (millis() - lastShow < 20) return;  // 50 Hz is plenty
  lastShow = millis();
  bool blinkOn = (millis() / 500) & 1;
  for (int b = 0; b < BUTTON_COUNT; b++) {
    uint32_t c = (in.buttons & (1u << b)) ? 0xFFFFFF : IDLE[b];
    if (!linked) c = blinkOn ? IDLE[b] : 0;                 // waiting for USB or Bluetooth
    if (batteryPercent < 5.0f) c = blinkOn ? 0xFF0000 : 0;  // battery almost empty
    for (int k = 0; k < LEDS_PER_BUTTON; k++) frame[b * LEDS_PER_BUTTON + k] = c;
  }
  strip.setBrightness(limitedBrightness());
  for (int i = 0; i < LED_COUNT; i++) strip.setPixelColor(i, frame[i]);
  strip.show();
}
