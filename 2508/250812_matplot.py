import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # 3D 지원
import numpy as np
import time

# 인터랙티브 모드 켜기
plt.ion()

# 3D figure 생성
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

# 축 범위 설정
ax.set_xlim(-10, 10)
ax.set_ylim(-10, 10)
ax.set_zlim(-10, 10)

# 초기 점 데이터
x, y, z = [0], [0], [0]
scatter = ax.scatter(x, y, z, c='red', s=50)

# 실시간 업데이트 루프
for t in range(1000):
    # 새로운 좌표 생성 (여기선 예시로 sin/cos 곡선)
    new_x = np.sin(t * 0.1) * 5
    new_y = np.cos(t * 0.1) * 5
    new_z = t * 0.1 - 5

    # 점 데이터 갱신
    scatter._offsets3d = ( [new_x], [new_y], [new_z] )

    plt.draw()      # 그리기
    plt.pause(0.001) # 50ms 대기

plt.ioff()
plt.show()