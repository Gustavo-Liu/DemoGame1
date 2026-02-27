class SceneManager:
    def __init__(self):
        self.current = None
        self._next   = None

    def change(self, scene):
        self._next = scene

    def apply_pending(self):
        if self._next is not None:
            self.current = self._next
            self._next   = None
            if hasattr(self.current, "on_enter"):
                self.current.on_enter()
