from drinks import MENU
from parts import NotEnoughMoney, OutOfStock, Stock


class CoffeeMachine:
    """Sells drinks from the menu as long as the stock lasts."""

    def __init__(self):
        self.stock = Stock()
        self.money = 0

    def find(self, name):
        for drink in MENU:
            if drink.name == name:
                return drink
        raise ValueError(f"There is no {name} on the menu.")

    def order(self, name, cents):
        """Sell a drink and return the change in cents."""
        drink = self.find(name)
        if cents < drink.price:
            raise NotEnoughMoney(f"{drink.name} costs {drink.price} cents.")
        self.stock.use(drink)
        self.money += drink.price
        return cents - drink.price

    def report(self):
        report = self.stock.amounts.copy()
        report["money"] = self.money
        return report

    def refill(self):
        self.stock.refill()


if __name__ == "__main__":
    machine = CoffeeMachine()
    for name, cents in [("latte", 300), ("espresso", 100), ("espresso", 150)]:
        try:
            print(name, "- change:", machine.order(name, cents))
        except (NotEnoughMoney, OutOfStock) as problem:
            print(name, "-", problem)
    print(machine.report())
