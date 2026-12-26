import tkinter as tk
from pathlib import Path
from tkinter import filedialog


class Notepad:
    def __init__(self, window):
        self.window = window
        self.text = tk.Text(window, width=60, height=20)
        self.text.pack()
        # your code


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Notepad")
    Notepad(window)
    window.mainloop()
