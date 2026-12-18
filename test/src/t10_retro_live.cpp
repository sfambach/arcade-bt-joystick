// Step 10: retro add-on board with the real inputs. Joystick and buttons drive the J2 lines
// as set in config.h (RETRO_BIT_...). Use it to check an adapter cable: with the adapter
// on a computer (e.g. a C64 joystick test program) every direction and button must react.
#include <Arduino.h>
#include "config.h"

static void retroWrite(uint16_t lowMask) {
  uint16_t data = ~lowMask;
  digitalWrite(PIN_RETRO_ST, LOW);
  for (int i = 15; i >= 0; i--) {
    digitalWrite(PIN_RETRO_DS, (data >> i) & 1);
    digitalWrite(PIN_RETRO_SH, HIGH);
    digitalWrite(PIN_RETRO_SH, LOW);
  }
  digitalWrite(PIN_RETRO_ST, HIGH);
}

void setup() {
  Serial.begin(115200);
  for (int p : {PIN_RETRO_DS, PIN_RETRO_SH, PIN_RETRO_ST}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pinMode(PIN_RETRO_OE, OUTPUT);
  for (int i = 0; i < BUTTON_COUNT; i++) pinMode(BUTTON_PINS[i], INPUT);
  for (int p : {PIN_JOY_UP, PIN_JOY_DOWN, PIN_JOY_LEFT, PIN_JOY_RIGHT}) pinMode(p, INPUT);
  retroWrite(0);
  digitalWrite(PIN_RETRO_OE, LOW);
  delay(1500);
  Serial.println("\n== t10_retro_live ==");
}

void loop() {
  static uint16_t last = 0xFFFF;
  uint16_t m = 0;
  if (!digitalRead(PIN_JOY_UP)) m |= 1u << RETRO_BIT_UP;
  if (!digitalRead(PIN_JOY_DOWN)) m |= 1u << RETRO_BIT_DOWN;
  if (!digitalRead(PIN_JOY_LEFT)) m |= 1u << RETRO_BIT_LEFT;
  if (!digitalRead(PIN_JOY_RIGHT)) m |= 1u << RETRO_BIT_RIGHT;
  for (int i = 0; i < BUTTON_COUNT; i++) if (!digitalRead(BUTTON_PINS[i])) m |= 1u << (RETRO_BIT_BUTTON1 + i);
  retroWrite(m);
  if (m != last) {
    last = m;
    Serial.print("LOW lines:");
    for (int b = 0; b < 16; b++) if (m & (1u << b)) Serial.printf(" RP%d", b + 1);
    Serial.println();
  }
  delay(2);
}
