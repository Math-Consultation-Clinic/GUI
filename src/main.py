import sys
import tkinter as tk
from pages import OysterPage


class GUIterminal:
    """Redirects stdout/stderr to a Tkinter Text widget."""

    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, text):
        self.text_widget.after(0, self._write, text)
        return len(text)

    def _write(self, text):
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.insert(tk.END, text)
        self.text_widget.see(tk.END)
        self.text_widget.config(state=tk.DISABLED)

    def flush(self):
        pass


if __name__ == '__main__':
    root = tk.Tk()

    frame = OysterPage()
    frame.grid(row=0, column=0, sticky='NSEW')

    terminal_frame = tk.Frame(root, bg='black', height=150)
    terminal_frame.grid(row=1, column=0, sticky='NSEW')
    terminal_frame.grid_propagate(False)

    terminal_text = tk.Text(
        terminal_frame,
        height=8,
        bg='black',
        fg='white',
        font=('Courier', 9),
        state=tk.DISABLED,
        wrap=tk.WORD,
    )
    terminal_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

    gui_terminal = GUIterminal(terminal_text)
    sys.stdout = gui_terminal
    sys.stderr = gui_terminal

    root.rowconfigure(0, weight=1)
    root.rowconfigure(1, weight=0)
    root.columnconfigure(0, weight=1)
    root.mainloop()