class App:
    def __init__(self):
        self.routes = []

    def route(self, rule, methods=("GET",)):
        ...  # your code

    def handle(self, method, path):
        return 404, "Not Found"


app = App()


# take the hash signs away as soon as route() works
# @app.route("/")
# def home():
#     return "Welcome"


if __name__ == "__main__":
    print(app.handle("GET", "/"))
