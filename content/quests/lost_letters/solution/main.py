def rounds(letters):
    found = {}
    for letter in letters:
        name, address = letter.split(",")
        found.setdefault(address.strip(), set()).add(name.strip())
    result = {}
    for address, names in found.items():
        result[address] = sorted(names)
    return result
