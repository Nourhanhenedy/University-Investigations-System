"""One-click launcher for Wadi El-Nile University Student Investigations System."""

from __future__ import annotations

import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.chdir(ROOT)


def _open_browser() -> None:
    time.sleep(1.2)
    try:
        webbrowser.open("http://127.0.0.1:8000")
    except Exception:
        pass


if __name__ == "__main__":
    import uvicorn

    threading.Thread(target=_open_browser, daemon=True).start()
    print("NVU Student Investigations System -> http://127.0.0.1:8000")
    uvicorn.run("api.index:app", host="127.0.0.1", port=8000, reload=False)
