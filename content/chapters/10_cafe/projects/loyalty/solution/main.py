class Card:
    """A stamp card: every tenth coffee is free."""

    def __init__(self, name):
        self.name = name
        self.stamps = 0

    def __str__(self):
        return f"{self.name}: {self.stamps}/9"

    def buy(self, price):
        """The price to pay for this coffee."""
        if price < 0:
            raise ValueError("a price cannot be negative")
        if self.stamps == 9:
            self.stamps = 0
            return 0
        self.stamps += 1
        return price
