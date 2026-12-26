from pq import eq, get, ok, run


def test_encrypt():
    "encrypt() moves letters | encrypt() verschiebt Buchstaben"
    encrypt = get("main", "encrypt")
    eq(encrypt("abc", 3), "def", 'encrypt("abc", 3)')
    eq(encrypt("xyz", 3), "abc", 'encrypt("xyz", 3)')


def test_other():
    "Capitals and other characters | Großbuchstaben und andere Zeichen"
    encrypt = get("main", "encrypt")
    eq(encrypt("Hello, World 7!", 3), "Khoor, Zruog 7!", 'encrypt("Hello, World 7!", 3)')
    eq(encrypt("ZOO", 1), "APP", 'encrypt("ZOO", 1)')


def test_shift():
    "Large and negative shifts | Große und negative Verschiebungen"
    encrypt = get("main", "encrypt")
    eq(encrypt("abc", 29), "def", 'encrypt("abc", 29)')
    eq(encrypt("def", -3), "abc", 'encrypt("def", -3)')
    eq(encrypt("abc", 0), "abc", 'encrypt("abc", 0)')


def test_decrypt():
    "decrypt() brings the text back | decrypt() holt den Text zurück"
    encrypt, decrypt = get("main", "encrypt", "decrypt")
    for shift in (1, 13, 25, 40):
        eq(decrypt(encrypt("Meet me at 9, Zoe!", shift), shift), "Meet me at 9, Zoe!", f"shift {shift}")


def test_main():
    "main() asks and prints | main() fragt und gibt aus"
    ok(
        "khoor" in run(["hello", "3"]).out,
        'For "hello" and 3, main() must print khoor.',
        'Bei "hello" und 3 muss main() khoor ausgeben.',
    )


def stretch_crack():
    "crack() finds all 25 versions | crack() findet alle 25 Versionen"
    encrypt, crack = get("main", "encrypt", "crack")
    found = crack(encrypt("attack at dawn", 11))
    eq(len(found), 25, "len(crack(...))")
    ok(
        "attack at dawn" in found,
        "The original text is not in the list.",
        "Der Originaltext fehlt in der Liste.",
    )
