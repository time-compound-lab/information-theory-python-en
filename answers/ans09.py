"""Answers to the exercises for Chapter 9 (Appendix A)

Run: python3 answers/ans09.py
Runs the code of Chapter 9 (ch09.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch09.py").read_text(encoding="utf-8"))

print(round(1 - h2(0.18), 4))
