def belt(*steps):
    def run(value):
        values = []
        for step in steps:
            value = step(value)
            values.append(value)
        run.log.append(values)
        return value

    run.log = []
    return run
