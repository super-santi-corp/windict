import tkinter as tk
from tkinter import ttk
from helpers.lang import lm

class MatchListFrame(ttk.Labelframe):
    def __init__(self, parent, on_double_click):
        super().__init__(parent, text=lm.get("panellabel_matches"), padding=4)
        
        self.listbox = tk.Listbox(self, width=22, exportselection=False)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.listbox.bind("<Double-1>", on_double_click)
        self.listbox.bind("<Return>", on_double_click)