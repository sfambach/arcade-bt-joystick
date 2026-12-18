// Step 3: LED chain. Lights each LED alone (red, green, blue), then all in white at the
// brightness limit, then a rainbow. Type a number + Enter to light only that LED.
// Expect: LEDs 0..LED_COUNT-1 light in chain order J1 -> J6; a dark LED and all after it
// point to a missing jumper or a broken DIN/DOUT link before it.
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "config.h"

static Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);

static void only(int i, uint32_t c) {
  strip.clear();
  if (i >= 0) strip.setPixelColor(i, c);
  strip.show();
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.printf("\n== t03_leds == %d LEDs, brightness %d/255\n", LED_COUNT, LED_BRIGHTNESS);
  strip.begin();
  strip.setBrightness(LED_BRIGHTNESS);
}

void loop() {
  static const uint32_t colours[] = {0xFF0000, 0x00FF00, 0x0000FF};
  static const char *names[] = {"red", "green", "blue"};
  for (int i = 0; i < LED_COUNT; i++) {
    for (int c = 0; c < 3; c++) {
      Serial.printf("LED %2d (button %d) %s\n", i, i / LEDS_PER_BUTTON + 1, names[c]);
      only(i, colours[c]);
      delay(250);
    }
  }
  Serial.println("all white (worst case current)");
  strip.fill(0xFFFFFF);
  strip.show();
  delay(2000);
  Serial.println("rainbow");
  for (int s = 0; s < 512; s++) {
    for (int i = 0; i < LED_COUNT; i++) strip.setPixelColor(i, strip.ColorHSV((i * 65536L / LED_COUNT + s * 256) & 0xFFFF));
    strip.show();
    delay(10);
  }
  if (Serial.available()) {
    int i = Serial.parseInt();
    Serial.printf("LED %d only, white, 5 s\n", i);
    only(i, 0xFFFFFF);
    delay(5000);
  }
}
