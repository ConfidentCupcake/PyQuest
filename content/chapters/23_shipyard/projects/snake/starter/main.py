class Snake:
    """The rules of Snake, without a window."""

    def __init__(self, width, height):
        self.width, self.height = width, height
        self.body = [(2, 0), (1, 0), (0, 0)]
        self.dead = False
