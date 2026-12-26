"""Counts the words in a text file."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path


def count_words(text, min_length=1):
    """How often each word appears."""
    return Counter(word for word in re.findall(r"\w+", text.lower()) if len(word) >= min_length)


def main(argv=None):
    """Read the arguments, print the most frequent words, and return the exit code."""
    parser = argparse.ArgumentParser(prog="wordcount", description="Counts the words in a text file.")
    parser.add_argument("file", type=Path, help="the text file")
    parser.add_argument("--top", type=int, default=10, help="how many words to show (default: 10)")
    parser.add_argument("--min-length", type=int, default=1, help="ignore shorter words")
    args = parser.parse_args(argv)

    try:
        text = args.file.read_text(encoding="utf-8")
    except OSError as error:
        print(f"wordcount: cannot read {args.file}: {error.strerror}", file=sys.stderr)
        return 1
    counts = count_words(text, args.min_length)
    for word, count in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:args.top]:
        print(f"{count:>5} {word}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
