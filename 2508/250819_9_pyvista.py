# pyvista_chain_from_points.py
from __future__ import annotations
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
    # VTK 'lines' 셀 포맷: [2, i, i+1]가 선분 하나를 의미
    cells = []
    for i in range(n - 1):
        cells.extend([2, i, i + 1])
    cells = np.array(cells, dtype=np.int64)
    return pv.PolyData(points, lines=cells)

# ------------ Geometry (Points + Lines) ------------
# 점(조인트)
point_cloud = pv.PolyData(pts)
# 스타일: spheres
points_actor = plotter.add_points(
    point_cloud,
    render_points_as_spheres=True,
    point_size=20,
    color="#ffffff"
)

# 라인(링크 3개)
line_poly = make_lines_polydata(pts)
lines_actor = plotter.add_mesh(
    line_poly,
    color="#5ab0ff",
    line_width=5,
    render_lines_as_tubes=False,   # True로 바꾸면 튜브(원기둥) 형태
)

# 좌표축 보기 좋게 추가
plotter.add_axes(line_width=2, labels_off=False)  # 화면 우하단 3D 축
plotter.camera_position = 'iso'

# ------------ Public API ------------
def set_joint_positions(joint_xyz: np.ndarray) -> None:
    """
    joint_xyz: shape (4,3) float array
      joint_xyz[0] = base
      joint_xyz[1] = 링크1 끝
      joint_xyz[2] = 링크2 끝
      joint_xyz[3] = 링크3 끝
    """
    if not isinstance(joint_xyz, np.ndarray):
        raise TypeError("joint_xyz must be a numpy ndarray")
    if joint_xyz.shape != (4, 3):
        raise ValueError(f"Expected shape (4,3), got {joint_xyz.shape}")

    # Points 업데이트
    point_cloud.points = joint_xyz

    # Lines 업데이트(연속 선분)
    line_poly.points = joint_xyz
    # (연결 방식은 동일하므로 cells는 재계산 불필요)

    # 갱신 반영
    plotter.render()

# ------------ Demo Animation (원치 않으면 주석 처리) ------------
def demo_update(plotter, step):
    t = step * 0.05
    # 원하는 joint 위치 계산
    L1, L2, L3 = 0.10, 0.10, 0.10
    a1 = 0.8*np.sin(0.8*t)
    a2 = 0.6*np.sin(1.1*t + 0.7)
    a3 = 0.7*np.sin(1.4*t + 1.2)

    p0 = np.array([0.0, 0.0, 0.0], dtype=np.float32)
    p1 = p0 + np.array([L1*np.cos(a1), L1*np.sin(a1), 0.0], dtype=np.float32)
    p2 = p1 + np.array([L2*np.cos(a1+a2), L2*np.sin(a1+a2), 0.02*np.sin(0.6*t)], dtype=np.float32)
    p3 = p2 + np.array([L3*np.cos(a1+a2+a3), L3*np.sin(a1+a2+a3), 0.04*np.sin(0.9*t)], dtype=np.float32)

    set_joint_positions(np.stack([p0, p1, p2, p3], axis=0))

# ------------ Show ------------
if __name__ == "__main__":
    plotter.show(auto_close=False)  # 창 띄운 후 계속 실행
    for step in range(500):
        demo_update(plotter, step)  # 좌표 갱신
        plotter.update()            # 화면 갱신
        plotter.render()
    plotter.close()
