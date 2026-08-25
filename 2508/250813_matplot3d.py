import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

# 데이터 생성
t = np.linspace(0, 4*np.pi, 100)
x = np.sin(t)
y = np.cos(t)
z = t

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d', proj_type='persp')  # persp: 원근투영, ortho: 직교투영
ax.view_init(elev=20, azim=30)  # 카메라 위치
ax.dist = 2  # 카메라와 객체 사이 거리 (작을수록 원근 효과 강해짐)
ax.plot(x, y, z, label='3D curve')
ax.legend()

plt.show()

# import matplotlib.pyplot as plt
# from mpl_toolkits.mplot3d import Axes3D
# import numpy as np

# fig = plt.figure()
# ax = fig.add_subplot(111, projection='3d')

# # 데이터 생성 (예시)
# x = np.linspace(-5, 5, 100)
# y = np.linspace(-5, 5, 100)
# X, Y = np.meshgrid(x, y)
# Z = np.sin(np.sqrt(X**2 + Y**2))

# # 3D 표면 플롯
# ax.plot_surface(X, Y, Z, cmap='viridis')

# # 투영 설정 및 초점 거리 조정 (원근법)
# ax.set_proj_type('persp')  # 원근 투영
# #ax.set_proj_params(scale_d=2) # 초점 거리 2 (평평한 효과)

# # 또는
# # ax.set_proj_params(scale_d=0.5) # 초점 거리 0.5 (과장된 원근감)
# # ax.set_pro
# plt.show()