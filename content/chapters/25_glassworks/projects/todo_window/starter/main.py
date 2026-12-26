import json
import tkinter as tk
from pathlib import Path


class TodoApp:
    def __init__(self, window, path):
        self.path = Path(path)
        self.tasks = []
        self.entry = tk.Entry(window, width=30)
        self.entry.pack()
        # your code: add_button, listbox, delete_button, info


if __name__ == "__main__":
    window = tk.Tk()
    window.title("To do")
    TodoApp(window, "todo.json")
    window.mainloop()
