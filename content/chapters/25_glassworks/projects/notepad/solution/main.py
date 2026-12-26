import tkinter as tk
from pathlib import Path
from tkinter import filedialog


class Notepad:
    def __init__(self, window):
        self.window = window
        self.text = tk.Text(window, width=60, height=20)
        self.text.pack()
        self.saved = ""
        bar = tk.Menu(window)
        menu = tk.Menu(bar, tearoff=False)
        menu.add_command(label="Open", command=self.ask_load)
        menu.add_command(label="Save", command=self.ask_save)
        menu.add_command(label="Quit", command=window.destroy)
        bar.add_cascade(label="File", menu=menu)
        window["menu"] = bar

    @property
    def content(self):
        return self.text.get("1.0", "end-1c")

    @content.setter
    def content(self, value):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", value)

    @property
    def changed(self):
        return self.content != self.saved

    def save(self, path):
        Path(path).write_text(self.content, encoding="utf-8")
        self.saved = self.content

    def load(self, path):
        self.content = Path(path).read_text(encoding="utf-8")
        self.saved = self.content

    def count(self):
        content = self.content
        return len(content.splitlines()), len(content.split()), len(content)

    def replace(self, old, new):
        found = self.content.count(old)
        self.content = self.content.replace(old, new)
        return found

    def ask_load(self):
        path = filedialog.askopenfilename()
        if path:
            self.load(path)

    def ask_save(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            self.save(path)


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Notepad")
    Notepad(window)
    window.mainloop()
