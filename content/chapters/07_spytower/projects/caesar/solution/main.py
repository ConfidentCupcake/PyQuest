LETTERS = "abcdefghijklmnopqrstuvwxyz"


def shift_letter(letter: str, shift: int) -> str:
    """Move one character. Everything except a-z and A-Z stays the same."""
    if letter.lower() not in LETTERS:
        return letter
    base = ord("A") if letter.isupper() else ord("a")
    return chr((ord(letter) - base + shift) % 26 + base)


def encrypt(text: str, shift: int) -> str:
    """Move every letter along the alphabet."""
    result = ""
    for letter in text:
        result += shift_letter(letter, shift)
    return result


def decrypt(text: str, shift: int) -> str:
    """Undo encrypt()."""
    return encrypt(text, -shift)


def crack(text: str) -> list:
    """All 25 possible originals."""
    results = []
    for shift in range(1, 26):
        results.append(decrypt(text, shift))
    return results


def main():
    text = input("Text? ")
    shift = int(input("Shift? "))
    print("Encrypted:", encrypt(text, shift))


if __name__ == "__main__":
    main()
