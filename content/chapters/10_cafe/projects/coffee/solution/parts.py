FULL = {"beans": 100, "water": 1000, "milk": 500, "sugar": 30}


class OutOfStock(Exception):
    """An ingredient is used up."""


class NotEnoughMoney(Exception):
    """The coins are not enough for this drink."""


class Stock:
    """The ingredients inside the machine."""

    def __init__(self):
        self.amounts = {}
        self.refill()

    def refill(self):
        self.amounts = FULL.copy()

    def missing(self, drink):
        """The names of all ingredients that are not enough for a drink."""
        return [name for name, amount in self.amounts.items() if getattr(drink, name) > amount]

    def use(self, drink):
        """Take the ingredients for a drink, or raise OutOfStock and take nothing."""
        missing = self.missing(drink)
        if missing:
            raise OutOfStock(", ".join(missing))
        for name in self.amounts:
            self.amounts[name] -= getattr(drink, name)
