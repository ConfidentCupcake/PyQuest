def clean(text: str) -> str:
    """Only letters and digits, all small."""
    result = ""
    for sign in text.lower():
        if sign.isalnum():
            result += sign
    return result


def is_mirror(text: str) -> bool:
    """Does the text read the same backwards?"""
    letters = clean(text)
    return letters == letters[::-1]


def longest_mirror(*texts: str) -> str:
    """The longest mirror text."""
    best = ""
    for text in texts:
        if is_mirror(text) and len(text) > len(best):
            best = text
    return best
