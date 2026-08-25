import numpy as np
import matplotlib.pyplot as plt

# 중력 상수
mu = 398600.0
dt = 10.0
steps = 100

# 초기 상태: [x, y, vx, vy]
x_true = np.array([7000.0, 0.0, 0.0, 7.5])
x_est = np.array([6990.0, 10.0, 0.2, 7.3])
P = np.eye(4) * 10.0
Q = np.eye(4) * 0.01
R = np.diag([1.0**2, np.deg2rad(0.1)**2])  # 거리 1km, 각도 0.1도

# 궤도 및 측정 모델
def f(x):
    r = np.sqrt(x[0]**2 + x[1]**2)
    ax = -mu * x[0] / r**3
    ay = -mu * x[1] / r**3
    return np.array([x[0] + x[2]*dt, x[1] + x[3]*dt, x[2] + ax*dt, x[3] + ay*dt])

def F_jacobian(x):
    r2 = x[0]**2 + x[1]**2
    r = np.sqrt(r2)
    ax_x = mu * (3 * x[0]**2 / r2**2.5 - 1 / r2**1.5)
    ax_y = 3 * mu * x[0] * x[1] / r2**2.5
    ay_x = ax_y
    ay_y = mu * (3 * x[1]**2 / r2**2.5 - 1 / r2**1.5)
    return np.array([
        [1, 0, dt, 0],
        [0, 1, 0, dt],
        [ax_x*dt, ax_y*dt, 1, 0],
        [ay_x*dt, ay_y*dt, 0, 1]
    ])

def h(x):
    r = np.sqrt(x[0]**2 + x[1]**2)
    theta = np.arctan2(x[1], x[0])
    return np.array([r, theta])

def H_jacobian(x):
    r2 = x[0]**2 + x[1]**2
    r = np.sqrt(r2)
    return np.array([
        [x[0]/r, x[1]/r, 0, 0],
        [-x[1]/r2, x[0]/r2, 0, 0]
    ])

# EKF 시뮬레이션
true_path, est_path, meas_path = [], [], []
for _ in range(steps):
    x_true = f(x_true)
    z = h(x_true) + np.random.multivariate_normal([0, 0], R)

    x_pred = f(x_est)
    Fk = F_jacobian(x_est)
    P_pred = Fk @ P @ Fk.T + Q

    Hk = H_jacobian(x_pred)
    y = z - h(x_pred)
    y[1] = (y[1] + np.pi) % (2*np.pi) - np.pi
    S = Hk @ P_pred @ Hk.T + R
    K = P_pred @ Hk.T @ np.linalg.inv(S)
    x_est = x_pred + K @ y
    P = (np.eye(4) - K @ Hk) @ P_pred

    true_path.append(x_true[:2])
    est_path.append(x_est[:2])
    rx, ry = z[0] * np.cos(z[1]), z[0] * np.sin(z[1])
    meas_path.append([rx, ry])

# 시각화
true_path = np.array(true_path)
est_path = np.array(est_path)
meas_path = np.array(meas_path)

plt.figure(figsize=(8, 8))
plt.plot(true_path[:, 0], true_path[:, 1], label='True Orbit')
plt.plot(est_path[:, 0], est_path[:, 1], '--', label='EKF Estimated')
plt.scatter(meas_path[:, 0], meas_path[:, 1], s=10, label='Measured (r,θ)')
earth = plt.Circle((0, 0), 6371.0, color='gray', alpha=0.3, label='Earth')
plt.gca().add_artist(earth)
plt.axis('equal')
plt.title('EKF Orbit Estimation with Earth')
plt.xlabel('X (km)')
plt.ylabel('Y (km)')
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()