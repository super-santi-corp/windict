import os

appdata_dir = os.getenv("APPDATA") or os.path.expanduser("~")
program_home = os.path.join(appdata_dir, 'windict')

if not os.path.exists(program_home):
	os.makedirs(program_home)
