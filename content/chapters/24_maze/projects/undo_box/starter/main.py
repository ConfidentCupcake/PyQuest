class Editor:
    def __init__(self):
        self.text = ""

    def write(self, more):
        self.text += more

    def undo(self):
        ...  # your code


if __name__ == "__main__":
    editor = Editor()
    editor.write("Hello")
    editor.write(" world")
    editor.undo()
    print(editor.text)
