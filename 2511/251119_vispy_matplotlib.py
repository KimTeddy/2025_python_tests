# ---------------------------
# Backend 설정 (가장 중요!!)
# ---------------------------
import matplotlib
matplotlib.use('QtAgg')  # Matplotlib = Tk GUI backend

from vispy import app, scene
import matplotlib.pyplot as plt
import numpy as np
import time

# --------------------------------
# 1. VisPy: 3D 실시간 렌더링 Window
# --------------------------------
app.use_app('pyqt6')  # VisPy = Qt backend

canvas = scene.SceneCanvas(keys='interactive', show=True, title='VisPy 3D Window')
view = canvas.central_widget.add_view()
view.camera = 'turntable'

# 3D 점 하나를 표시하는 Marker
scatter = scene.visuals.Markers(parent=view.scene)
scatter.set_data(np.array([[0, 0, 0]]), size=15, face_color='red')

# --------------------------------
# 2. Matplotlib: 실시간 2D Plot Window
# --------------------------------
plt.ion()
fig, ax = plt.subplots()
ax.set_xlim(0, 100)
ax.set_ylim(-1, 1)
line, = ax.plot([], [], 'b-')
plt.show(block=False)

# Matplotlib plot 데이터 버퍼
xdata, ydata = [], []

# --------------------------------
# 3. VisPy 업데이트 callback
# --------------------------------
t = 0.0
def update_vispy(event):
    global t

    # 3D 점이 sin 웨이브로 움직임
    y = np.sin(t)
    scatter.set_data(np.array([[0, y, 0]]), size=15, face_color='red')

    t += 0.1

# 30 FPS 타이머 등록
timer = app.Timer(interval=1/30, connect=update_vispy)
timer.start()

# --------------------------------
# 4. Matplotlib 실시간 업데이트
# --------------------------------
def update_matplotlib():
    """Matplotlib 업데이트(Non-blocking)"""
    global xdata, ydata, t

    xdata.append(t)
    ydata.append(np.sin(t))

    # window 범위 넘으면 shift
    if len(xdata) > 100:
        xdata = xdata[-100:]
        ydata = ydata[-100:]

    line.set_data(xdata, ydata)
    fig.canvas.draw()
    fig.canvas.flush_events()

# --------------------------------
# 5. 메인 루프
# --------------------------------
while True:
    update_matplotlib()
    time.sleep(0.03)  # 약 30 FPS
