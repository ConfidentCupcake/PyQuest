def average(values):
    return sum(values) / len(values)


def bright(sky):
    known = {}
    for star, values in sky.items():
        if values:
            known[star] = values
    if not known:
        return []
    everything = []
    for values in known.values():
        everything += values
    limit = average(everything)

    def light(star):
        return average(known[star])

    return sorted([star for star in known if light(star) > limit], key=light, reverse=True)
