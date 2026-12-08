#include "Arduino.h"

static uint8_t analog_reference = DEFAULT;

void analogReference(uint8_t mode) {
  analog_reference = mode;
}

int analogRead(uint8_t pin) {
  uint8_t ch;
  // Support Ax aliases, raw ADC channels (0..3), and PB5 (RESET/ADC0)
  if (pin == A0 || pin == 5) ch = 0;      // PB5 / ADC0 (FIRE)
  else if (pin == A1) ch = 1;             // PB2 / ADC1
  else if (pin == A2 || pin == 4) ch = 2; // PB4 / ADC2
  else if (pin == A3) ch = 3;             // PB3 / ADC3
  else ch = pin & 0x0F;

  uint8_t refs = 0;
  if (analog_reference == INTERNAL) refs = (1 << REFS1);
  else if (analog_reference == EXTERNAL) refs = (1 << REFS0);

  ADMUX = refs | ch;
  ADCSRA |= (1 << ADSC);
  while (ADCSRA & (1 << ADSC)) { /* wait */ }
  return ADC;
}
