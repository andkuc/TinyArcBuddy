#include "Arduino.h"

void pinMode(uint8_t pin, uint8_t mode) {
  if (pin > 5) return;
  uint8_t mask = (1 << pin);
  uint8_t oldSREG = SREG;
  cli();
  if (mode == INPUT) {
    DDRB &= ~mask;
    PORTB &= ~mask;
  } else if (mode == INPUT_PULLUP) {
    DDRB &= ~mask;
    PORTB |= mask;
  } else {
    DDRB |= mask;
  }
  SREG = oldSREG;
}

void digitalWrite(uint8_t pin, uint8_t val) {
  if (pin > 5) return;
  uint8_t mask = (1 << pin);
  uint8_t oldSREG = SREG;
  cli();
  if (val == LOW) {
    PORTB &= ~mask;
  } else {
    PORTB |= mask;
  }
  SREG = oldSREG;
}

int digitalRead(uint8_t pin) {
  if (pin > 5) return LOW;
  return (PINB & (1 << pin)) ? HIGH : LOW;
}
