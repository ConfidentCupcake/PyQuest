# Data pipeline


def read_lines(path):
    """Yield the lines of a file, one by one."""
    with open(path, encoding="utf-8") as file:
        for line in file:
            yield line


if __name__ == "__main__":
    for line in read_lines("factory.log"):
        print(line, end="")
