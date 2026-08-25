from vispy import app, scene

class MyCanvas(scene.SceneCanvas):
    def __init__(self):
        super().__init__(keys='interactive', show=True)
        self.unfreeze()

        # 기본 scene setup
        self.view = self.central_widget.add_view()
        self.text = scene.Text('Press any key', color='white', parent=self.view.scene, pos=(100, 30))
        self.freeze()

    def on_key_press(self, event):
        print(f"Key pressed: {event.key.name}")
        self.text.text = f"Pressed: {event.key.name}"

    def on_key_release(self, event):
        print(f"Key released: {event.key.name}")
        self.text.text = f"Released: {event.key.name}"

if __name__ == '__main__':
    canvas = MyCanvas()
    app.run()
