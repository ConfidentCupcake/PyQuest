class Snake:
    """The rules of Snake, without a window."""

    def __init__(self, width, height):
        self.width, self.height = width, height
        self.body = [(2, 0), (1, 0), (0, 0)]
        self.direction = (1, 0)
        self.dead = False

    def turn(self, dx, dy):
        """A new direction, but never straight back."""
        x, y = self.body[0]
        if (x + dx, y + dy) != self.body[1]:
            self.direction = (dx, dy)

    def step(self, food):
        """One move. True if something was eaten."""
        x, y = self.body[0]
        head = (x + self.direction[0], y + self.direction[1])
        eaten = head == food
        if not eaten:
            self.body.pop()
        inside = 0 <= head[0] < self.width and 0 <= head[1] < self.height
        self.dead = not inside or head in self.body
        self.body.insert(0, head)
        return eaten
