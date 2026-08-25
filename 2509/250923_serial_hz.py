#!/usr/bin/env python3
# serial_hz_monitor_port_in_code.py
# PC Python: Read Arduino Mega2560Pro Mini (CH340G) @1Mbps, Timer2 ≈90Hz frames
# Frame: [0xA5][tick(uint32, LE)][payload(32B)][0x5A]

import sys
import time
import struct
from collections import deque

import serial
from serial.tools import list_ports

# ===== 사용자 설정 =====
PORT = None           # 예) "COM10" 또는 "/dev/ttyUSB0" ; None이면 CH340G 자동 탐지
BAUD = 1_000_000      # 1 Mbps (CH340G/ATmega2560 모두 OK)
STX  = 0xA5
ETX  = 0x5A
PAYLOAD_LEN = 32      # 아두이노 예제 기준
REPORT_INTERVAL = 1.0 # 초
WINDOW = 256          # 롤링 통계 샘플 개수
EMA_ALPHA = 0.2       # Hz EMA 계수

# CH340G의 대표 VID:PID
CH340_VIDPIDS = {(0x1A86, 0x7523), (0x1A86, 0x5523)}

def autodetect_ch340_port():
    """CH340G(1A86:7523/5523) 우선 탐지. 없으면 첫 번째 USB 시리얼 반환."""
    candidates = list(list_ports.comports())
    # 1) CH340G 우선
    for p in candidates:
        if p.vid is not None and p.pid is not None and (p.vid, p.pid) in CH340_VIDPIDS:
            return p.device
    # 2) 그 외 USB 시리얼(ttyUSB/ttyACM/COM 등) 중 하나
    for p in candidates:
        name = (p.device or "").lower()
        if any(k in name for k in ["ttyusb", "ttyacm", "com"]):
            return p.device
    return None

class HzStats:
    def __init__(self, window=256, ema_alpha=0.2):
        self.ts_prev = None
        self.intervals = deque(maxlen=window)
        self.ema = None
        self.ema_alpha = ema_alpha

    def update(self, ts_now):
        if self.ts_prev is None:
            self.ts_prev = ts_now
            return None
        dt = ts_now - self.ts_prev
        self.ts_prev = ts_now
        if dt <= 0:
            return None
        self.intervals.append(dt)
        hz_inst = 1.0 / dt
        if self.ema is None:
            self.ema = hz_inst
        else:
            a = self.ema_alpha
            self.ema = a * hz_inst + (1 - a) * self.ema
        return hz_inst

    def summary(self):
        if not self.intervals:
            return None
        n = len(self.intervals)
        avg_dt = sum(self.intervals) / n
        avg_hz = 1.0 / avg_dt if avg_dt > 0 else 0.0
        mean = avg_dt
        var = sum((d - mean) ** 2 for d in self.intervals) / n
        std_dt = var ** 0.5
        jitter_ms = std_dt * 1000.0
        return {"n": n, "ema_hz": self.ema if self.ema is not None else avg_hz,
                "avg_hz": avg_hz, "jitter_ms": jitter_ms}

def main():
    port = PORT or autodetect_ch340_port()
    if not port:
        print("[ERR] 포트를 찾지 못했습니다. 상단의 PORT 변수에 직접 포트를 지정하세요.", file=sys.stderr)
        sys.exit(1)

    FRAME_LEN = 1 + 4 + PAYLOAD_LEN + 1  # STX + tick(u32) + payload + ETX

    try:
        ser = serial.Serial(
            port=port,
            baudrate=BAUD,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.01,
            write_timeout=0.01,
        )
    except serial.SerialException as e:
        print(f"[ERR] 시리얼 오픈 실패: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"[INFO] Opened {port} @ {BAUD} bps; frame_len={FRAME_LEN} (payload={PAYLOAD_LEN})")
    print(f"[INFO] STX=0x{STX:02X}, ETX=0x{ETX:02X}")
    print("[INFO] Ctrl+C로 종료\n")

    buf = bytearray()
    stats = HzStats(window=WINDOW, ema_alpha=EMA_ALPHA)

    total_frames = 0
    last_report_t = time.time()
    frames_since_report = 0
    last_tick = None
    drop_frames = 0

    try:
        while True:
            try:
                chunk = ser.read(4096)
            except serial.SerialException as e:
                print(f"[ERR] Serial read error: {e}", file=sys.stderr)
                break
            if chunk:
                buf += chunk

            # 파싱 루프
            while True:
                idx = buf.find(bytes([STX]))
                if idx < 0:
                    if len(buf) > FRAME_LEN:
                        buf = buf[-(FRAME_LEN - 1):]
                    break
                if len(buf) < idx + FRAME_LEN:
                    if idx > 0:
                        del buf[:idx]
                    break
                frame = buf[idx:idx + FRAME_LEN]
                if frame[-1] != ETX:
                    del buf[idx:idx + 1]
                    continue

                tick = struct.unpack_from("<I", frame, 1)[0]
                del buf[:idx + FRAME_LEN]

                now = time.time()
                stats.update(now)
                total_frames += 1
                frames_since_report += 1

                if last_tick is not None:
                    if (tick - last_tick) & 0xFFFFFFFF != 1:
                        drop_frames += 1
                last_tick = tick

            t = time.time()
            if t - last_report_t >= REPORT_INTERVAL:
                s = stats.summary()
                if s is None:
                    print("[WAIT] 동기화 중…")
                else:
                    elapsed = t - last_report_t
                    rps = frames_since_report / elapsed if elapsed > 0 else 0.0
                    print(
                        f"[{time.strftime('%H:%M:%S')}] "
                        f"EMA {s['ema_hz']:.3f} Hz | AVG {s['avg_hz']:.3f} Hz | "
                        f"jitter {s['jitter_ms']:.3f} ms | "
                        f"{frames_since_report} frames/{elapsed:.2f}s ≈ {rps:.2f} fps | "
                        f"total {total_frames} | drops {drop_frames}"
                    )
                last_report_t = t
                frames_since_report = 0

    except KeyboardInterrupt:
        print("\n[INFO] 사용자 종료")
    finally:
        try:
            ser.close()
        except Exception:
            pass
        print("[INFO] Serial closed.")

if __name__ == "__main__":
    main()
