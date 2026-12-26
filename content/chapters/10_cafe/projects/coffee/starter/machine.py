# The coffee machine


class CoffeeMachine:
    def order(self, name, cents):
        """Sell a drink and return the change in cents."""
        return cents


if __name__ == "__main__":
    machine = CoffeeMachine()
    print("Change:", machine.order("latte", 300))
