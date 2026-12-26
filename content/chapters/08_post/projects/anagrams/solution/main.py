def groups(words):
    """Groups of words that have the same letters."""
    found = {}
    for word in words:
        key = "".join(sorted(word.lower()))
        found.setdefault(key, []).append(word)
    return sorted([sorted(group) for group in found.values() if len(group) > 1])
