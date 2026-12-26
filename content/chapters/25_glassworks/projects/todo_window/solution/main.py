import json
import tkinter as tk
from pathlib import Path


class TodoApp:
    def __init__(self, window, path):
        self.path = Path(path)
        self.tasks = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else []
        self.entry = tk.Entry(window, width=30)
        self.entry.pack()
        self.add_button = tk.Button(window, text="Add", command=self.add)
        self.add_button.pack()
        self.listbox = tk.Listbox(window, width=30)
        self.listbox.pack()
        self.done_button = tk.Button(window, text="Done", command=self.done)
        self.done_button.pack()
        self.delete_button = tk.Button(window, text="Delete", command=self.delete)
        self.delete_button.pack()
        self.info = tk.Label(window)
        self.info.pack()
        self.show()

    def show(self):
        self.listbox.delete(0, "end")
        for task in self.tasks:
            self.listbox.insert("end", task)
        self.info["text"] = f"{len(self.tasks)} tasks"

    def changed(self):
        self.path.write_text(json.dumps(self.tasks), encoding="utf-8")
        self.show()

    def add(self):
        text = self.entry.get().strip()
        if text:
            self.tasks.append(text)
            self.entry.delete(0, "end")
            self.changed()

    def delete(self):
        for place in self.listbox.curselection():
            del self.tasks[place]
            self.changed()

    def done(self):
        for place in self.listbox.curselection():
            task = self.tasks[place]
            self.tasks[place] = task[2:] if task.startswith("✓ ") else f"✓ {task}"
            self.changed()


if __name__ == "__main__":
    window = tk.Tk()
    window.title("To do")
    TodoApp(window, "todo.json")
    window.mainloop()
