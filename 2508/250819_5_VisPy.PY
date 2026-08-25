# hand_vispy_demo.py
import numpy as np
from vispy import app, scene, visuals

# -------------------------------
# 21-joint skeleton (MediaPipe order)
#  0: wrist
#  Thumb: 1-4, Index: 5-8, Middle: 9-12, Ring: 13-16, Pinky: 17-20
# -------------------------------
BONES = [
    (0, 1),(1, 2),(2, 3),(3, 4),           # Thumb
    (0, 5),(5, 6),(6, 7),(7, 8),           # Index
    (0, 9),(9,10),(10,11),(11,12),         # Middle
    (0,13),(13,14),(14,15),(15,16),        # Ring
    (0,17),(17,18),(18,19),(19,20),        # Pinky
    (5, 9),(9,13),(13,17)                  # Palm bridges (optional, 시각적 안정)
]
CONNECT = np.array(BONES, dtype=np.uint32)

def Rx(rad):
    c, s = np.cos(rad), np.sin(rad)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]], dtype=np.float32)

def Rz(rad):
    c, s = np.cos(rad), np.sin(rad)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]], dtype=np.float32)

class HandSkeletonVis:
    """
    간단한 FK(forward kinematics) 기반 데모:
      - 각 손가락은 base yaw(스프레드) + x축 회전(굴곡)으로 3세그먼트(L1,L2,L3) 굽힘.
      - set_hand_pose(21x3)를 호출하면 외부 포즈로 즉시 대체 가능.
    """
    def __init__(self, size=(1000, 800), bg='#0b1220'):
        self.canvas = scene.SceneCanvas(keys='interactive', size=size, show=True, bgcolor=bg)
        self.view   = self.canvas.central_widget.add_view()
        self.view.camera = scene.cameras.TurntableCamera(fov=55, distance=0.22, azimuth=60, elevation=25)

        # Visuals
        self.lines   = scene.visuals.Line(pos=np.zeros((21,3), np.float32), connect=CONNECT,
                                          color=(0.92,0.92,0.92,1), width=2.5, antialias=True, parent=self.view.scene)
        self.markers = scene.visuals.Markers()
        self.markers.set_data(np.zeros((21,3), np.float32), face_color=(0.27,0.67,1.0,1), size=6, edge_width=0)
        self.view.add(self.markers)

        # 정적 palm anchor(손바닥 관절 기준점)
        self._anchors, self._yaw = self._default_palm_layout()
        self._L = {
            'thumb':  (0.030, 0.022, 0.018),  # cm -> m 단위 가정
            'finger': (0.038, 0.025, 0.018)
        }
        self._t = 0.0

        # 첫 포즈
        pts = self._pose_from_fk(self._t)
        self._update_visuals(pts)
        self.view.camera.set_range()

        # 타이머(데모 애니메이션)
        self.timer = app.Timer(interval='auto', connect=self._on_timer, start=True)

    # ---------- Public API ----------
    def set_hand_pose(self, pts21: np.ndarray):
        """
        외부 모션캡처 포즈로 교체.
        pts21: (21,3) float array [meters]
        """
        assert pts21.shape == (21,3), "shape must be (21,3)"
        pts = pts21.astype(np.float32)
        self._update_visuals(pts)

    # ---------- Internals ----------
    def _update_visuals(self, pos):
        self.lines.set_data(pos=pos, connect=CONNECT)  # connect는 고정
        self.markers.set_data(pos, size=7)

    def _on_timer(self, event):
        # 데모용: 시간에 따른 굴곡/스프레드 변조
        if event.dt is None:
            self._t += 0.016
        else:
            self._t += float(event.dt)
        pts = self._pose_from_fk(self._t)
        self._update_visuals(pts)

    def _default_palm_layout(self):
        """
        손바닥 레이아웃(좌표계):
          x: 엄지→새끼 방향(+x가 새끼손가락 쪽)
          y: 손목→손끝(+y가 손끝 방향)
          z: 손바닥 normal (Viewer 쪽으로 +z)
        """
        wrist = np.array([0.0, 0.0, 0.0], dtype=np.float32)

        # MCP(각 손가락 기점) 앵커 위치 (meters, 소형 스케일로 설정)
        mcp_idx  = [5, 9,13,17]  # index, middle, ring, pinky
        mcp_x    = [-0.015, 0.000, 0.015, 0.030]  # x 방향으로 펼침
        mcp_y    = [ 0.015, 0.016, 0.015, 0.013]  # 손목에서 약간 전방
        anchors  = {0: wrist}
        for k, i in enumerate(mcp_idx):
            anchors[i] = np.array([mcp_x[k], mcp_y[k], 0.0], dtype=np.float32)

        # Thumb base: 손목 좌하단에서 시작
        anchors[1] = np.array([-0.030, -0.005, 0.0], dtype=np.float32)

        # 고정 yaw(스프레드) [rad]
        yaw = {
            'thumb':  np.deg2rad(-35.0),
            'index':  np.deg2rad(-7.5),
            'middle': np.deg2rad( 0.0),
            'ring':   np.deg2rad( 5.0),
            'pinky':  np.deg2rad(10.0),
        }
        return anchors, yaw

    def _pose_from_fk(self, t: float) -> np.ndarray:
        """
        간단 FK 데모:
          - 각 손가락은 x축 회전으로 굴곡(flexion), z축 yaw로 스프레드(splay).
          - 엄지는 yaw가 크고 길이가 짧음.
          - 약간의 z-펌핑으로 3D 감 추가.
        """
        pts = np.zeros((21,3), dtype=np.float32)
        pts[0] = self._anchors[0]  # wrist

        # 파라미터
        z_breathe = 0.004*np.sin(t*0.8)
        wrist_roll = 0.08*np.sin(t*0.6)
        base_R = Rx(wrist_roll)

        # Helper: 하나의 finger를 채움
        def fill_finger(start_idx, Ls, yaw0, phase, anchor_key):
            """
            start_idx: MediaPipe 시작 인덱스 (Thumb=1, Index=5, Middle=9, Ring=13, Pinky=17)
            Ls: (L1, L2, L3)
            yaw0: base yaw (rad)
            phase: time offset
            anchor_key: MCP anchor dict key
            """
            # 굴곡: MCP/PIP/DIP 각도(rad). 각도 범위를 time으로 완만히 변조
            a = 0.7 + 0.3*np.sin(t*1.3 + phase)    # 0.4~1.0 근처
            b = 0.6 + 0.3*np.sin(t*1.7 + phase+0.7)
            c = 0.5 + 0.3*np.sin(t*2.1 + phase+1.4)

            # 엄지는 기본 굴곡 각도를 약간 키움
            if start_idx == 1:
                a *= 1.1; b *= 1.1

            # 스프레드도 소폭 변조
            yaw = yaw0 + np.deg2rad(4.0)*np.sin(t*0.9 + phase*0.3)

            R = Rz(yaw) @ base_R
            p0 = (R @ (self._anchors[anchor_key] - self._anchors[0])) + self._anchors[0]
            p0[2] += z_breathe  # 손 전체의 미세한 호흡감
            pts[start_idx+0] = p0  # MCP

            # 세그먼트 누적(로컬 x축 회전: 굴곡)
            # 로컬 기준에서 +y 방향이 손가락 진행방향, 굴곡은 x축 회전
            seg_dirs = []
            Rseg = R @ Rx(a)
            p1 = p0 + (Rseg @ np.array([0, Ls[0], 0], np.float32))
            pts[start_idx+1] = p1  # PIP

            Rseg = Rseg @ Rx(b)
            p2 = p1 + (Rseg @ np.array([0, Ls[1], 0], np.float32))
            pts[start_idx+2] = p2  # DIP

            Rseg = Rseg @ Rx(c)
            p3 = p2 + (Rseg @ np.array([0, Ls[2], 0], np.float32))
            pts[start_idx+3] = p3  # TIP

        # 각 손가락 채우기
        fill_finger(1,  self._L['thumb'],  self._yaw['thumb'],  phase=0.0, anchor_key=1)
        fill_finger(5,  self._L['finger'], self._yaw['index'],  phase=0.5, anchor_key=5)
        fill_finger(9,  self._L['finger'], self._yaw['middle'], phase=0.9, anchor_key=9)
        fill_finger(13, self._L['finger'], self._yaw['ring'],   phase=1.3, anchor_key=13)
        fill_finger(17, self._L['finger'], self._yaw['pinky'],  phase=1.7, anchor_key=17)

        return pts.astype(np.float32)

if __name__ == '__main__':
    HandSkeletonVis()
    app.run()
