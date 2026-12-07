#include "Arduino.h"

// Prescaler = 64, 256 ticks per Timer0 overflow
#define MICROSECONDS_PER_TIMER0_OVERFLOW (clockCyclesToMicroseconds(64 * 256))
#define MILLIS_INC (MICROSECONDS_PER_TIMER0_OVERFLOW / 1000)
#define FRACT_INC ((MICROSECONDS_PER_TIMER0_OVERFLOW % 1000) >> 3)
#define FRACT_MAX (1000 >> 3)

volatile unsigned long timer0_overflow_count = 0;
volatile unsigned long timer0_millis = 0;
static unsigned char timer0_fract = 0;

ISR(TIM0_OVF_vect) {
  unsigned long m = timer0_millis;
  unsigned char f = timer0_fract;

  m += MILLIS_INC;
  f += FRACT_INC;
  if (f >= FRACT_MAX) {
    f -= FRACT_MAX;
    m += 1;
  }

  timer0_fract = f;
  timer0_millis = m;
  timer0_overflow_count++;
}

unsigned long millis(void) {
  unsigned long m;
  uint8_t oldSREG = SREG;
  cli();
  m = timer0_millis;
  SREG = oldSREG;
  return m;
}

unsigned long micros(void) {
  unsigned long m;
  uint8_t oldSREG = SREG, t;

  cli();
  m = timer0_overflow_count;
  t = TCNT0;
  if ((TIFR & (1 << TOV0)) && (t < 255)) {
    m++;
  }
  SREG = oldSREG;

  return ((m << 8) + t) * (64 / clockCyclesPerMicrosecond());
}

void delay(unsigned long ms) {
  uint32_t start = micros();
  while (ms > 0) {
    while (ms > 0 && (micros() - start) >= 1000) {
      ms--;
      start += 1000;
    }
  }
}

void delayMicroseconds(unsigned int us) {
#if F_CPU >= 16000000L
  if (us <= 1) return;
  us <<= 2;
  us -= 5;
#elif F_CPU >= 8000000L
  if (us <= 2) return;
  us <<= 1;
  us -= 4;
#else
  if (us <= 16) return;
  if (us <= 25) return;
  us -= 22;
  us >>= 2;
#endif
  __asm__ __volatile__ (
    "1: sbiw %0,1" "\n\t"
    "brne 1b" : "=w" (us) : "0" (us)
  );
}

void init(void) {
  sei();

  // Timer0: Fast PWM, prescaler 64, overflow interrupt enabled for millis/micros
  TCCR0A = (1 << WGM01) | (1 << WGM00);
  TCCR0B = (1 << CS01) | (1 << CS00);
  TIMSK |= (1 << TOIE0);

  // ADC: enable with ~125 kHz clock
#if F_CPU >= 16000000L
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1) | (1 << ADPS0);
#else
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1);
#endif
}
