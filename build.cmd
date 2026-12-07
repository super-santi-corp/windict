python make_logo.py bildo.png
pyinstaller --noconsole --icon=bildo.ico --add-data "lang;lang" --add-data "bildo.png;." --version-file="version_info.txt" main.py