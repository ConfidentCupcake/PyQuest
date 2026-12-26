"""The game's texts in every language."""

import tomllib

from pyquest import settings


class Texts:
    """Menu texts by key, and the choice between {"en": ..., "de": ...} pairs from the content."""

    def __init__(self, language: str = settings.DEFAULT_LANGUAGE):
        self.tables, self.errors = {}, {}
        for code in settings.LANGUAGES:
            with open(settings.CONTENT_DIR / "i18n" / f"{code}.toml", "rb") as file:
                self.tables[code] = tomllib.load(file)
            self.errors[code] = self.tables[code].pop("errors", {})
        self.language = language

    def t(self, key: str, **values) -> str:
        """The text for key. English is the fallback, then the key itself."""
        text = self.tables[self.language].get(key) or self.tables["en"].get(key) or key
        return text.format(**values) if values else text

    def pick(self, pair) -> str:
        """The current language of a content text. A plain string is the same in every language."""
        if isinstance(pair, dict):
            return pair.get(self.language) or pair.get("en") or ""
        return pair or ""

    def explain_error(self, output: str) -> str | None:
        """A friendly explanation for the last known Python error named in output."""
        for line in reversed(output.splitlines()):
            name = line.split(":")[0].strip().split(".")[-1]
            if name in self.errors["en"]:
                return self.errors[self.language].get(name) or self.errors["en"][name]
        return None
