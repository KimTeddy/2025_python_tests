import numpy as np

def look_at_matrix(p1, p2, up=(0, 0, 1)):
    p1, p2, up = np.array(p1), np.array(p2), np.array(up)
    
    # 1. forward (z축 방향) : 1번점에서 2번점으로 향함
    f = p2 - p1
    f = f / np.linalg.norm(f)
    
    # 2. right (x축 방향)
    r = np.cross(up, f)
    r = r / np.linalg.norm(r)
    
    # 3. true up (y축 방향)
    u = np.cross(f, r)
    
    # 4. 회전행렬 (R)
    R = np.eye(4)
    R[0, :3] = r
    R[1, :3] = u
    R[2, :3] = f
    
    # 5. 평행이동 (T)
    R[:3, 3] = p1  # 기준점을 1번 점으로
    
    return R

# 예시
p1 = [0, 0, 0]
p2 = [1, 1, 1]
T = look_at_matrix(p1, p2)
print(np.round(T, 4))
print(T)
