import time
import vispy.app
import vispy.scene

canvas = vispy.scene.SceneCanvas(keys='interactive', show=True)
view = canvas.central_widget.add_view()

last_time = time.time()
frame_count = 0

def update(event):
    global last_time, frame_count
    frame_count += 1
    now = time.time()
    dt = now - last_time
    if dt >= 1.0:  # 1초마다 FPS 갱신
        fps = frame_count / dt
        print(f"FPS: {fps:.2f}")
        last_time = now
        frame_count = 0
    canvas.update()

timer = vispy.app.Timer(interval='auto', connect=update, start=True)
vispy.app.run()
