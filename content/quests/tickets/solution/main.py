age = int(input())
rides = int(input())
price = rides * 3
if age < 6:
    price = 0
elif age < 18 or age >= 65:
    price = price / 2
if rides >= 10:
    price = max(0, price - 5)
print(price)
