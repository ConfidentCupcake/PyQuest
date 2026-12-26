import secrets
import string

SYMBOLS = "!#$%&*+?"

amounts = []
for question in ["Letters? ", "Digits? ", "Symbols? "]:
    while True:
        try:
            amounts.append(int(input(question)))
            break
        except ValueError:
            print("Please type a whole number.")

characters = []
for amount, kind in zip(amounts, [string.ascii_letters, string.digits, SYMBOLS]):
    for _ in range(amount):
        characters.append(secrets.choice(kind))

secrets.SystemRandom().shuffle(characters)
print()
print("".join(characters))
