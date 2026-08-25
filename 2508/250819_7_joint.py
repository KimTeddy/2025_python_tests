# -*- coding: utf-8 -*-
# vispy: gallery 10

import numpy as np
import vispy.app
import vispy.scene
from vispy.scene import visuals

# =========================================================
# 1) Kinematics 유틸: 회전/변환 행렬 & FK
# =========================================================
def hat(v):
    """벡터 -> so(3) skew-symmetric (Rodrigues 보조용). v: (3,)"""
    x, y, z = v
    return np.array([[0, -z,  y],
                     [z,  0, -x],
                     [-y, x,  0]], dtype=np.float32)

def rot_from_axis_angle(axis, theta):
    """축-각 회전 (Rodrigues): axis는 정규화된 (3,), theta [rad]"""
    a = axis / (np.linalg.norm(axis) + 1e-12)
    K = hat(a)
    I = np.eye(3, dtype=np.float32)
    R = I + np.sin(theta) * K + (1 - np.cos(theta)) * (K @ K)
    return R

def make_T(R, t):
    """3x3 R, 3x1 t -> 4x4 T"""
    T = np.eye(4, dtype=np.float32)
    T[:3,:3] = R
    T[:3, 3] = t
    return T

def fk_chain(angles, link_lengths, axes):
    """
    단순 시리얼 체인 FK.
    - angles: [θ1..θ4] (rad)
    - link_lengths: [L1..L4]
    - axes: 각 조인트 회전축 리스트 [(3,), ...], 예: z, y, y, y
    반환: 조인트/말단 좌표 리스트 [p0(기준), p1, p2, p3, p4] shape (5,3)
    """
    assert len(angles) == len(link_lengths) == len(axes) == 4

    # 기준 좌표
    T = np.eye(4, dtype=np.float32)
    pts = [T[:3, 3].copy()]  # p0 = (0,0,0)

    for i in range(4):
        # i번째 조인트에서 회전 (revolute)
        R = rot_from_axis_angle(np.array(axes[i], dtype=np.float32), angles[i])
        T = T @ make_T(R, np.zeros(3, dtype=np.float32))
        # i번째 링크를 x축 방향으로 L 이동(원하는 축으로 바꿔도 됨)
        t_local = np.array([link_lengths[i], 0.0, 0.0], dtype=np.float32)
        T = T @ make_T(np.eye(3, dtype=np.float32), t_local)
        pts.append(T[:3, 3].copy())

    return np.stack(pts, axis=0)  # (5,3)

# =========================================================
# 2) VisPy Scene 준비
# =========================================================
canvas = vispy.scene.SceneCanvas(keys='interactive', show=True, size=(900, 650),
                                 title="4-DOF Robot Chain (VisPy)")
view = canvas.central_widget.add_view()
view.camera = 'arcball'  # 'turntable'도 가능

# 3D 축
axis = visuals.XYZAxis(parent=view.scene)

# =========================================================
# 3) 체인 파라미터 설정
# =========================================================
# 링크 길이 (m 단위 가정)
link_lengths = [0.12, 0.10, 0.08, 0.06]

# 각 조인트 회전축(정규화 필요 없음; 내부에서 정규화)
# 예시: 1번 Z축, 2~4번 Y축 회전
axes = [
    [0, 0, 1],  # J1: z-rot
    [0, 1, 0],  # J2: y-rot
    [0, 1, 0],  # J3: y-rot
    [0, 1, 0],  # J4: y-rot
]

# 초기 각도 (rad)
q0 = np.deg2rad([0, 20, -15, 10])

# 초기 포즈 계산
pts = fk_chain(q0, link_lengths, axes)

# =========================================================
# 4) 스켈레톤(노드/엣지) 시각화 객체
# =========================================================
# 노드: 조인트 5개(기준 포함)
markers = visuals.Markers(parent=view.scene)
markers.set_data(pts, face_color=(1, 1, 1, 0.9), size=8)

# 엣지: (p0-p1), (p1-p2), (p2-p3), (p3-p4)
edges = np.array([[0,1],[1,2],[2,3],[3,4]], dtype=np.int32)
lines = visuals.Line(pos=pts, connect=edges, parent=view.scene,
                     color=(0.35, 0.7, 1.0, 0.9), width=3, method='gl', antialias=True)

# 시야 중앙을 체인 중간쯤에 두기
view.camera.center = pts.mean(axis=0)

# =========================================================
# 5) 애니메이션: q(t)로 주기적 모션
# =========================================================
FPS = 60
t_state = {'t': 0.0}

def on_timer(event):
    t = t_state['t']

    # 간단한 데모용 모션 (사인/코사인 조합)
    q = np.array([
        q0[0] + np.deg2rad(30.0) * np.sin(2*np.pi*0.3*t + 0.0),
        q0[1] + np.deg2rad(20.0) * np.sin(2*np.pi*0.5*t + 0.6),
        q0[2] + np.deg2rad(25.0) * np.cos(2*np.pi*0.4*t + 0.9),
        q0[3] + np.deg2rad(35.0) * np.sin(2*np.pi*0.6*t + 1.5),
    ], dtype=np.float32)

    new_pts = fk_chain(q, link_lengths, axes)

    # 업데이트
    markers.set_data(new_pts, face_color=(1, 1, 1, 0.9), size=8)
    lines.set_data(pos=new_pts, connect=edges)

    t_state['t'] = t + 1.0/FPS

timer = vispy.app.Timer(interval=1.0/FPS, connect=on_timer, start=True)

if __name__ == '__main__':
    import sys
    if sys.flags.interactive != 1:
        vispy.app.run()

