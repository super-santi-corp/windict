import ctypes
import sys
import tkinter as tk
from tkinter import messagebox

from components.main_window import MainWindow
import helpers.configdb as configdb
from helpers.error_info import error_info
import helpers.logger as logger
from helpers.lang import lm, lminit

logger.init()

try:
	ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Windows 8.1+
except Exception as e:
	logger.warning("SetProcessDpiAwareness error: " + error_info(e))
	try:
		ctypes.windll.user32.SetProcessDPIAware()  # Windows Vista/7
	except Exception as e:
		logger.warning("SetProcessDPIAware error: " + error_info(e))


def on_fatal_error(e):
	message = error_info(e)
	err_root = tk.Tk()
	err_root.withdraw()
	messagebox.showerror(
		lm.get("init_error_title"), lm.get("init_error_message") + str(e)
	)
	err_root.destroy()
	logger.error(message)
	logger.error("Closing down due to fatal error!")
	logger.close()
	sys.exit(1)

# Init space
try:
	logger.info("Initializing config...")
	configdb.init()
	logger.success("Config init OK.")
	logger.info("Initializing language manager...")
	lminit()
	logger.success("Language Manager init OK.")

except Exception as e:
	on_fatal_error(e)

if __name__ == "__main__":
	root = tk.Tk()
	app = MainWindow(root)
	root.mainloop()
