"""Start PyQuest from the project folder:  python main.py"""
from pyquest.app import App
from pyquest.states.title import TitleState


def main() -> None:
    app = App()
    app.run(TitleState(app))


if __name__ == "__main__":
    main()
