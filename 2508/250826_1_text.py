import vispy.scene
from vispy.scene import visuals

canvas = vispy.scene.SceneCanvas(keys='interactive', show=True, size=(1280, 720))
view = canvas.central_widget.add_view()
view.camera = 'arcball'

# 3D 내용 예시
axis = visuals.XYZAxis(parent=view.scene)

# ---- 화면 고정 텍스트 (overlay) ----
hud = visuals.Text(
    "FPS: 60",
    parent=canvas.scene,          # ← 중요: 카메라와 분리됨
    anchor_x='left', anchor_y='top',
    font_size=14, color='white'
)

# 화면 픽셀 좌표로 위치 지정 (원점은 좌하단이므로 top 배치 시 높이에서 빼줌)
MARGIN = 10
hud.pos = (MARGIN, canvas.size[1] - MARGIN)

# 리사이즈 시 위치 재계산
@canvas.events.resize.connect
def _on_resize(event):
    hud.pos = (MARGIN, canvas.size[1] - MARGIN)

# 깊이 테스트 끄면 3D 물체 위에 항상 보임
hud.set_gl_state('translucent', depth_test=False)
