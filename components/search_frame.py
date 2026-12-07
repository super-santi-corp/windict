import tkinter as tk
from tkinter import ttk
from helpers.lang import lm

class SearchBarFrame(ttk.Frame):
    def __init__(self, parent, on_define, on_match):
        super().__init__(parent)
        self.columnconfigure(1, weight=1)

        # 1. Search Query Row
        ttk.Label(self, text=lm.get("label_word")).grid(
            row=0, column=0, sticky=tk.W, padx=(0, 6), pady=(0, 6)
        )
        self.query_var = tk.StringVar()
        self.query_entry = ttk.Entry(self, textvariable=self.query_var)
        self.query_entry.grid(row=0, column=1, sticky=tk.EW, padx=(0, 6), pady=(0, 6))
        self.query_entry.bind("<Return>", lambda _: on_define())

        self.define_btn = ttk.Button(
            self, text=lm.get("button_define"), width=11, command=on_define
        )
        self.define_btn.grid(row=0, column=2, padx=(0, 4), pady=(0, 6))

        self.match_btn = ttk.Button(
            self, text=lm.get("button_match"), width=13, command=on_match
        )
        self.match_btn.grid(row=0, column=3, pady=(0, 6))

        # 2. Filters Row (Dictionary and Strategy)
        filters_frame = ttk.Frame(self)
        filters_frame.grid(row=1, column=0, columnspan=4, sticky=tk.EW)
        filters_frame.columnconfigure(1, weight=2)
        filters_frame.columnconfigure(3, weight=1)

        ttk.Label(filters_frame, text=lm.get("label_db")).grid(
            row=0, column=0, sticky=tk.W, padx=(0, 6)
        )
        self.db_var = tk.StringVar()
        self.db_combo = ttk.Combobox(filters_frame, textvariable=self.db_var, state="readonly")
        self.db_combo.grid(row=0, column=1, sticky=tk.EW, padx=(0, 12))

        ttk.Label(filters_frame, text=lm.get("label_strat")).grid(
            row=0, column=2, sticky=tk.W, padx=(0, 6)
        )
        self.strat_var = tk.StringVar()
        self.strat_combo = ttk.Combobox(filters_frame, textvariable=self.strat_var, state="readonly")
        self.strat_combo.grid(row=0, column=3, sticky=tk.EW)