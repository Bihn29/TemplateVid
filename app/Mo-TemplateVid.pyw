"""Start TemplateVid from Windows without a console window."""
import ctypes
import os
from pathlib import Path
import sys
import traceback

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
LOG = ROOT / "work" / "templatevid.log"


def main():
    try:
        os.chdir(ROOT)
        if str(APP_DIR) not in sys.path:
            sys.path.insert(0, str(APP_DIR))
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("w", encoding="utf-8", buffering=1) as log:
            sys.stdout = sys.stderr = log
            try:
                from library import serve

                serve()
            except Exception:
                traceback.print_exc(file=log)
                raise
    except Exception:
        ctypes.windll.user32.MessageBoxW(
            None, f"Khong the khoi dong TemplateVid. Nhat ky: {LOG}", "TemplateVid", 0x10
        )


if __name__ == "__main__":
    main()
