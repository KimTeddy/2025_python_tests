import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation

x = np.arange(21)
values = np.zeros(21)

fig, ax = plt.subplots()
bars = ax.bar(x, values, color="skyblue", edgecolor="black")

ax.set_ylim(0, 100)
ax.set_xlabel("Index")
ax.set_ylabel("Value")

# 업데이트 함수
def update(frame):
    new_values = np.random.randint(0, 100, size=21)  # 센서값 대신 랜덤
    for bar, val in zip(bars, new_values):
        bar.set_height(val)
    return bars

ani = FuncAnimation(fig, update, interval=100)  # 100ms마다 실행
plt.show()
