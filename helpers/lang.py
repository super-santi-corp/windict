import json
import locale
import ctypes

default_language = 'eo'

class LanguageManager:
    def __init__(self, lang):
        self.lang_dict = {}
        self.load(lang)

    def load(self, lang):
        """Loads or reloads the language dictionary in-place."""
        try:
            with open('lang/' + lang + '.json', encoding='utf-8') as lang_file:
                self.lang_dict = json.loads(lang_file.read())
        except FileNotFoundError:
            # Fallback to default language if the system language file doesn't exist
            with open('lang/' + default_language + '.json', encoding='utf-8') as lang_file:
                self.lang_dict = json.loads(lang_file.read())

    def get(self, attr):
        return self.lang_dict.get(attr)

# Create the single shared instance
lm = LanguageManager(default_language)

def _get_system_language():
    """Attempts to retrieve the system language code (e.g., 'es', 'eo', 'en')."""
    # Method 1: Windows-specific native API using ctypes
    try:
        buf = ctypes.create_unicode_buffer(85)
        ctypes.windll.kernel32.GetUserDefaultLocaleName(buf, 85)
        locale_name = buf.value  # Returns format like "es-ES" or "eo"
        if locale_name:
            return locale_name.split('-')[0].lower()
    except Exception:
        pass

    # Method 2: Fallback to Python's locale module
    try:
        loc = locale.getlocale()
        if not loc or not loc[0]:
            loc = locale.getdefaultlocale()
        if loc and loc[0]:
            return loc[0].split('_')[0].split('-')[0].lower()
    except Exception:
        pass

    return default_language

def lminit():
    """Detects system language and updates the shared lm instance in-place."""
    language = _get_system_language()
    lm.load(language)