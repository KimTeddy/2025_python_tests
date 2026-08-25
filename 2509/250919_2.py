import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import RBFInterpolator  # SciPy >= 1.10 권장

# ==== 원본 3x3 격자 점 ====
x = np.linspace(-1, 1, 3)
y = np.linspace(-1, 1, 3)
X, Y = np.meshgrid(x, y)

# 예시 Z (중앙 봉긋, 천 느낌)
Z = np.array([
    [0.0, 0.5, 0.0],
    [0.5, 2.0, 0.5],
    [3.0, 0.5, 0.2]
], dtype=float)

# ==== RBF 보간기 학습 ====
# kernel: 'thin_plate_spline'가 천처럼 부드러운 곡률에 잘 맞음
# smoothing(람다)로 과적합/진동 제어 (0~1 사이로 시작해서 조정)
pts = np.column_stack([X.ravel(), Y.ravel()])
vals = Z.ravel()

# ... 위의 pts, vals을 만든 뒤에 이어서 ...

# 데이터 외곽에 얕은 앵커 포인트 추가 (예: z=0.0으로 완만히 내려가게)
ring_margin = 0.5
ring_x = np.array([x.min()-ring_margin, x.max()+ring_margin, x.min()-ring_margin, x.max()+ring_margin])
ring_y = np.array([y.min()-ring_margin, y.min()-ring_margin, y.max()+ring_margin, y.max()+ring_margin])
ring_z = np.full_like(ring_x, 0.0, dtype=float)  # 외곽은 낮게/평평하게

pts_aug = np.vstack([pts, np.column_stack([ring_x, ring_y])])
vals_aug = np.concatenate([vals, ring_z])

rbf = RBFInterpolator(
    pts_aug, vals_aug,
    kernel='thin_plate_spline',
    smoothing=0.05  # 앵커가 생기면 smoothing을 조금 올려 부드럽게
)

# ==== 촘촘한 격자 + 여유(margin) ====
margin = 0.3  # 데이터 영역 밖으로 확장하는 여유
n = 120       # 촘촘한 정도 (해상도)
x_min, x_max = x.min() - margin, x.max() + margin
y_min, y_max = y.min() - margin, y.max() + margin

x_dense = np.linspace(x_min, x_max, n)
y_dense = np.linspace(y_min, y_max, n)
X_dense, Y_dense = np.meshgrid(x_dense, y_dense)

# RBF로 외삽 포함 평가
XY_dense = np.column_stack([X_dense.ravel(), Y_dense.ravel()])
Z_dense = rbf(XY_dense).reshape(X_dense.shape)

# ==== 그리기 ====
fig = plt.figure()
ax = fig.add_subplot(111, projection="3d")

surf = ax.plot_surface(X_dense, Y_dense, Z_dense, cmap="viridis", alpha=0.95, linewidth=0, antialiased=True)
ax.scatter(X, Y, Z, s=80, c="red")  # 원본 9개 점(마커 색은 기본값)

ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z")
ax.set_title("Cloth-like Surface with Margin (RBF Extrapolation)")
# 카메라 시점 설정: +x축이 앞쪽으로 향하도록
ax.view_init(elev=60, azim=180)

plt.show()
