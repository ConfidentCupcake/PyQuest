DISCOUNTS = {"tea": (10, 0.1), "cake": (5, 0.2)}  # from this amount on, this share is taken off


def parse(line):
    name, amount, price = line.split(",")
    return name.strip(), int(amount), float(price)


def cost(name, amount, price):
    full = amount * price
    if name in DISCOUNTS:
        needed, share = DISCOUNTS[name]
        if amount >= needed:
            return full - full * share
    return full


def receipt(data):
    lines, total = [], 0
    for name, amount, price in [parse(line) for line in data.split("\n") if line]:
        if amount <= 0:
            continue
        this = cost(name, amount, price)
        lines.append(f"{name} {amount} x {price:.2f} = {this:.2f}")
        total += this
    if total == 0:
        return "nothing"
    return "\n".join([*lines, f"total {total:.2f}"])


print(receipt("tea, 12, 2.50\ncake, 1, 3.20\n\nrope, 2, 7\n"))
