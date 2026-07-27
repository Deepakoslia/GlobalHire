"""
GlobalHire launcher — run from the project root:

    python app.py

Then open http://127.0.0.1:5000/ in your browser.
"""

import os
import sys
import webbrowser
from threading import Timer

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(ROOT, "backend")

# Make backend imports (config, db) work when launched from project root
sys.path.insert(0, BACKEND)
os.chdir(ROOT)

import importlib.util

spec = importlib.util.spec_from_file_location("GlobalHire_backend", os.path.join(BACKEND, "app.py"))
backend = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backend)

if __name__ == "__main__":
    # Open browser automatically after server starts
    Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5000/")).start()
    print("\n  GlobalHire is starting...")
    print("  Open in browser: http://127.0.0.1:5000/\n")
    backend.app.run(debug=True, use_reloader=False)
