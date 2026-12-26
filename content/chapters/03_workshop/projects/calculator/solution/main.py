first = float(input("First number? "))
operator = input("Operator (+ - * /)? ")
second = float(input("Second number? "))

if operator == "+":
    print("Result:", first + second)
elif operator == "-":
    print("Result:", first - second)
elif operator == "*":
    print("Result:", first * second)
elif operator == "/" and second == 0:
    print("Dividing by zero is not possible.")
elif operator == "/":
    print("Result:", first / second)
else:
    print("This operator is unknown.")
