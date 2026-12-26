import argparse
import sys
from pathlib import Path


def find(word, text, ignore_case):
    """The numbers and lines that contain the word."""
    if ignore_case:
        word = word.lower()
    lines = enumerate(text.splitlines(), 1)
    return [(n, line) for n, line in lines if word in (line.lower() if ignore_case else line)]


def main():
    parser = argparse.ArgumentParser(description="Find a word in a file.")
    parser.add_argument("word")
    parser.add_argument("file")
    parser.add_argument("-i", "--ignore-case", action="store_true")
    parser.add_argument("--count", action="store_true")
    args = parser.parse_args()
    found = find(args.word, Path(args.file).read_text(encoding="utf-8"), args.ignore_case)
    if args.count:
        print(len(found))
    else:
        for number, line in found:
            print(f"{number}: {line}")
    sys.exit(0 if found else 1)


if __name__ == "__main__":
    main()
