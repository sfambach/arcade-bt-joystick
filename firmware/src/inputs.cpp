#include "inputs.h"
#include "config.h"

static const uint8_t JOY_PINS[4] = {PIN_JOY_UP, PIN_JOY_DOWN, PIN_JOY_LEFT, PIN_JOY_RIGHT};
static uint16_t stable = 0, candidate = 0;
static uint32_t changedAt = 0;

void inputsBegin() {
  for (int i = 0; i < BUTTON_COUNT; i++) pinMode(BUTTON_PINS[i], INPUT);  // external pull-ups
  for (uint8_t p : JOY_PINS) pinMode(p, INPUT);
}

InputState inputsRead() {
  uint16_t raw = 0;
  for (int i = 0; i < BUTTON_COUNT; i++) if (digitalRead(BUTTON_PINS[i]) == LOW) raw |= 1u << i;
  for (int i = 0; i < 4; i++) if (digitalRead(JOY_PINS[i]) == LOW) raw |= 1u << (8 + i);
  // The RC filter does most of the work; this only rejects what is left of the bounce.
  if (raw != candidate) { candidate = raw; changedAt = millis(); }
  else if (millis() - changedAt >= DEBOUNCE_MS) stable = candidate;
  InputState s;
  s.buttons = stable & 0xFF;
  s.up = stable & (1u << 8);
  s.down = stable & (1u << 9);
  s.left = stable & (1u << 10);
  s.right = stable & (1u << 11);
  // A stick cannot point both ways at once; treat a short as centre instead of a diagonal.
  if (s.up && s.down) s.up = s.down = false;
  if (s.left && s.right) s.left = s.right = false;
  return s;
}
