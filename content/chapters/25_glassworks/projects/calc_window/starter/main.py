import tkinter as tk

KEYS = ["789/", "456*", "123-", "C0.+", "="]


def calculate(text):
    ...  # your code: returns the text for the display


class Calculator:
    def __init__(self, window):
        self.display = tk.Label(window, text="0", font=("Arial", 20), anchor="e")
        self.display.grid(row=0, column=0, columnspan=4, sticky="ew")
        self.buttons = {}
        # your code: one button for every key

    def press(self, key):
        ...  # your code


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Calculator")
    Calculator(window)
    window.mainloop()
