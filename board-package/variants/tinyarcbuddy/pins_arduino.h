#ifndef Pins_Arduino_h
#define Pins_Arduino_h

#include <avr/io.h>

#define NUM_DIGITAL_PINS 6
#define NUM_ANALOG_INPUTS 4

// Analog channel aliases
#define A0 0x80 // PB5 (ADC0 - FIRE button)
#define A1 0x81 // PB2 (ADC1)
#define A2 0x82 // PB4 (ADC2)
#define A3 0x83 // PB3 (ADC3)

// Tiny Arc Buddy hardware pins
#define PIN_BTN_LEFT  PB0
#define PIN_BUZZER    PB1
#define PIN_BTN_RIGHT PB2
#define PIN_OLED_SDA  PB3
#define PIN_OLED_SCL  PB4
#define PIN_BTN_FIRE  A0

#endif
