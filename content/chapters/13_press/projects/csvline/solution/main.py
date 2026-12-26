def split_line(line):
    """The cells of one line of a CSV file."""
    cells, cell, quoted, place = [], "", False, 0
    while place < len(line):
        sign = line[place]
        if sign == '"':
            if quoted and line[place + 1 : place + 2] == '"':
                cell += sign
                place += 1
            else:
                quoted = not quoted
        elif sign == "," and not quoted:
            cells.append(cell)
            cell = ""
        else:
            cell += sign
        place += 1
    if quoted:
        raise ValueError("a quote is never closed")
    return cells + [cell]
