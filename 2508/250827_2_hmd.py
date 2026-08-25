# hmd_pose_print_arrays.py
import time
import numpy as np
import openvr
from math import sqrt

def init_vr():
    openvr.init(openvr.VRApplication_Scene)
    return openvr.VRSystem(), openvr.VRCompositor()

def shutdown_vr():
    openvr.shutdown()

def pose_mat34_to_mat44(m34):
    M = np.eye(4, dtype=np.float32)
    M[:3, :3] = np.array([[m34[0][0], m34[0][1], m34[0][2]],
                          [m34[1][0], m34[1][1], m34[1][2]],
                          [m34[2][0], m34[2][1], m34[2][2]]], dtype=np.float32)
    M[:3, 3]  = np.array([m34[0][3], m34[1][3], m34[2][3]], dtype=np.float32)
    return M

def mat3_to_quat(R):
    t = R[0,0] + R[1,1] + R[2,2]
    if t > 0:
        S = sqrt(t + 1.0) * 2.0
        w = 0.25 * S
        x = (R[2,1] - R[1,2]) / S
        y = (R[0,2] - R[2,0]) / S
        z = (R[1,0] - R[0,1]) / S
    else:
        if R[0,0] > R[1,1] and R[0,0] > R[2,2]:
            S = sqrt(1.0 + R[0,0] - R[1,1] - R[2,2]) * 2.0
            w = (R[2,1] - R[1,2]) / S
            x = 0.25 * S
            y = (R[0,1] + R[1,0]) / S
            z = (R[0,2] + R[2,0]) / S
        elif R[1,1] > R[2,2]:
            S = sqrt(1.0 + R[1,1] - R[0,0] - R[2,2]) * 2.0
            w = (R[0,2] - R[2,0]) / S
            x = (R[0,1] + R[1,0]) / S
            y = 0.25 * S
            z = (R[1,2] + R[2,1]) / S
        else:
            S = sqrt(1.0 + R[2,2] - R[0,0] - R[1,1]) * 2.0
            w = (R[1,0] - R[0,1]) / S
            x = (R[0,2] + R[2,0]) / S
            y = (R[1,2] + R[2,1]) / S
            z = 0.25 * S
    return np.array([x, y, z, w], dtype=np.float32)

def extract_t_q_from_pose_matrix34(m34):
    M44 = pose_mat34_to_mat44(m34)
    t = M44[:3, 3].copy()
    q = mat3_to_quat(M44[:3, :3].copy())  # (x,y,z,w)
    return t, q

def print_hmd_pose_loop(freq_hz=30.0):
    vr_sys, vr_comp = init_vr()
    dt = 1.0 / float(freq_hz)
    try:
        print("Press Ctrl+C to stop.")
        # (중요) 배열을 미리 만들고 매 프레임 재사용해도 OK
        poses_t = openvr.TrackedDevicePose_t * openvr.k_unMaxTrackedDeviceCount
        render_poses = poses_t()
        game_poses   = poses_t()

        while True:
            # 필수: 두 배열을 인자로 넘겨야 함
            vr_comp.waitGetPoses(render_poses, game_poses)

            hmd_pose = render_poses[openvr.k_unTrackedDeviceIndex_Hmd]
            if hmd_pose.bPoseIsValid:
                t, q = extract_t_q_from_pose_matrix34(hmd_pose.mDeviceToAbsoluteTracking)
                print(f"pos[m]=[{t[0]:+ .4f}, {t[1]:+ .4f}, {t[2]:+ .4f}]  "
                      f"quat(x,y,z,w)=[{q[0]:+ .5f}, {q[1]:+ .5f}, {q[2]:+ .5f}, {q[3]:+ .5f}]")
            else:
                print("HMD pose invalid (tracking lost)")
            time.sleep(dt)
    except KeyboardInterrupt:
        pass
    finally:
        shutdown_vr()

if __name__ == "__main__":
    print_hmd_pose_loop(freq_hz=30.0)
