# wordcount: counts the words in a file
from collections import Counter


def count_words(text):
    """How often each word appears."""
    return Counter(text.split())


def main(argv=None):
    print(count_words("one two two"))


if __name__ == "__main__":
    main()
