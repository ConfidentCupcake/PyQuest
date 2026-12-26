from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
songs = []

PAGE = """
<h1>Songs</h1>
"""


@app.route("/")
def home():
    return render_template_string(PAGE, songs=songs)


if __name__ == "__main__":
    app.run()
