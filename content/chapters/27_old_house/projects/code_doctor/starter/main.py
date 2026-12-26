import ast
from pathlib import Path


def outline(source):
    ...  # your code


if __name__ == "__main__":
    source = Path("patient.py").read_text(encoding="utf-8")
    print(outline(source))
