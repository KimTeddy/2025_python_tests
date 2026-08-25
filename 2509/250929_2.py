# # ===== Shared manual spec (single source of truth) =====
# def make_manual_lines():
#     mode = [
#         'mode:',
#         '- "browser": 0번(그리드) + ←/→로 센서 넘기는 시계열 뷰어',
#         '- "scatter": 0번(그리드) + ←/→로 센서 넘기는 Temp(x)-Pres(y) 산점도 뷰어',
#     ]
#     kwargs = [
#         'kwargs (scatter 전용):',
#         '- ms (marker size): 마커 크기(pt)',
#         '- alpha (opacity): 투명도',
#     ]
#     keys = [
#         'keys:',
#         '- ←/→       : 이전/다음 화면 (0=그리드, 1..N=각 센서)',
#         '- g          : 그리드(0번)로 이동',
#         '- Home/End   : 0번/마지막 센서',
#         '- m          : 모드 토글 (browser ↔ scatter)',
#         '- q / ESC    : 종료',
#     ]
#     # 섹션 사이에 빈 줄 하나씩
#     return mode + [''] + kwargs + [''] + keys

# def make_manual_text():
#     return "\n".join(make_manual_lines())


# def print_manual_ansi():
#     BLUE = "\x1b[94m"; CYAN="\x1b[96m"; MAG="\x1b[95m"; BOLD="\x1b[1m"; RESET="\x1b[0m"
#     raw = make_manual_lines()

#     # 하이라이트
#     lines = []
#     for s in raw:
#         if not s:
#             lines.append("")
#             continue
#         if s.endswith(':'):
#             lines.append(f"{BOLD}{s}{RESET}")
#         else:
#             s = (s.replace('←/→', f"{BOLD}{CYAN}←/→{RESET}")
#                    .replace('Home/End', f"{BOLD}{CYAN}Home/End{RESET}")
#                    .replace(' g ', f" {BOLD}{CYAN}g{RESET} ")
#                    .replace(' m ', f" {BOLD}{CYAN}m{RESET} ")
#                    .replace('q / ESC', f"{BOLD}{CYAN}q / ESC{RESET}")
#                    .replace('"browser"', f'{BOLD}{CYAN}"browser"{RESET}')
#                    .replace('"scatter"', f'{BOLD}{CYAN}"scatter"{RESET}')
#                    .replace('ms (marker size)', f'{BOLD}{MAG}ms{RESET} (marker size)')
#                    .replace('alpha (opacity)', f'{BOLD}{MAG}alpha{RESET} (opacity)'))
#             lines.append(s)

#     width = max(len(_strip_ansi(l)) for l in lines) + 2
#     top = "┏" + "━"*width + "┓"
#     bot = "┗" + "━"*width + "┛"
#     print(BLUE + top + RESET)
#     for ln in lines:
#         pad = " " * (width - len(_strip_ansi(ln)))
#         print(BLUE + "┃ " + RESET + ln + pad + BLUE + " ┃" + RESET)
#     print(BLUE + bot + RESET)

# def _strip_ansi(s:str)->int:
#     import re
#     return re.sub(r"\x1b\[[0-9;]*m", "", s)

# if __name__ == "__main__":
#     print_manual_ansi()
#     # Windows 색 미출력 시: pip install colorama 후
#     # from colorama import init; init()

# pip install wcwidth  # (권장) 한 번만 설치
import re
import sys
# try:
#     from wcwidth import wcswidth  # 유니코드 표시 폭 계산
# except Exception:
    # fallback: wcwidth가 없을 때 동작 (대략적, 정확도는 wcwidth가 더 좋음)
import unicodedata
def wcswidth(s: str) -> int:
    s = re.sub(r"\x1b\[[0-9;]*m", "", s)
    w = 0
    for ch in s:
        ea = unicodedata.east_asian_width(ch)
        w += 2 if ea in ("W", "F") else 1
    return w

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")

def _strip_ansi(s: str) -> str:
    return ANSI_RE.sub("", s)

def _disp_len(s: str) -> int:
    # ANSI 코드 제거 후 표시 폭 기준 길이
    return wcswidth(_strip_ansi(s))

def make_manual_lines():
    mode = [
        'mode:',
        '- "browser": 0번(그리드) + ←/→로 센서 넘기는 시계열 뷰어',
        '- "scatter": 0번(그리드) + ←/→로 센서 넘기는 Temp(x)-Pres(y) 산점도 뷰어',
    ]
    kwargs = [
        'kwargs (scatter 전용):',
        '- ms (marker size): 마커 크기(pt)',
        '- alpha (opacity): 투명도',
    ]
    keys = [
        'keys:',
        '- ←/→       : 이전/다음 화면 (0=그리드, 1..N=각 센서)',
        '- g          : 그리드(0번)로 이동',
        '- Home/End   : 0번/마지막 센서',
        '- m          : 모드 토글 (browser ↔ scatter)',
        '- q / ESC    : 종료',
    ]
    return mode + [''] + kwargs + [''] + keys

def print_manual_ansi():
    BLUE = "\x1b[94m"; CYAN="\x1b[96m"; MAG="\x1b[95m"; BOLD="\x1b[1m"; RESET="\x1b[0m"

    # --- 내용 & 하이라이트 ---
    raw = make_manual_lines()
    lines = []
    for s in raw:
        if not s:
            lines.append("")
            continue
        if s.endswith(':'):
            lines.append(f"{BOLD}{s}{RESET}")
        else:
            s = (s
                 .replace('←/→', f"{BOLD}{CYAN}←/→{RESET}")
                 .replace('Home/End', f"{BOLD}{CYAN}Home/End{RESET}")
                 .replace('"browser"', f'{BOLD}{CYAN}"browser"{RESET}')
                 .replace('"scatter"', f'{BOLD}{CYAN}"scatter"{RESET}')
                 .replace('ms (marker size)', f'{BOLD}{MAG}ms{RESET} (marker size)')
                 .replace('alpha (opacity)', f'{BOLD}{MAG}alpha{RESET} (opacity)'))
            # ' g ', ' m ' 같은 단독 키워드는 정규식으로 보완
            s = re.sub(r'\b([gm])\b', lambda m: f"{BOLD}{CYAN}{m.group(1)}{RESET}", s)
            lines.append(s)

    # --- 표시 폭 기준으로 박스 폭 계산 ---
    inner_width = max(_disp_len(l) for l in lines) + 2  # 좌우 여백 1칸씩
    top = "┏━" + "━"*inner_width + "━┓"
    bot = "┗━" + "━"*inner_width + "━┛"

    # Windows에서 화살표/한글 깨짐 방지(가능하면)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    print(BLUE + top + RESET)
    for ln in lines:
        pad_spaces = inner_width - _disp_len(ln)
        pad = " " * max(0, pad_spaces)
        print(BLUE + "┃ " + RESET + ln + pad + BLUE + " ┃" + RESET)
    print(BLUE + bot + RESET)

if __name__ == "__main__":
    print_manual_ansi()
