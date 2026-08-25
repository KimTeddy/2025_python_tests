#!/usr/bin/env python
import time
import ctypes
import numpy as np
import openvr

# === Helper functions ===
def mat34_to_R_t(M):  # HmdMatrix34_t -> (R, t)
    R = np.array([[M.m[0][0], M.m[0][1], M.m[0][2]],
                  [M.m[1][0], M.m[1][1], M.m[1][2]],
                  [M.m[2][0], M.m[2][1], M.m[2][2]]], dtype=float)
    t = np.array([M.m[0][3], M.m[1][3], M.m[2][3]], dtype=float)
    return R, t

def rot_angle(R):     # 회전 변화량(rad)
    tr = np.clip((np.trace(R) - 1) / 2, -1, 1)
    return np.arccos(tr)

# === 초기화 ===
openvr.init(openvr.VRApplication_Scene)
vr_sys = openvr.VRSystem()
vr_comp = openvr.VRCompositor()

poses = []
prev_pose = None
POS_EPS = 1e-3          # 1 mm
ANG_EPS = np.deg2rad(0.05)  # ~0.05도
prev_ts = 0
idx_cnt = 0
idx_changed_cnt = 0

try:
    while True:
        # ---- 포즈 얻기 ----
        poses, _ = vr_comp.waitGetPoses(poses, None)

        # ---- 프레임 타이밍 ----
        timing = openvr.Compositor_FrameTiming()
        timing.m_nSize = ctypes.sizeof(openvr.Compositor_FrameTiming)  # 핵심 수정
        ok = vr_comp.getFrameTiming(0)
        idx_cnt += 1
        if not ok:
            print("GetFrameTiming failed")
            continue

        frame_time = timing.m_flSystemTimeInSeconds  # 시스템 시간(초)
        frame_idx  = timing.m_nFrameIndex

        # ---- 특정 트래커 (예: index=3) ----
        idx = 1  # 필요에 맞게 조정
        p = poses[idx]
        if not p.bPoseIsValid:
            continue

        R, t = mat34_to_R_t(p.mDeviceToAbsoluteTracking)

        # ---- 변경 감지 ----
        changed = False
        if prev_pose is None:
            changed = True
        else:
            R_prev, t_prev = prev_pose
            dp = np.linalg.norm(t - t_prev)
            dR = R @ R_prev.T
            da = rot_angle(dR)
            changed = (dp > POS_EPS) or (da > ANG_EPS)


        if changed:
            idx_changed_cnt += 1
            host_ts = time.time()  # host 시각
            print(f"[frame {idx_changed_cnt}, {idx_cnt}] "
                  f"pose changed @sys={frame_time:.6f}s host={1/(host_ts-prev_ts):.6f}s "
                  f"pos={t} ")
            prev_pose = (R, t)
            prev_ts = host_ts

        # time.sleep(0.0001)

except KeyboardInterrupt:
    print("종료")

finally:
    openvr.shutdown()
