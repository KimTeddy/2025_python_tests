// Mega2560Pro Mini, F_CPU = 16 MHz
// 요구: Timer2 CTC로 ≈90 Hz 인터럽트 → loop()에서 Serial.write() (1 Mbps)

#include <Arduino.h>

// ===== 설정 =====
#define SERIAL_BAUD 1000000UL      // 1 Mbps (16 MHz에서 오차 0%)
#define OCR2A_VALUE 173            // 16MHz / (1024*(1+173)) ≈ 89.799 Hz
// Timer2 prescaler = 1024  → CS22=1, CS21=1, CS20=1
#define TIMER2_PRESC_BITS ((1<<CS22)|(1<<CS21)|(1<<CS20))

volatile bool tick_90hz = false;
volatile uint32_t tick_count = 0;

ISR(TIMER2_COMPA_vect) {
  tick_90hz = true;
  tick_count++;
}

void timer2_start_ctc_90hz() {
  cli();

  // 카운터/제어 레지스터 초기화
  TCCR2A = 0;
  TCCR2B = 0;
  TCNT2  = 0;

  // CTC 모드: WGM21=1 (WGM20=0, WGM22=0)
  TCCR2A |= (1 << WGM21);

  // 비교일치 값
  OCR2A = OCR2A_VALUE;

  // 분주비 1024
  TCCR2B |= TIMER2_PRESC_BITS;

  // 비교일치 A 인터럽트 허용
  TIMSK2 |= (1 << OCIE2A);

  sei();
}

void setup() {
  Serial.begin(SERIAL_BAUD);
  while (!Serial) { /* optional */ }

  timer2_start_ctc_90hz();

  Serial.write((const uint8_t*)"BOOT\n", 5);
}

void loop() {
  if (tick_90hz) {
    tick_90hz = false;

    // 예시 페이로드: [0xA5][tick_count(LE 4B)][32B payload][0x5A]
    static uint8_t payload[32];
    static bool init = false;
    if (!init) { for (uint8_t i=0;i<sizeof(payload);++i) payload[i]=i; init=true; }

    uint8_t  stx = 0xA5;
    uint8_t  etx = 0x5A;
    uint32_t cnt = tick_count;

    Serial.write(&stx, 1);
    Serial.write((uint8_t*)&cnt, sizeof(cnt));  // little-endian
    Serial.write(payload, sizeof(payload));
    Serial.write(&etx, 1);

    // 필요하면 길이/CRC-16 추가 권장
  }

  // 다른 작업...
  // Timer2 사용은 millis()/micros()/delay()에 영향 없음
}
