from collections import deque


class Editor:
    def __init__(self, limit=None):
        self.text = ""
        self.old, self.undone = deque(maxlen=limit), []

    def change(self, text):
        self.old.append(self.text)
        self.undone.clear()
        self.text = text

    def write(self, more):
        self.change(self.text + more)

    def delete(self, count):
        self.change(self.text[: max(0, len(self.text) - count)])

    def undo(self):
        if self.old:
            self.undone.append(self.text)
            self.text = self.old.pop()

    def redo(self):
        if self.undone:
            self.old.append(self.text)
            self.text = self.undone.pop()


if __name__ == "__main__":
    editor = Editor()
    editor.write("Hello")
    editor.write(" world")
    editor.undo()
    print(editor.text)
