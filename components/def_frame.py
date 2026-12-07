import tkinter as tk
from tkinter import ttk, font as tkfont
import re

from helpers.lang import lm

class DefinitionViewerFrame(ttk.Labelframe):
    def __init__(self, parent, on_link_click):
        super().__init__(parent, text=lm.get("panellabel_defs"), padding=4)

        self.text_widget = tk.Text(self, wrap=tk.WORD, state=tk.DISABLED, padx=8, pady=6)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.text_widget.yview)
        self.text_widget.configure(yscrollcommand=scrollbar.set)

        # Tag configuration
        self.text_widget.tag_configure("db_header", font=("Tahoma", 10, "bold"), foreground="#003399")
        self.text_widget.tag_configure("word_title", font=("Tahoma", 10, "bold"), foreground="#222222")
        self.text_widget.tag_configure("separator", foreground="#888888")
        self.text_widget.tag_configure("muted", font=("Tahoma", 9, "italic"), foreground="#555555")

        base_font = tkfont.Font(font=self.text_widget["font"])
        bold_font = base_font.copy()
        bold_font.config(weight="bold")

        self.text_widget.tag_configure("backslash_bold", font=bold_font)
        self.text_widget.tag_configure("curly_link", underline=True, foreground="#0066cc")
        
        self.text_widget.tag_bind("curly_link", "<Enter>", lambda e: self.text_widget.config(cursor="hand2"))
        self.text_widget.tag_bind("curly_link", "<Leave>", lambda e: self.text_widget.config(cursor=""))
        self.text_widget.tag_bind("curly_link", "<Button-1>", on_link_click)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def insert_parsed_text(self, text):
        r"""Parses bold (\...\) and link ({...}) syntax and inserts it into the text widget."""
        pattern = re.compile(r'(\\[^\\\r\n]+\\)|(\{[^}\r\n]+\})')
        
        last_idx = 0
        for match in pattern.finditer(text):
            start, end = match.span()
            if start > last_idx:
                self.text_widget.insert(tk.END, text[last_idx:start])
            
            matched_str = match.group(0)
            if matched_str.startswith("\\"):
                inner = matched_str[1:-1]
                self.text_widget.insert(tk.END, inner, "backslash_bold")
            elif matched_str.startswith("{"):
                inner = matched_str[1:-1]
                self.text_widget.insert(tk.END, inner, "curly_link")
                
            last_idx = end
            
        if last_idx < len(text):
            self.text_widget.insert(tk.END, text[last_idx:])