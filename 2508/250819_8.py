# vispy_chain_from_given_points.py
import numpy as np
import vispy.app
import vispy.scene
from vispy.scene import visuals

# ==== Scene 준비 ====
canvas = vispy.scene.SceneCanvas(keys='interactive', show=True,
                                 size=(800, 600),
                                 title="3-Link Chain (Joint positions only)")
view = canvas.central_widget.add_view()
view.camera = 'arcball'
axis = visuals.XYZAxis(parent=view.scene)

# ==== 체인 사양 ====
NUM_JOINTS = 4  # 4개 조인트 => 링크 3개
EDGES = np.array([[0,1],[1,2],[2,3]], dtype=np.int32)

# 초기 joint 좌표 (예시)
pts = np.array([
    [0.0, 0.0, 0.0],
    [0.1, 0.0, 0.0],
    [0.2, 0.1, 0.0],
    [0.3, 0.15, 0.05],
], dtype=np.float32)

# 시각화 객체
markers = visuals.Markers(parent=view.scene)
markers.set_data(pts, size=9, face_color=(1,1,1,0.95))

lines = visuals.Line(pos=pts, connect=EDGES, parent=view.scene,
                     color=(0.3, 0.7, 1.0, 0.9), width=3, method='gl', antialias=True)

# ==== 조인트 좌표만 넣으면 업데이트 ====
def set_joint_positions(joint_xyz: np.ndarray):
    """
    joint_xyz: shape (4,3)
      joint_xyz[0] = base
      joint_xyz[1] = link1 end
      joint_xyz[2] = link2 end
      joint_xyz[3] = link3 end (end-effector)
    """
    if not isinstance(joint_xyz, np.ndarray):
        raise TypeError("joint_xyz must be a numpy ndarray")
    if joint_xyz.shape != (NUM_JOINTS, 3):
        raise ValueError(f"Expected shape (4,3), got {joint_xyz.shape}")

    markers.set_data(joint_xyz, size=9, face_color=(1,0.8,1,0.95))
    lines.set_data(pos=joint_xyz, connect=EDGES)

# ==== 예시: 애니메이션으로 좌표 바꿔보기 ====
t_state = {'t': 0.0}
FPS = 60

def on_timer(event):
    t = t_state['t']
    # 단순 데모: 원형 경로
    pts_demo = np.array([
        [0.0, 0.0, 0.0],
        [0.1, 0.1*np.sin(t), 0.0],
        [0.2*np.cos(t+0.5), 0.2*np.sin(t+0.5), 0.1],
        [0.3*np.cos(t+1.0), 0.2, 0.3*np.sin(t+1.0)],
    ], dtype=np.float32)

    set_joint_positions(pts_demo)
    t_state['t'] = t + 0.05

timer = vispy.app.Timer(interval=1.0/FPS, connect=on_timer, start=True)

if __name__ == "__main__":
    vispy.app.run()
