# pyvista_chain_from_points_anim.py
from __future__ import annotations
import time
import numpy as np
import pyvista as pv

# ------------ Scene ------------
plotter = pv.Plotter(window_size=(900, 600))
plotter.set_background('black')

# 초기 예시 좌표 (4 x 3): 원점에서 x축 방향으로 뻗는 형태
pts = np.array([
    [0.00, 0.00, 0.00],   # p0 (base)
    [0.10, 0.00, 0.00],   # p1
    [0.20, 0.05, 0.00],   # p2
    [0.30, 0.10, 0.02],   # p3 (end)
], dtype=np.float32)

# ------------ Helpers ------------
def make_lines_polydata(points: np.ndarray) -> pv.PolyData:
    """
    points: (N,3) 연속 조인트 좌표.
    리턴: 연속 선분을 가진 PolyData (0-1, 1-2, 2-3 ...).
    """
    n = points.shape[0]
    assert n >= 2
    cells = []
    for i in range(n - 1):
        cells.extend([2, i, i + 1])  # VTK line cell: [2, v0, v1]
    cells = np.array(cells, dtype=np.int64)
    return pv.PolyData(points, lines=cells)

# ------------ Geometry (Points + Lines) ------------
point_cloud = pv.PolyData(pts)
points_actor = plotter.add_points(
    point_cloud,
    render_points_as_spheres=True,
    point_size=20,
    color="#ffffff",
)
line_poly = make_lines_polydata(pts)
lines_actor = plotter.add_mesh(
    line_poly,
    color="#5ab0ff",
    line_width=5,
    render_lines_as_tubes=False,   # True면 원기둥
)

plotter.add_axes(line_width=2, labels_off=False)
plotter.camera_position = 'iso'

# ------------ Public API ------------
def set_joint_positions(joint_xyz: np.ndarray) -> None:
    """
    joint_xyz: shape (4,3) float array
    """
    if not isinstance(joint_xyz, np.ndarray):
        raise TypeError("joint_xyz must be a numpy ndarray")
    if joint_xyz.shape != (4, 3):
        raise ValueError(f"Expected shape (4,3), got {joint_xyz.shape}")

    point_cloud.points = joint_xyz
    line_poly.points = joint_xyz
    plotter.render()

# ------------ Demo Motion ------------
FPS = 60
DT = 1.0 / FPS

def demo_pose(t: float) -> np.ndarray:
    # 링크 길이는 의미 없음: 단지 보기용 궤적
    L1, L2, L3 = 0.10, 0.10, 0.10
    a1 = 0.8*np.sin(0.8*t)
    a2 = 0.6*np.sin(1.1*t + 0.7)
    a3 = 0.7*np.sin(1.4*t + 1.2)
    p0 = np.array([0.0, 0.0, 0.0], dtype=np.float32)
    p1 = p0 + np.array([L1*np.cos(a1),         L1*np.sin(a1),         0.0], dtype=np.float32)
    p2 = p1 + np.array([L2*np.cos(a1+a2),      L2*np.sin(a1+a2),      0.02*np.sin(0.6*t)], dtype=np.float32)
    p3 = p2 + np.array([L3*np.cos(a1+a2+a3),   L3*np.sin(a1+a2+a3),   0.04*np.sin(0.9*t)], dtype=np.float32)
    return np.stack([p0, p1, p2, p3], axis=0)

# ------------ Animation ------------
t = 0.0

if __name__ == "__main__":

    # (A) 신버전: add_animation_callback 지원 시
    if hasattr(plotter, "add_animation_callback"):
        def anim_cb(pl: pv.Plotter, step: int) -> None:
            global t
            t += DT
            set_joint_positions(demo_pose(t))

        plotter.add_animation_callback(anim_cb, interval=DT)  # interval 단위: 초
        plotter.show()

    # (B) 구버전: 수동 루프
    else:
        plotter.show(auto_close=False)
        last = time.perf_counter()
        try:
            while not plotter.closed:
                now = time.perf_counter()
                # 간단한 고정 FPS 타이밍
                if now - last >= DT:
                    t += now - last
                    last = now
                    set_joint_positions(demo_pose(t))
                    plotter.update()
                    plotter.render()
                else:
                    # CPU 점유 낮추기
                    time.sleep(0.001)
        finally:
            plotter.close()
