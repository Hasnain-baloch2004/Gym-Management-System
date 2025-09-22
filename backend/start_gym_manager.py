import os
import subprocess
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).parent.resolve()

# Try to use venv Python, fallback to system Python
PYTHON_EXE = ROOT / "venv" / "Scripts" / "python.exe"
if not PYTHON_EXE.exists():
    PYTHON_EXE = "python"

UVICORN_CMD = [str(PYTHON_EXE), "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", "8000"]

def start_server():
    # Run uvicorn in a new console window
    subprocess.Popen(["start", "cmd", "/k"] + UVICORN_CMD, shell=True)

def open_browser():
    time.sleep(3)  # thoda wait kare taake server start ho
    webbrowser.open("http://127.0.0.1:8000")

if __name__ == "__main__":
    start_server()
    open_browser()
