class Table:
    def __init__(self):
        self.orders = {}

    def order(self, person, price):
        self.orders[person] = self.share(person) + price

    def total(self):
        return sum(self.orders.values())

    def share(self, person):
        return self.orders.get(person, 0)

    def split(self, count):
        part, rest = divmod(self.total(), count)
        return [part + 1] * rest + [part] * (count - rest)
