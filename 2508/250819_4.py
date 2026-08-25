import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# 데이터
t = np.linspace(0, 2*np.pi, 100)
x = np.cos(t)
y = np.sin(t)
z = t / np.pi  # 나선

# Figure/Axes
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

# 아티스트 생성
line, = ax.plot([], [], [], lw=2)
point, = ax.plot([], [], [], 'ro')

# 축 범위
ax.set_xlim(-1.2, 1.2)
ax.set_ylim(-1.2, 1.2)
ax.set_zlim(0, 2.2)

def init():
    line.set_data([], [])
    line.set_3d_properties([])
    point.set_data([], [])
    point.set_3d_properties([])
    return line, point

def update(frame):
    i = frame % len(t)
    # 궤적
    line.set_data(x[:i+1], y[:i+1])
    line.set_3d_properties(z[:i+1])
    # 현재 위치 점 — 반드시 시퀀스로!
    point.set_data([x[i]], [y[i]])
    point.set_3d_properties([z[i]])
    return line, point

ani = FuncAnimation(
    fig, update, frames=range(len(t)),
    init_func=init, interval=5, blit=False, repeat=True
)

plt.show()
