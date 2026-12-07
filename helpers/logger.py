import os
from datetime import datetime

from helpers.filepaths import program_home

log_filename = "windict.log"
log_path = os.path.join(program_home, log_filename)
log_file = None

def now_isoformat():
	return datetime.now().isoformat()

def init():
	global log_file
	log_file = open(log_path, 'a')
	log_file.write('\n')
	log_file.write('Logging started on ' + now_isoformat() + '\n')
	log_file.flush()


def success(message):
	try:
		log_file.write("[" + now_isoformat() + "] [+] " + message + "\n")
		log_file.flush()
	except Exception: pass

def info(message):
	try:
		log_file.write("[" + now_isoformat() + "] [i] " + message + "\n")
		log_file.flush()
	except Exception: pass

def warning(message):
	try:
		log_file.write("[" + now_isoformat() + "] [!] " + message + "\n")
		log_file.flush()
	except Exception: pass

def error(message):
	try:
		log_file.write("[" + now_isoformat() + "] [-] " + message + "\n")
		log_file.flush()
	except Exception: pass

def log(message): info(message)

def close():
	log_file.close()