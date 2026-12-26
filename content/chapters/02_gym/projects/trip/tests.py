from pq import ok, run


def check(minutes, km, *wanted):
    out = run([minutes, km]).out
    for want in wanted:
        ride = f"{minutes} min, {km} km"
        ok(want in out, f"{ride}: `{want}` is missing.", f"{ride}: `{want}` fehlt.")


def test_time():
    "Hours and minutes | Stunden und Minuten"
    check("135", "180", "2 h 15 min")
    check("45", "30", "0 h 45 min")
    check("120", "90", "2 h 0 min")


def test_speed():
    "The speed | Die Geschwindigkeit"
    check("135", "180", "80.0 km/h")
    check("90", "100", "66.7 km/h")
