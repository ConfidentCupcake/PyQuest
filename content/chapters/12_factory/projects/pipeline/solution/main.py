from collections import Counter


def read_lines(path):
    """Yield the lines of a file, one by one."""
    with open(path, encoding="utf-8") as file:
        for line in file:
            yield line


def clean(lines):
    """Skip empty lines and remove extra spaces."""
    for line in lines:
        words = line.split()
        if words:
            yield " ".join(words)


def only(lines, level):
    """Let only the lines of one level through."""
    for line in lines:
        if line.split()[2] == level:
            yield line


def count_words(lines):
    """Count the words of all messages."""
    counts = Counter()
    for line in lines:
        counts.update(line.split()[3:])
    return counts


def batches(lines, size=10):
    """Yield the lines in lists of the given size."""
    batch = []
    for line in lines:
        batch.append(line)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


if __name__ == "__main__":
    errors = only(clean(read_lines("factory.log")), "ERROR")
    for word, count in count_words(errors).most_common(5):
        print(f"{word:<8}{count:>3}")
