from pq import eq, get


def test_clean():
    "clean() | clean()"
    clean = get("main", "clean")
    eq(clean("A b, C-3!"), "abc3", 'clean("A b, C-3!")')


def test_mirror():
    "is_mirror() | is_mirror()"
    is_mirror = get("main", "is_mirror")
    eq(is_mirror("Was it a car or a cat I saw?"), True, "is_mirror(Was it a car ...)")
    eq(is_mirror("Spy"), False, 'is_mirror("Spy")')


def test_longest():
    "longest_mirror() | longest_mirror()"
    longest = get("main", "longest_mirror")
    eq(longest("Otto", "secret message", "level!!"), "level!!", "longest_mirror(...)")
    eq(longest("no", "ab"), "", 'longest_mirror("no", "ab")')
