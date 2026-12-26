from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
songs = []

PAGE = """
<h1>Songs</h1>
<form method="post" action="/songs"><input name="title"><button>Add</button></form>
<ul>
{% for number, song in ranking %}
  <li>
    {{ song.title }} ({{ song.votes }})
    <form method="post" action="/songs/{{ number }}/vote"><button>Vote</button></form>
  </li>
{% endfor %}
</ul>
"""


@app.route("/")
def home():
    ranking = sorted(enumerate(songs), key=lambda pair: -pair[1]["votes"])
    return render_template_string(PAGE, ranking=ranking)


@app.route("/songs", methods=["POST"])
def add_song():
    title = request.form.get("title", "").strip()
    if not title:
        return "Please type a title.", 400
    if title.lower() in [song["title"].lower() for song in songs]:
        return "This song is already there.", 409
    songs.append({"title": title, "votes": 0})
    return redirect("/")


@app.route("/songs/<int:number>/vote", methods=["POST"])
def vote(number):
    if number >= len(songs):
        return "No such song.", 404
    songs[number]["votes"] += 1
    return redirect("/")


@app.route("/api/songs")
def api_songs():
    return {"songs": songs}


if __name__ == "__main__":
    app.run()
