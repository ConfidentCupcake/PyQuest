def receipt(d):
    # d is the data
    x = d.split("\n")
    o = ""
    t = 0
    for l in x:
        if l != "":
            p = l.split(",")
            n = p[0].strip()
            a = int(p[1])
            b = float(p[2])
            if a > 0:
                if n == "tea":
                    c = a * b
                    if a >= 10:
                        c = c - c * 0.1
                    o = o + n + " " + str(a) + " x " + "%.2f" % b + " = " + "%.2f" % c + "\n"
                    t = t + c
                if n == "cake":
                    c = a * b
                    if a >= 5:
                        c = c - c * 0.2
                    o = o + n + " " + str(a) + " x " + "%.2f" % b + " = " + "%.2f" % c + "\n"
                    t = t + c
                if n != "tea" and n != "cake":
                    c = a * b
                    o = o + n + " " + str(a) + " x " + "%.2f" % b + " = " + "%.2f" % c + "\n"
                    t = t + c
    if t == 0:
        return "nothing"
    else:
        o = o + "total " + "%.2f" % t
        return o


print(receipt("tea, 12, 2.50\ncake, 1, 3.20\n\nrope, 2, 7\n"))
