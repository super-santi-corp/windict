import tkinter as tk
from tkinter import ttk, messagebox

import helpers.configdb as configdb
from helpers.lang import lm


class ServerManagerWindow:
    def __init__(self, parent, servers, on_save_callback):
        self.win = tk.Toplevel(parent)
        self.win.title(lm.get('title_server_manager'))
        self.win.geometry("540x340")
        self.win.minsize(460, 280)
        self.win.transient(parent)
        self.win.grab_set()

        self.on_save_callback = on_save_callback

        main_frame = ttk.Frame(self.win, padding=12)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. Top Form: Friendly Name (optional), Host, and Port
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.X, pady=(0, 10))
        form_frame.columnconfigure(0, weight=1)
        form_frame.columnconfigure(1, weight=1)

        ttk.Label(form_frame, text=lm.get("label_server_name")).grid(
            row=0, column=0, sticky=tk.W, padx=(0, 8), pady=(0, 2)
        )
        ttk.Label(form_frame, text=lm.get("label_server_address")).grid(
            row=0, column=1, sticky=tk.W, padx=(0, 8), pady=(0, 2)
        )
        ttk.Label(form_frame, text=lm.get("label_server_port")).grid(
            row=0, column=2, sticky=tk.W, pady=(0, 2)
        )

        self.name_var = tk.StringVar()
        self.host_var = tk.StringVar()
        self.port_var = tk.StringVar(value="2628")

        self.name_entry = ttk.Entry(form_frame, textvariable=self.name_var)
        self.name_entry.grid(row=1, column=0, sticky=tk.EW, padx=(0, 8))
        self.name_entry.focus_set()

        self.host_entry = ttk.Entry(form_frame, textvariable=self.host_var)
        self.host_entry.grid(row=1, column=1, sticky=tk.EW, padx=(0, 8))

        self.port_entry = ttk.Entry(form_frame, textvariable=self.port_var, width=8)
        self.port_entry.grid(row=1, column=2, sticky=tk.W)

        for entry in (self.name_entry, self.host_entry, self.port_entry):
            entry.bind("<Return>", lambda _: self.add_row())

        # 2. Middle/Bottom Area: Table on left, vertical buttons on right
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        table_frame = ttk.Frame(content_frame)
        table_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        columns = ("name", "host", "port")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("name", text=lm.get("tablelabel_server_name"), anchor=tk.W)
        self.tree.heading("host", text=lm.get("tablelabel_server_address"), anchor=tk.W)
        self.tree.heading("port", text=lm.get("tablelabel_server_port"), anchor=tk.W)

        self.tree.column("name", width=150, stretch=True)
        self.tree.column("host", width=170, stretch=True)
        self.tree.column("port", width=65, stretch=False)

        scrollbar = ttk.Scrollbar(
            table_frame, orient=tk.VERTICAL, command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Right-hand vertical buttons
        btn_frame = ttk.Frame(content_frame)
        btn_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        ttk.Button(btn_frame, text=lm.get('button_servers_add'), width=12, command=self.add_row).pack(
            side=tk.TOP, pady=(0, 6)
        )
        self.remove_btn = ttk.Button(
            btn_frame,
            text=lm.get('button_servers_remove'),
            width=12,
            command=self.remove_row,
            state=tk.DISABLED,
        )
        self.remove_btn.pack(side=tk.TOP)

        ttk.Button(btn_frame, text=lm.get('button_servers_close'), width=12, command=self.on_close).pack(
            side=tk.BOTTOM
        )

        # Load existing servers into the table
        for srv in servers:
            display_name = srv.get("name") or srv["host"]
            self.tree.insert(
                "", tk.END, values=(display_name, srv["host"], srv["port"])
            )

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Delete>", lambda _: self.remove_row())
        self.win.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_select(self, _):
        state = tk.NORMAL if self.tree.selection() else tk.DISABLED
        self.remove_btn.config(state=state)

    def on_server_selected(self):
        if not self.servers:
            self.status_label.config(text=lm.get("no_servers"))
            return
        idx = self.selected_server_idx.get()
        if idx >= len(self.servers):
            idx = 0
        self.selected_server_idx.set(0)
        configdb.writesprop("selected_server_idx", idx)
        active = self.servers[idx]
        self.status_label.config(
            text=lm.get("selected_server").format(
                active.get("name") or active["host"], active["host"], active["port"]
            )
        )

    def on_servers_updated(self, new_servers):
        self.servers = new_servers
        configdb.writesprop("servers", self.servers)
        if self.selected_server_idx.get() >= len(self.servers):
            self.selected_server_idx.set(0)
        self.rebuild_server_menu()
        self.on_server_selected()

    def add_row(self):
        raw_name = self.name_var.get().strip()
        host = self.host_var.get().strip()
        port_text = self.port_var.get().strip()

        if not host:
            messagebox.showwarning(
                lm.get("missing_hostname_title"),
                lm.get("missing_hostname_message"),
                parent=self.win,
            )
            self.host_entry.focus_set()
            return

        try:
            port = int(port_text)
            if not (1 <= port <= 65535):
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                lm.get("invalid_port_title"),
                lm.get("invalid_port_message"),
                parent=self.win,
            )
            self.port_entry.focus_set()
            return

        # Fall back to hostname if display name is empty
        display_name = raw_name if raw_name else host

        new_id = self.tree.insert("", tk.END, values=(display_name, host, port))
        self.tree.selection_set(new_id)
        self.tree.see(new_id)

        self.name_var.set("")
        self.host_var.set("")
        self.port_var.set("2628")
        self.name_entry.focus_set()

    def remove_row(self):
        selected = self.tree.selection()
        if not selected:
            return
        for item_id in selected:
            self.tree.delete(item_id)
        self.remove_btn.config(state=tk.DISABLED)

    def on_close(self):
        updated_servers = []
        for item_id in self.tree.get_children():
            name, host, port = self.tree.item(item_id, "values")
            updated_servers.append({"name": name, "host": host, "port": int(port)})
        self.on_save_callback(updated_servers)
        self.win.destroy()
