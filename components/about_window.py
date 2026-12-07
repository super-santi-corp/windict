import tkinter as tk
from tkinter import ttk

from helpers.lang import lm

class AboutWindow:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title(lm.get('about_title'))
        self.win.geometry("360x230")  # Increased height to fit the button
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.grab_set()
        self.win.protocol("WM_DELETE_WINDOW", self.close)

        frame = ttk.Frame(self.win, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        # 1. Static explanatory text label (with word wrapping)
        static_instruction = lm.get('about_text')
        ttk.Label(
            frame, 
            text=static_instruction, 
            wraplength=328, 
            justify=tk.CENTER,
            anchor="center"
        ).pack(anchor=tk.W, pady=(0, 16))

        # 2. OK Button
        btn_text = lm.get('button_ok') if lm.get('button_ok') else "[-]"
        ttk.Button(
            frame, 
            text=btn_text, 
            width=10, 
            command=self.close
        ).pack(anchor=tk.CENTER)

        # Center the dialog over the main window
        self.win.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - \
            (self.win.winfo_width() // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - \
            (self.win.winfo_height() // 2)
        self.win.geometry("+{}+{}".format(max(0, x), max(0, y)))

    def close(self):
        self.win.destroy()