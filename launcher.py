import sys
import os
from pathlib import Path
from time import perf_counter
from app_logger import record

base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
os.chdir(base)
version = (base / "VERSION").read_text().strip() if (base / "VERSION").exists() else "local"

def observed(name, function):
    start = perf_counter()
    try:
        result = function()
    except Exception as error:
        record(name, "ERROR", (perf_counter()-start)*1000,
               version, type(error).__name__)
        raise
    record(name, "INFO", (perf_counter()-start)*1000, version)
    return result

if "--monitor-test" in sys.argv:
    observed("monitor-test", lambda: 1 / 0)
elif "--monitor-ok" in sys.argv:
    observed("monitor-ok", lambda: 10 / 2)
else:
    import math_exam
    observed("exam-session", math_exam.main)
