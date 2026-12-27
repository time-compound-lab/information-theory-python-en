"""Answers to the exercises for Chapter 4 (Appendix A)

Run: python3 answers/ans04.py
Runs the code of Chapter 4 (ch04.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch04.py").read_text(encoding="utf-8"))

ls = dict(zip("ABCDEF", (2, 2, 3, 3, 3, 4)))
print(*codes(ls).values())
print("spent", spent(ls.values()))


print(two_readings(["10", "0", "11001", "110"]))
