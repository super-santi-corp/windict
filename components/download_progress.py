import tkinter as tk
from tkinter import ttk

from helpers.lang import lm

BAR_LENGTH = 308

class DownloadProgressDialog:
    def __init__(self, parent, server_name):
        self.win = tk.Toplevel(parent)
        self.win.title(lm.get('title_downloading_lists'))
        self.win.geometry("360x200")  # Increased height to fit both text areas
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.grab_set()
        self.win.protocol("WM_DELETE_WINDOW", lambda: None)

        frame = ttk.Frame(self.win, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        # 1. Static explanatory text label (with word wrapping)
        static_instruction = lm.get('instruction_downloading')
        ttk.Label(
            frame, 
            text=static_instruction, 
            wraplength=328, 
            justify=tk.CENTER,
            anchor="center"
        ).pack(anchor=tk.W, pady=(0, 8))

        # 2. Dynamic status text label
        self.status_var = tk.StringVar(
            value=lm.get('connecting_to').format(server_name)
        )
        ttk.Label(
            frame, 
            textvariable=self.status_var,
            justify=tk.CENTER,
            anchor="center"
        ).pack(anchor=tk.W, pady=(0, 10))

        # 3. Progress bar
        self.progress = ttk.Progressbar(frame, mode="indeterminate", length=328)
        self.progress.pack(fill=tk.X)
        self.progress.start(12)

        # Center the dialog over the main window
        self.win.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (self.win.winfo_width() // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (self.win.winfo_height() // 2)
        self.win.geometry("+{}+{}".format(max(0, x), max(0, y)))

    def set_status(self, text):
        self.status_var.set(text)

    def switch_to_determinate(self, max_value):
        self.progress.stop()
        self.progress.config(mode="determinate", maximum=max_value, value=0)

    def switch_to_indeterminate(self):
        self.progress.stop()
        self.progress.config(mode="indeterminate", length=BAR_LENGTH)

    def set_value(self, value):
        self.progress["value"] = value

    def close(self):
        self.progress.stop()
        self.win.destroy()
