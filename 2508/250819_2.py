import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 10, 100)

# 2행 2열짜리 subplot 생성
fig, ax = plt.subplots(2, 2)

ax[0, 0].plot(x, np.sin(x))
ax[0, 0].set_title("sin")

ax[0, 1].plot(x, np.cos(x))
ax[0, 1].set_title("cos")

ax[1, 0].plot(x, np.tan(x))
ax[1, 0].set_title("tan")

ax[1, 1].plot(x, np.exp(-x))
ax[1, 1].set_title("exp(-x)")

plt.tight_layout()
plt.show()
