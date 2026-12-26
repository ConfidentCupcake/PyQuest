import json

import parts
from machine import CoffeeMachine

machine = CoffeeMachine()
ORDERS = [("espresso", 200), ("latte", 300), ("cappuccino", 100), ("cappuccino", 300), ("latte", 250),
          ("espresso", 150), ("latte", 500)]
for drink, paid in ORDERS:
    event = {"drink": drink, "paid": paid}
    try:
        event["change"] = machine.order(drink, paid)
    except (parts.OutOfStock, parts.NotEnoughMoney) as problem:
        event["error"] = type(problem).__name__
    print(f"\n@@PQ{json.dumps(event)}", flush=True)
