import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 10, 100)

fig1, ax1 = plt.subplots()
ax1.plot(x, np.sin(x))
ax1.set_title("Sine Wave")

fig2, ax2 = plt.subplots()
ax2.plot(x, np.cos(x))
ax2.set_title("Cosine Wave")

plt.show()