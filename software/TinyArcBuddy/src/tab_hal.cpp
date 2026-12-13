/*
 * =========================================================================================
 * TINY ARC BUDDY - INTERNAL HARDWARE ABSTRACTION LAYER (Rev. 1.1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_hal_priv.h"
#include "tab_audio.h"
#include "tab_input.h"
#include "tab_oled.h"

static inline void i2cDelay() {
#if F_CPU >= 16000000L
  __asm__ __volatile__("nop\n\t nop\n\t");
#endif
}

void tabHalInit() {
  // OLED I2C lines + Buzzer as outputs; buzzer starts safely LOW
  DDRB |= (1 << TAB_OLED_SDA) | (1 << TAB_OLED_SCL) | (1 << TAB_BUZZER);
  PORTB &= ~(1 << TAB_BUZZER);
  PORTB |= (1 << TAB_OLED_SDA) | (1 << TAB_OLED_SCL);

  // External 10 kOhm pull-downs on BTN_LEFT & BTN_RIGHT (Active-HIGH)
  DDRB &= ~((1 << TAB_BTN_LEFT) | (1 << TAB_BTN_RIGHT));
  PORTB &= ~((1 << TAB_BTN_LEFT) | (1 << TAB_BTN_RIGHT));

  // ADC0 (PB5 / RESET) for FIRE button 10 kOhm / 68 kOhm voltage divider
  ADMUX = 0x00;
#if F_CPU >= 16000000L
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1) | (1 << ADPS0);
#else
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1);
#endif
}

void buddyInit() {
  soundInit();
  oledInit();
  btnInit();
}

void tabI2cStart() {
  DDRB |= (1 << TAB_OLED_SDA) | (1 << TAB_OLED_SCL);
  PORTB |= (1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SCL);
  i2cDelay();
  PORTB &= ~(1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB &= ~(1 << TAB_OLED_SCL);
  i2cDelay();
}

void tabI2cStop() {
  DDRB |= (1 << TAB_OLED_SDA);
  PORTB &= ~(1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SCL);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SDA);
  i2cDelay();
}

void tabI2cWrite(uint8_t data) {
  for (uint8_t i = 0; i < 8; i++) {
    if (data & 0x80) PORTB |= (1 << TAB_OLED_SDA);
    else PORTB &= ~(1 << TAB_OLED_SDA);
    i2cDelay();
    PORTB |= (1 << TAB_OLED_SCL);
    i2cDelay();
    PORTB &= ~(1 << TAB_OLED_SCL);
    data <<= 1;
  }

  // 9th clock (ACK): release SDA to Hi-Z so SSD1306 ACK pull-down never shorts against HIGH
  PORTB &= ~(1 << TAB_OLED_SDA);
  DDRB &= ~(1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SCL);
  i2cDelay();
  PORTB &= ~(1 << TAB_OLED_SCL);
  i2cDelay();
  DDRB |= (1 << TAB_OLED_SDA);
}

uint16_t tabHalReadFireAdc() {
  ADMUX = 0x00;
  ADCSRA |= (1 << ADSC);
  while (ADCSRA & (1 << ADSC)) { /* wait for conversion */ }
  return ADC;
}
