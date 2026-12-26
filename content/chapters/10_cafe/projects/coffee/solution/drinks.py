from dataclasses import dataclass


@dataclass
class Drink:
    name: str
    price: int      # in cents
    beans: int
    water: int
    milk: int
    sugar: int


MENU = [
    Drink("espresso", 150, 18, 50, 0, 0),
    Drink("latte", 250, 24, 200, 150, 5),
    Drink("cappuccino", 300, 24, 250, 100, 5),
]
