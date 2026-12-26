class App:
    def __init__(self):
        self.routes = []

    def route(self, rule, methods=("GET",)):
        def remember(function):
            self.routes.append((rule, methods, function))
            self.routes.sort(key=lambda route: route[0].count("<"))
            return function

        return remember

    @staticmethod
    def match(rule, path):
        """The values of the gaps, or None when the address does not belong to the rule."""
        wanted, given = rule.split("/"), path.split("/")
        if len(wanted) != len(given):
            return None
        values = {}
        for want, have in zip(wanted, given):
            if want.startswith("<int:"):
                if not have.isdigit():
                    return None
                values[want[5:-1]] = int(have)
            elif want.startswith("<"):
                if not have:
                    return None
                values[want[1:-1]] = have
            elif want != have:
                return None
        return values

    def handle(self, method, path):
        status, text = 404, "Not Found"
        for rule, methods, function in self.routes:
            values = self.match(rule, path)
            if values is None:
                continue
            if method not in methods:
                status, text = 405, "Method Not Allowed"
                continue
            result = function(**values)
            if isinstance(result, tuple):
                return result[1], result[0]
            return 200, result
        return status, text


app = App()


@app.route("/")
def home():
    return "Welcome"


@app.route("/hello/<name>")
def hello(name):
    return f"Hello {name}"


if __name__ == "__main__":
    print(app.handle("GET", "/"))
    print(app.handle("GET", "/hello/mia"))
