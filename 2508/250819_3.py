import matplotlib.pyplot as plt
import numpy as np
import time

plt.ion()  # 인터랙티브 모드 켜기

fig = plt.figure()

# 첫 번째 3D subplot
ax1 = fig.add_subplot(121, projection='3d', proj_type='persp')
X = np.linspace(-5, 5, 50)
Y = np.linspace(-5, 5, 50)
X, Y = np.meshgrid(X, Y)
Z1 = np.sin(np.sqrt(X**2 + Y**2))
ax1.plot_surface(X, Y, Z1, cmap='viridis')
ax1.set_title("Surface 1")

# 두 번째 3D subplot
ax2 = fig.add_subplot(122, projection='3d', proj_type='persp')
Z2 = np.cos(np.sqrt(X**2 + Y**2))
ax2.plot_surface(X, Y, Z2, cmap='plasma')
ax2.set_title("Surface 2")

plt.show()
time.sleep(100)