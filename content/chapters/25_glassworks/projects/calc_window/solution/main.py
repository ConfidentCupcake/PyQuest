import tkinter as tk

KEYS = ["789/", "456*", "123-", "C0.+", "="]
ALLOWED = set("0123456789.+-*/")


def calculate(text):
    if not set(text) <= ALLOWED or "**" in text:
        return "Error"
    try:
        result = eval(text)
    except (SyntaxError, ZeroDivisionError):
        return "Error"
    result = round(result, 10)
    return str(int(result) if result == int(result) else result)


class Calculator:
    def __init__(self, window):
        self.display = tk.Label(window, text="0", font=("Arial", 20), anchor="e")
        self.display.grid(row=0, column=0, columnspan=4, sticky="ew")
        self.buttons = {}
        for row, keys in enumerate(KEYS, 1):
            for column, key in enumerate(keys):
                button = tk.Button(window, text=key, width=4, command=lambda key=key: self.press(key))
                button.grid(row=row, column=column, sticky="ew")
                self.buttons[key] = button
        self.buttons["="].grid(columnspan=4)
        window.bind("<Key>", self.typed)
        window.bind("<Return>", lambda event: self.press("="))
        window.bind("<Escape>", lambda event: self.press("C"))

    def typed(self, event):
        if event.char and event.char in ALLOWED:
            self.press(event.char)

    def press(self, key):
        text = self.display["text"]
        if key == "C":
            text = "0"
        elif key == "=":
            text = calculate(text)
        elif text in ("0", "Error"):
            text = key
        else:
            text += key
        self.display["text"] = text


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Calculator")
    Calculator(window)
    window.mainloop()
