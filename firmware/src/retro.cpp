#include "retro.h"
#include "config.h"

static uint16_t current = 0xFFFF;

static void shiftOut16(uint16_t lowMask) {
  uint16_t data = ~lowMask;  // 595 output LOW -> 74LVC07A pulls the line LOW
  digitalWrite(PIN_RETRO_ST, LOW);
  for (int i = 15; i >= 0; i--) {
    digitalWrite(PIN_RETRO_DS, (data >> i) & 1);
    digitalWrite(PIN_RETRO_SH, HIGH);
    digitalWrite(PIN_RETRO_SH, LOW);
  }
  digitalWrite(PIN_RETRO_ST, HIGH);
}

void retroBegin() {
#if RETRO_ENABLED
  for (int p : {PIN_RETRO_DS, PIN_RETRO_SH, PIN_RETRO_ST}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pinMode(PIN_RETRO_RX1, INPUT);
  pinMode(PIN_RETRO_RX2, INPUT);
  shiftOut16(0);
  current = 0;
  pinMode(PIN_RETRO_OE, OUTPUT);
  digitalWrite(PIN_RETRO_OE, LOW);  // enable only after a released state is latched
#endif
}

void retroUpdate(const InputState &in) {
#if RETRO_ENABLED
  uint16_t m = 0;
  if (in.up) m |= 1u << RETRO_BIT_UP;
  if (in.down) m |= 1u << RETRO_BIT_DOWN;
  if (in.left) m |= 1u << RETRO_BIT_LEFT;
  if (in.right) m |= 1u << RETRO_BIT_RIGHT;
  for (int i = 0; i < BUTTON_COUNT; i++) if (in.buttons & (1u << i)) m |= 1u << (RETRO_BIT_BUTTON1 + i);
  if (m != current) { shiftOut16(m); current = m; }
#endif
}
