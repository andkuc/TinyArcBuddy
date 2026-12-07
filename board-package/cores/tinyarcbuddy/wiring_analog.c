#include "Arduino.h"

static uint8_t analog_reference = DEFAULT;

void analogReference(uint8_t mode) {
  analog_reference = mode;
}

int analogRead(uint8_t pin) {
  uint8_t ch = pin;
  // Support both channel index (0..3) and Ax / PB pin numbers
  if (pin == A0) ch = 0;      // PB5 / ADC0
  else if (pin == A1) ch = 1; // PB2 / ADC1
  else if (pin == A2) ch = 2; // PB4 / ADC2
  else if (pin == A3) ch = 3; // PB3 / ADC3

  uint8_t refs = 0;
  if (analog_reference == INTERNAL) refs = (1 << REFS1);
  else if (analog_reference == EXTERNAL) refs = (1 << REFS0);

  ADMUX = refs | (ch & 0x0F);
  ADCSRA |= (1 << ADSC);
  while (ADCSRA & (1 << ADSC)) { /* wait */ }
  return ADC;
}
