import matplotlib.pyplot as plt

# ===== Shared manual spec (single source of truth) =====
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
    # 섹션 사이에 빈 줄 하나씩
    return mode + [''] + kwargs + [''] + keys

def make_manual_text():
    return "\n".join(make_manual_lines())


def draw_manual_overlay(ax, loc="lower left", fontsize=9):
    text = make_manual_text()
    anchors = {
        "lower left":  dict(x=0.02, y=0.02, ha="left",  va="bottom"),
        "lower right": dict(x=0.98, y=0.02, ha="right", va="bottom"),
        "upper left":  dict(x=0.02, y=0.98, ha="left",  va="top"),
        "upper right": dict(x=0.98, y=0.98, ha="right", va="top"),
    }
    kw = anchors.get(loc, anchors["lower left"])

    return ax.text(
        kw["x"], kw["y"], text,
        transform=ax.transAxes,
        ha=kw["ha"], va=kw["va"],
        family="monospace", fontsize=fontsize, linespacing=1.25, color="#f8fafc",
        bbox=dict(boxstyle="round,pad=0.6,rounding_size=0.06",
                  fc="#0f172a",   # 배경
                  ec="#60a5fa",   # 테두리
                  lw=1.8, alpha=0.96)
    )

# 사용 예시
if __name__ == "__main__":
    fig, ax = plt.subplots()
    ax.plot([0,1,2],[0,1,0])
    manual_artist = draw_manual_overlay(ax, loc="lower left")
    plt.show()
