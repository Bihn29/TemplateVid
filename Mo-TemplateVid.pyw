"""Start TemplateVid from Windows without a console window."""
import ctypes
import os
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "work" / "templatevid.log"


def main():
    try:
        os.chdir(ROOT)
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
