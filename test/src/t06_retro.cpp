// Step 6: retro add-on board. Walks a LOW level across RP1..RP16 on J2 (one line every
// 0.5 s) and prints RX1/RX2. Measure each J2 pin against GND (pin 17) with a pull-up
// (e.g. 10k to 5 V): exactly one line is LOW at a time. Bridge RX1/RX2 to 5 V to see them.
#include <Arduino.h>
#include "config.h"

static void retroWrite(uint16_t lowMask) {
  // A set bit pulls the line LOW: the 595 output goes LOW, the 74LVC07A output conducts.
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
  pinMode(PIN_RETRO_RX1, INPUT);
  pinMode(PIN_RETRO_RX2, INPUT);
  retroWrite(0);
  digitalWrite(PIN_RETRO_OE, LOW);  // outputs on only after a defined state was latched
  delay(1500);
  Serial.println("\n== t06_retro ==");
}

void loop() {
  for (int bit = 0; bit < 16; bit++) {
    retroWrite(1u << bit);
    Serial.printf("RP%-2d LOW   RX1=%d RX2=%d\n", bit + 1, digitalRead(PIN_RETRO_RX1), digitalRead(PIN_RETRO_RX2));
    delay(500);
  }
}
