// Step 2: buttons and joystick. Prints every change; press each input once.
// Expect: each input shows "pressed" and "released" exactly once per press (no bouncing).
#include <Arduino.h>
#include "config.h"

struct Input { const char *name; uint8_t pin; bool last; uint32_t changes; };
static Input inputs[] = {
  {"Button 1 (J1)", BUTTON_PINS[0]}, {"Button 2 (J2)", BUTTON_PINS[1]}, {"Button 3 (J3)", BUTTON_PINS[2]},
  {"Button 4 (J4)", BUTTON_PINS[3]}, {"Button 5 (J5)", BUTTON_PINS[4]}, {"Button 6 (J6)", BUTTON_PINS[5]},
  {"Joystick up", PIN_JOY_UP}, {"Joystick down", PIN_JOY_DOWN},
  {"Joystick left", PIN_JOY_LEFT}, {"Joystick right", PIN_JOY_RIGHT},
};

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n== t02_inputs ==");
  for (auto &in : inputs) {
    pinMode(in.pin, INPUT);  // external 4k7 pull-up
    in.last = digitalRead(in.pin);
    Serial.printf("%-16s IO%-2d idle %s\n", in.name, in.pin, in.last ? "HIGH (ok)" : "LOW (stuck or pressed?)");
  }
}

void loop() {
  for (auto &in : inputs) {
    bool now = digitalRead(in.pin);
    if (now != in.last) {
      in.last = now;
      in.changes++;
      Serial.printf("%-16s %s (change %lu)\n", in.name, now ? "released" : "pressed", (unsigned long)in.changes);
    }
  }
  delay(1);
}
