name = input("Name? ")
age = int(input("Age? "))

greeting = f"Happy birthday {name}! Next year: {age + 1}"
frame = "*" * len(greeting)

print()
print(frame)
print(greeting)
print(frame)
