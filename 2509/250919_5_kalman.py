import numpy as np
import matplotlib.pyplot as plt

# 시스템 설정
dt = 1.0
A = np.array([[1, dt], [0, 1]])  # 상태 전이 행렬
B = np.array([[0.5 * dt**2], [dt]])  # 입력 행렬
H = np.array([[1, 0]])  # 관측 행렬

# 튜닝 가능한 파라미터 (Q, R)
Q = np.array([[0.01, 0], [0, 0.01]])  # 프로세스 잡음
R = np.array([[0.1]])  # 측정 잡음

# 초기 상태
x_est = np.array([[0], [0]])
P = np.eye(2) * 10

# 실제 상태
x_true = np.array([[0], [1]])
u = np.array([[0.1]])

# 로그 저장
estimates, measurements, truths = [], [], []

for _ in range(50):
    # 실제 시스템 진행
    x_true = A @ x_true + B @ u
    z = H @ x_true + np.random.normal(0, np.sqrt(R[0,0]), (1,1))

    # 예측
    x_pred = A @ x_est + B @ u
    P_pred = A @ P @ A.T + Q

    # 갱신
    y = z - H @ x_pred
    S = H @ P_pred @ H.T + R
    K = P_pred @ H.T @ np.linalg.inv(S)
    x_est = x_pred + K @ y
    P = (np.eye(2) - K @ H) @ P_pred

    # 저장
    estimates.append(x_est[0,0])
    measurements.append(z[0,0])
    truths.append(x_true[0,0])

e = np.array(estimates, dtype=np.float64)
m = np.array(measurements, dtype=np.float64)
t = np.array(truths, dtype=np.float64)
print(f"{e}, \n{m}, \n{t}")

# --- 시각화 ---
plt.figure(figsize=(8, 4.5))
plt.plot(t, label="True position")
plt.plot(m, label="Measurement (z)")
plt.plot(e, label="KF Estimate")
plt.title("Kalman Filter Position Tracking")
plt.xlabel("Step")
plt.ylabel("Position")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()