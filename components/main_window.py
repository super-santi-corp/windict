import threading
import tkinter as tk
from tkinter import messagebox, ttk

from components.about_window import AboutWindow
import helpers.configdb as configdb
from helpers.dict import DictConnection
from components.download_progress import DownloadProgressDialog
from helpers.error_info import error_info
import helpers.logger as logger
from helpers.lang import lm
from components.server_manager import ServerManagerWindow

# Import modular UI components
from components.search_frame import SearchBarFrame
from components.match_frame import MatchListFrame
from components.def_frame import DefinitionViewerFrame

VERSION = '1.0.0.0'

class MainWindow:
	def __init__(self, root):
		self.root = root
		self.root.title(lm.get("program_title").format(VERSION))
		self.root.geometry("760x700")
		self.root.minsize(600, 400)
		self.root.protocol("WM_DELETE_WINDOW", self.on_close)

		self.logo_img = tk.PhotoImage(file='bildo.png')
		self.root.iconphoto(False, self.logo_img)

		# Load servers and saved selection from configdb
		self.servers = configdb.readprop("servers", [])
		saved_idx = configdb.readprop("selected_server_idx", 0)
		self.selected_server_idx = tk.IntVar(value=saved_idx)

		# Internal mappings for combobox values to DICT codes
		self.db_label_to_code = {}
		self.strat_label_to_code = {}
		self.is_searching = False

		self._build_menu()
		self._build_ui()
		self.rebuild_server_menu()
		self.on_server_selected()

	def _build_menu(self):
		menubar = tk.Menu(self.root)
		self.options_menu = tk.Menu(menubar, tearoff=0)
		self.server_menu = tk.Menu(menubar, tearoff=0)
		self.help_menu = tk.Menu(menubar, tearoff=0)

		menubar.add_cascade(label=lm.get("menubar_options"), menu=self.options_menu)
		menubar.add_cascade(label=lm.get("menubar_server"), menu=self.server_menu)
		menubar.add_cascade(label=lm.get("menubar_help"), menu=self.help_menu)

		self.options_menu.add_command(
			label=lm.get("opt_manage_servers"), command=self.open_servers_window
		)
		self.options_menu.add_separator()
		self.options_menu.add_command(label=lm.get("opt_exit"), command=self.on_close)

		self.help_menu.add_command(
					label=lm.get("opt_about"), command=self.open_about_window
				)

		self.root.config(menu=menubar)

	def _build_ui(self):
		main_frame = ttk.Frame(self.root, padding=10)
		main_frame.pack(fill=tk.BOTH, expand=True)

		# 1. Top Search Bar Component
		self.search_bar = SearchBarFrame(main_frame, self.run_define, self.run_match)
		self.search_bar.pack(fill=tk.X, pady=(0, 8))
		self.search_bar.query_entry.focus_set()

		# 2. Paned Window: Match List (Left) + Definition Viewer (Right)
		paned = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
		paned.pack(fill=tk.BOTH, expand=True)

		self.match_panel = MatchListFrame(paned, self.on_match_double_click)
		paned.add(self.match_panel, weight=1)

		self.def_panel = DefinitionViewerFrame(paned, self.on_curly_link_click)
		paned.add(self.def_panel, weight=3)

		# 3. Bottom Status Bar
		ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(fill=tk.X)
		status_bar = ttk.Frame(self.root, padding=(8, 4))
		status_bar.pack(fill=tk.X)

		self.status_label = ttk.Label(status_bar, text=lm.get("state_ready"))
		self.status_label.pack(side=tk.LEFT)

	# --- Properties to bridge modular components with controller logic ---
	@property
	def query_var(self): return self.search_bar.query_var
	@property
	def query_entry(self): return self.search_bar.query_entry
	@property
	def db_var(self): return self.search_bar.db_var
	@property
	def db_combo(self): return self.search_bar.db_combo
	@property
	def strat_var(self): return self.search_bar.strat_var
	@property
	def strat_combo(self): return self.search_bar.strat_combo
	@property
	def define_btn(self): return self.search_bar.define_btn
	@property
	def match_btn(self): return self.search_bar.match_btn
	@property
	def match_list(self): return self.match_panel.listbox
	@property
	def def_text(self): return self.def_panel.text_widget

	def on_close(self):
		logger.info("Closing down by user request.")
		self.root.destroy()
		logger.close()

	def on_curly_link_click(self, event):
		index = self.def_text.index("@{},{}".format(event.x, event.y))
		tag_ranges = self.def_text.tag_ranges("curly_link")
		
		for i in range(0, len(tag_ranges), 2):
			start, end = tag_ranges[i], tag_ranges[i+1]
			if self.def_text.compare(index, ">=", start) and \
				self.def_text.compare(index, "<=", end):
				clicked_word = self.def_text.get(start, end).strip()
				clicked_word = clicked_word.strip(".,;:()[]{}")
				if clicked_word:
					self.query_var.set(clicked_word)
					self.run_define()
				break

	# --- Server Management & Caching ---
	def rebuild_server_menu(self):
		self.server_menu.delete(0, tk.END)
		for idx, srv in enumerate(self.servers):
			display_name = srv.get("name") or srv["host"]
			if display_name != srv["host"]:
				label = "{} ({}:{})".format(display_name, srv["host"], srv["port"])
			else:
				label = "{}:{}".format(srv["host"], srv["port"])

			self.server_menu.add_radiobutton(
				label=label,
				variable=self.selected_server_idx,
				value=idx,
				command=self.on_server_selected,
			)

		if self.servers:
			self.server_menu.add_separator()

		download_state = tk.NORMAL if self.servers else tk.DISABLED
		self.server_menu.add_command(
			label=lm.get("opt_download_lists"),
			command=self.download_dicts,
			state=download_state,
		)

	def on_server_selected(self):
		if not self.servers:
			self.status_label.config(text=lm.get("no_servers"))
			self._populate_combos_for_server(None)
			self.query_entry.config(state=tk.DISABLED)
			self.define_btn.config(state=tk.DISABLED)
			self.match_btn.config(state=tk.DISABLED)
			return

		self.query_entry.config(state=tk.NORMAL)
		self.define_btn.config(state=tk.NORMAL)
		self.match_btn.config(state=tk.NORMAL)

		idx = self.selected_server_idx.get()
		if idx >= len(self.servers) or idx < 0:
			idx = 0
			self.selected_server_idx.set(0)

		configdb.writesprop("selected_server_idx", idx)
		active = self.servers[idx]
		server_key = "{}:{}".format(active["host"], active["port"])

		self.status_label.config(
			text=lm.get("selected_server_noport").format(
				active.get("name") or active["host"], server_key
			)
		)
		self._populate_combos_for_server(server_key)

	def _populate_combos_for_server(self, server_key):
		if not server_key:
			self.db_label_to_code = {}
			self.strat_label_to_code = {}

			self.db_combo["values"] = []
			self.db_var.set("")
			self.db_combo.config(state=tk.DISABLED)

			self.strat_combo["values"] = []
			self.strat_var.set("")
			self.strat_combo.config(state=tk.DISABLED)
			return

		self.db_combo.config(state="readonly")
		self.strat_combo.config(state="readonly")

		default_db = lm.get("dict_first")
		lm_dict_all = lm.get("dict_all")

		self.db_label_to_code = {
			lm_dict_all: "*",
			default_db: "!",
		}
		db_labels = [lm_dict_all, default_db]

		all_dbs = configdb.readprop("databases", {})
		cached_dbs = all_dbs.get(server_key, [])
		for db in cached_dbs:
			label = "{} - {}".format(db["name"], db["description"])
			self.db_label_to_code[label] = db["name"]
			db_labels.append(label)

		self.db_combo["values"] = db_labels
		self.db_var.set(default_db)

		default_strat = lm.get("server_default_strat")
		self.strat_label_to_code = {
			default_strat: ".",
		}
		strat_labels = [default_strat]

		all_strats = configdb.readprop("strategies", {})
		cached_strats = all_strats.get(server_key, [])
		for st in cached_strats:
			label = "{} - {}".format(st["name"], st["description"])
			self.strat_label_to_code[label] = st["name"]
			strat_labels.append(label)

		self.strat_combo["values"] = strat_labels
		self.strat_var.set(default_strat)

	def open_servers_window(self):
		ServerManagerWindow(self.root, self.servers, self.on_servers_updated)
	def open_about_window(self):
		AboutWindow(self.root)

	def on_servers_updated(self, new_servers):
		self.servers = new_servers
		configdb.writesprop("servers", self.servers)
		if self.selected_server_idx.get() >= len(self.servers):
			self.selected_server_idx.set(0)
		self.rebuild_server_menu()
		self.on_server_selected()

	# --- Dictionary & Strategy Downloads (Worker) ---
	def download_dicts(self):
		if not self.servers:
			return

		idx = self.selected_server_idx.get()
		active_srv = self.servers[idx]
		display_name = active_srv.get("name") or active_srv["host"]

		self.server_menu.entryconfig(lm.get("opt_download_lists"), state=tk.DISABLED)
		dialog = DownloadProgressDialog(self.root, display_name)

		worker = threading.Thread(
			target=self._download_dicts_worker, args=(active_srv, display_name, dialog)
		)
		worker.daemon = True
		worker.start()

	def _download_dicts_worker(self, server, display_name, dialog):
		conn = DictConnection()
		try:
			self.root.after(0, dialog.set_status, lm.get("state_connecting"))
			conn.connect(server["host"], server["port"])
			conn.onconnect(
				lambda: self.root.after(0, dialog.set_status, lm.get("state_connected"))
			)

			self.root.after(0, dialog.set_status, lm.get("state_client_cmd"))
			conn.client("windict {}".format(VERSION))

			db_count = 0
			strat_count = 0

			def on_showdb(count):
				nonlocal db_count
				db_count = count
				self.root.after(0, dialog.set_status,
					lm.get("state_downloading_dblist").format(0, count))
				self.root.after(0, dialog.switch_to_determinate, count)
			def on_showstrat(count):
				nonlocal strat_count
				strat_count = count
				self.root.after(0, dialog.set_status,
					lm.get("state_downloading_stratlist").format(0, count))
				self.root.after(0, dialog.switch_to_determinate, count)

			def on_listline_showdb(_):
				self.root.after(0, dialog.set_status,
					lm.get("state_downloading_dblist").format(
					dialog.progress["value"] + 1, db_count))
				self.root.after(0, dialog.set_value, dialog.progress["value"] + 1)
			def on_listline_showstrat(_):
				self.root.after(0, dialog.set_status,
					lm.get("state_downloading_stratlist").format(
					dialog.progress["value"] + 1, strat_count))
				self.root.after(0, dialog.set_value, dialog.progress["value"] + 1)
			conn.onshowdb(on_showdb)
			conn.onlistline(on_listline_showdb)
			dbs = conn.show_databases()
			self.root.after(0, dialog.switch_to_indeterminate)

			conn.onshowstrat(on_showstrat)
			conn.onlistline(on_listline_showstrat)
			strats = conn.show_strategies()
			self.root.after(0, dialog.switch_to_indeterminate)

			databases = dbs.get("databases", [])
			strategies = strats.get("strategies", [])

			try:
				self.root.after(0, dialog.set_status, lm.get("state_disconnecting"))
				conn.quit()
			except Exception:
				pass
			finally:
				self.root.after(0, dialog.set_status, lm.get("state_disconnected"))
				conn.destroy()

			server_key = "{}:{}".format(server["host"], server["port"])
			logger.success(
				"Downloaded {} databases and {} strategies from {}".format(
					len(databases), len(strategies), server_key
				)
			)
			self.root.after(
				0,
				self._on_download_success,
				dialog,
				server_key,
				display_name,
				databases,
				strategies,
			)
		except Exception as e:
			logger.error("Error downloading lists: ")
			logger.error(error_info(e))
			self.root.after(0, self._on_download_error, dialog, str(e))
		finally:
			conn.destroy()

	def _on_download_success(
		self, dialog, server_key, server_name, databases, strategies
	):
		all_dbs = configdb.readprop("databases", {})
		all_dbs[server_key] = databases
		configdb.writesprop("databases", all_dbs)

		all_strats = configdb.readprop("strategies", {})
		all_strats[server_key] = strategies
		configdb.writesprop("strategies", all_strats)

		self._populate_combos_for_server(server_key)
		dialog.close()
		self.server_menu.entryconfig(lm.get("opt_download_lists"), state=tk.NORMAL)
		messagebox.showinfo(
			lm.get("download_complete_title"),
			lm.get("download_complete_message").format(
				len(databases), len(strategies), server_name
			),
		)

	def _on_download_error(self, dialog, error_msg):
		dialog.close()
		self.server_menu.entryconfig(lm.get("opt_download_lists"), state=tk.NORMAL)
		messagebox.showerror(
			lm.get("download_error_title"),
			lm.get("download_error_message").format(error_msg),
		)

	# --- Search & Define Workers ---
	def _set_busy(self, busy, status_msg=None):
		self.is_searching = busy
		state = tk.DISABLED if busy else tk.NORMAL
		self.define_btn.config(state=state)
		self.match_btn.config(state=state)
		if status_msg:
			self.status_label.config(text=status_msg)

	def _set_definition_text(self, blocks):
		self.def_text.config(state=tk.NORMAL)
		self.def_text.delete("1.0", tk.END)
		for text, tag in blocks:
			if tag:
				self.def_text.insert(tk.END, text, tag)
			else:
				self.def_text.insert(tk.END, text)
		self.def_text.config(state=tk.DISABLED)

	def run_define(self):
		if self.is_searching:
			return
		if not self.servers:
			messagebox.showwarning(
				lm.get("no_servers_title"), lm.get("no_servers_message")
			)
			return

		word = self.query_var.get().strip()
		if not word:
			self.query_entry.focus_set()
			return

		db_code = self.db_label_to_code.get(self.db_var.get(), "*")
		server = self.servers[self.selected_server_idx.get()]

		self._set_busy(True, lm.get("state_searching_definitions").format(word))
		worker = threading.Thread(
			target=self._define_worker, args=(server, word, db_code)
		)
		worker.daemon = True
		worker.start()

	def _define_worker(self, server, word, db_code):
		conn = DictConnection()
		try:
			conn.connect(server["host"], server["port"])
			conn.client("windict {}".format(VERSION))
			res = conn.define(word, db_code)
			try:
				conn.quit()
			except Exception:
				pass
			self.root.after(0, self._on_define_done, word, res)
		except Exception as e:
			logger.error("Define error: ")
			logger.error(error_info(e))
			self.root.after(0, self._on_query_error, str(e))
		finally:
			conn.destroy()

	def _on_define_done(self, word, res):
		self._set_busy(False)
		first_line = res.get("first_line", {})
		code = first_line.get("status_code")

		if code == 150:
			defs = res.get("definitions", [])
			self.def_text.config(state=tk.NORMAL)
			self.def_text.delete("1.0", tk.END)
			
			for idx, item in enumerate(defs):
				if idx > 0:
					self.def_text.insert(tk.END, "\n" + ("─" * 60) + "\n\n", "separator")
				db_title = "{} [{}]".format(
					item.get("db_description", ""), item.get("db_name", "")
				)
				self.def_text.insert(tk.END, db_title + "\n", "db_header")
				self.def_panel.insert_parsed_text(item.get("def_text", ""))
				self.def_text.insert(tk.END, "\n")
				
			self.def_text.config(state=tk.DISABLED)
			self.status_label.config(
				text=lm.get("statuslabel_defs_found").format(len(defs), word)
			)
		elif code == 552:
			msg = first_line.get("message", "")
			self._set_definition_text(
				[(lm.get("no_exact_match").format(word) + (("\n\n" + msg) if msg else ""), "muted")]
			)
			self.status_label.config(text=lm.get("no_results").format(word))
		else:
			msg = first_line.get("raw", lm.get("weird_server_reply"))
			self._set_definition_text([(msg, "muted")])
			self.status_label.config(text=msg)

	def run_match(self):
		if self.is_searching:
			return
		if not self.servers:
			messagebox.showwarning(
				lm.get("no_servers_title"), lm.get("no_servers_message")
			)
			return

		word = self.query_var.get().strip()
		if not word:
			self.query_entry.focus_set()
			return

		db_code = self.db_label_to_code.get(self.db_var.get(), "*")
		strat_code = self.strat_label_to_code.get(self.strat_var.get(), ".")
		server = self.servers[self.selected_server_idx.get()]

		self._set_busy(True, lm.get("searching_for_matches").format(word))
		worker = threading.Thread(
			target=self._match_worker, args=(server, word, db_code, strat_code)
		)
		worker.daemon = True
		worker.start()

	def _match_worker(self, server, word, db_code, strat_code):
		conn = DictConnection()
		try:
			conn.connect(server["host"], server["port"])
			conn.client("windict {}".format(VERSION))
			res = conn.match(word, db_code, strat_code)
			try:
				conn.quit()
			except Exception:
				pass
			self.root.after(0, self._on_match_done, word, res)
		except Exception as e:
			logger.error("Match error: ")
			logger.error(error_info(e))
			self.root.after(0, self._on_query_error, str(e))
		finally:
			conn.destroy()

	def _on_match_done(self, word, res):
		self._set_busy(False)
		self.match_list.delete(0, tk.END)
		first_line = res.get("first_line", {})
		code = first_line.get("status_code")

		if code == 152:
			matches = res.get("matches", [])
			seen = set()
			unique_words = []
			for m in matches:
				w = m.get("word", "")
				if w and w not in seen:
					seen.add(w)
					unique_words.append(w)
					self.match_list.insert(tk.END, w)

			self.status_label.config(
				text=lm.get("statuslabel_matches_found").format(len(unique_words), word)
			)
		elif code == 552:
			self.status_label.config(text=lm.get("no_matches").format(word))
		else:
			self.status_label.config(text=first_line.get("raw", lm.get("match_error")))

	def on_match_double_click(self, event):
		selection = self.match_list.curselection()
		if not selection:
			return
		chosen_word = self.match_list.get(selection)
		self.query_var.set(chosen_word)
		self.run_define()

	def _on_query_error(self, error_msg):
		self._set_busy(False, lm.get("connection_error"))
		messagebox.showerror(
			lm.get("network_error_title"),
			lm.get("network_error_message").format(error_msg),
		)