things = []
while True:
    thing = input()
    if thing == "":
        break
    if thing not in things:
        things.append(thing)
things.sort()
for thing in things:
    print("- " + thing)
