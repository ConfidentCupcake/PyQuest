def has_digit(text):
    for char in text:
        if char.isdigit():
            return True
    return False


def strength(password):
    small = password.lower()
    points = 0
    if len(password) >= 10:
        points += 1
    if has_digit(password):
        points += 1
    if password != small and password != password.upper():
        points += 1
    if "password" not in small:
        points += 1
    if points == 4:
        return "strong"
    return "okay" if points == 3 else "weak"
