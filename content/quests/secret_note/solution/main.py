def message(path):
    pieces = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            number, _, word = line.strip().partition(":")
            if number.isdigit() and word:
                pieces.append((int(number), word))
    return " ".join([word for _, word in sorted(pieces)])


if __name__ == "__main__":
    print(message("pieces.txt"))
