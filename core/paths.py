import os
import sys

# Determine the absolute path to the directory containing the source files or the frozen executable
if getattr(sys, 'frozen', False):
    # When running as compiled executable (PyInstaller)
    BASE_DIR = os.path.dirname(sys.executable)
    
    # If using --onefile, resources are unpacked in sys._MEIPASS. 
    # Since we use --onedir, sys._MEIPASS is usually the same as dirname(sys.executable)
    # But just in case, we will rely on where the script is located.
    if hasattr(sys, '_MEIPASS'):
        ASSETS_DIR = os.path.join(sys._MEIPASS, "ui", "assets")
    else:
        ASSETS_DIR = os.path.join(BASE_DIR, "ui", "assets")
else:
    # When running from raw Python script
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ASSETS_DIR = os.path.join(BASE_DIR, "ui", "assets")

# Use %APPDATA% for all mutable data so standard users can write to the database
# when the app is installed in C:\Program Files
appdata = os.environ.get('APPDATA')
if not appdata:
    appdata = os.path.expanduser('~')

DATA_DIR = os.path.join(appdata, "Almacen Inmaculada", "data")

# Ensure the data directory exists
os.makedirs(DATA_DIR, exist_ok=True)
