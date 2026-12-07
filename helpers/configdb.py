import json
import os

import helpers.logger as logger
from helpers.filepaths import program_home

db_filename = "conf.json"

db_path = os.path.join(program_home, db_filename)
config_db = {}

def readdb():
    global config_db
    with open(db_path, encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            config_db = {}
            writedb()
        else:
            config_db = json.loads(content)


def writedb():
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(config_db, f, indent=4, ensure_ascii=False)


def init():
    global config_db
    if not os.path.exists(db_path):
        config_db = {}
        writedb()
    else:
        try:
            readdb()
        except ValueError:
            # Catches both JSONDecodeError (Python 3.5+) and ValueError (Python 3.4)
            # If conf.json is empty or corrupted, reset it cleanly instead of crashing
            logger.warning("[CONFIGDB] Config file empty or corrupted. Regenerating...")
            config_db = {}
            writedb()


def readprop(prop, default=None):
    return config_db.get(prop, default)


def writeprop(prop, value):
    config_db[prop] = value


def writesprop(prop, value):
    writeprop(prop, value)
    writedb()

