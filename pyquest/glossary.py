"""The Python glossary: finding words, and the words that belong to a text."""

import re
import tomllib

from pyquest import settings

CODE = re.compile(r"`([^`]+)`")
NAME = re.compile(r"__\w+__|@?\w+|\\n|[-+*/%=!<>]+")


class Glossary:
    """All words of content/glossary.toml, in the order in which the game teaches them."""

    def __init__(self, path=settings.CONTENT_DIR / "glossary.toml"):
        with open(path, "rb") as file:
            data = tomllib.load(file)
        self.words = data["word"]
        self.exact = {}  # a name as it stands in code -> its entry
        for word in self.words:
            for name in self.names(word):
                self.exact.setdefault(name, word)
        self.prose = {}  # a word that is marked in the text of a lesson -> its entry
        for name in data["mark"].split():
            found = self.search(name)
            self.prose[name] = found[0] if found else None

    @staticmethod
    def names(word: dict) -> list[str]:
        """'and / or / not' are three names, 'print()' is print."""
        return [part.removesuffix("()") or part for part in re.split(r"(?<=\S) / (?=\S)", word["term"])]

    def rank(self, word: dict, query: str) -> int | None:
        """How well a word fits: 0 is the best, None means not at all."""
        names = [name.lower() for name in self.names(word)]
        others = word.get("find", "").lower().split()
        if query in names or query == word["term"].lower():
            return 0
        if query in others:
            return 1
        if any(name.startswith(query) for name in names):
            return 2
        if any(name.startswith(query) for name in others):
            return 3
        if len(query) > 1 and any(query in name for name in names + others):
            return 4
        texts = (word["en"], word["de"])
        return 5 if len(query) > 2 and any(query in text.lower() for text in texts) else None

    def search(self, query: str) -> list[dict]:
        """The words that fit, the best first. An empty query gives everything."""
        query = query.strip().lower().removesuffix("()")
        if not query:
            return self.words
        found = [(self.rank(word, query), number) for number, word in enumerate(self.words)]
        return [self.words[number] for rank, number in sorted(f for f in found if f[0] is not None)]

    def look_up(self, piece: str, is_code: bool) -> dict | None:
        """The entry for one word on a page, or None. Used to underline words in lessons."""
        if is_code:
            return self.exact.get(piece.strip("().,:;!?") or piece)
        return self.prose.get(piece.strip("().,:;!?\"'").lower())

    def words_in(self, texts: list[str], code: list[str]) -> list[dict]:
        """The words that appear in these texts and pieces of code, in the order of the glossary."""
        found = []
        for text in texts:
            code = [*code, *CODE.findall(text)]
            found += [self.look_up(piece, False) for piece in CODE.sub(" ", text).split()]
        for text in code:
            found += [self.exact.get(name) for name in NAME.findall(text)]
        return [word for word in self.words if any(word is other for other in found)]
