from functools import total_ordering


@total_ordering
class Money:
    """An amount of money, exact to the cent."""

    def __init__(self, cents):
        self.cents = cents

    @classmethod
    def from_text(cls, text):
        """Build an amount from a text such as "3.50" or "3,5"."""
        euros, _, cents = text.strip().replace(",", ".").partition(".")
        return cls(int(euros or 0) * 100 + int(cents.ljust(2, "0")))

    def __str__(self):
        sign = "-" if self.cents < 0 else ""
        return f"{sign}{abs(self.cents) // 100}.{abs(self.cents) % 100:02} €"

    def __repr__(self):
        return f"Money({self.cents})"

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.cents == other.cents

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.cents < other.cents

    def __hash__(self):
        return hash(self.cents)

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self.cents + other.cents)

    def __sub__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self.cents - other.cents)

    def split(self, people):
        """Fair shares. The first ones get the cents that are left over."""
        share, rest = divmod(self.cents, people)
        return [Money(share + (n < rest)) for n in range(people)]


if __name__ == "__main__":
    prices = [Money(350), Money.from_text("0.29"), Money.from_text("12")]
    print("Total:", sum(prices, start=Money(0)))
    print("Cheapest:", min(prices))
    print("Shares:", *Money(1000).split(3))
