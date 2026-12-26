from random import randint

rolls1 = []
rolls1.append(randint(1, 6))
rolls1.append(randint(1, 6))
rolls1.append(randint(1, 6))
total1 = rolls1[0] + rolls1[1] + rolls1[2]

rolls2 = []
rolls2.append(randint(1, 6))
rolls2.append(randint(1, 6))
rolls2.append(randint(1, 6))
total2 = rolls2[0] + rolls2[1] + rolls2[2]

print(f"Player 1: {rolls1} = {total1}")
print(f"Player 2: {rolls2} = {total2}")

triple1 = rolls1[0] == rolls1[1] == rolls1[2]
triple2 = rolls2[0] == rolls2[1] == rolls2[2]

if triple1 and not triple2:
    print("Winner: Player 1")
elif triple2 and not triple1:
    print("Winner: Player 2")
elif total1 > total2:
    print("Winner: Player 1")
elif total2 > total1:
    print("Winner: Player 2")
else:
    print("Draw")
