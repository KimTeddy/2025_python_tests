import numpy as np
import matplotlib.pyplot as plt

class SensorPlotter:
    def __init__(self, history_len=100):
        self.history_len = history_len
        self.fig = None
        self.axes = None
        self.lines = []
        self.initialized = False

    # ------------------------------------------------
    # 1) Figure Initialize
    # ------------------------------------------------
    def init_plot(self):
        """3개의 subplot을 만들고 21개의 라인을 생성한다."""
        self.fig, self.axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)
        self.fig.suptitle("21 Sensor Data (Real-time)")

        self.lines = []
        sensor_groups = [(0, 7), (7, 14), (14, 21)]

        x = np.arange(self.history_len)

        for ax, (s, e) in zip(self.axes, sensor_groups):
            group_lines = []
            for i in range(s, e):
                line, = ax.plot(x, np.zeros(self.history_len), label=f"S{i}")
                group_lines.append(line)

            ax.set_ylim(-1, 1)
            ax.legend(loc="upper right")
            self.lines.extend(group_lines)

        plt.tight_layout()
        plt.pause(0.01)
        self.initialized = True

    # ------------------------------------------------
    # 2) Update Function
    # ------------------------------------------------
    def update(self, sensor_values: np.ndarray, t: float):
        """
        sensor_values: numpy array (21,)
        t: float (현재 시간)
        """
        if not self.initialized:
            self.init_plot()

        sensor_values = np.asarray(sensor_values).reshape(21)

        # 21개 라인의 데이터를 업데이트
        for idx, line in enumerate(self.lines):
            y = line.get_ydata()
            y = np.append(y[1:], sensor_values[idx])
            line.set_ydata(y)

        plt.draw()
        plt.pause(0.001)

import numpy as np
import time

plotter = SensorPlotter()

for k in range(300):
    data = 0.5 * np.sin(0.1 * k) + 0.1 * np.random.randn(21)
    plotter.update(data, t=k * 0.01)
    time.sleep(0.05)
