"""Answers to the exercises for Chapter 1 (Appendix A)

Run: python3 answers/ans01.py
Runs the code of Chapter 1 (ch01.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch01.py").read_text(encoding="utf-8"))

pair = [(a, b) for a in range(6) for b in range(6)]
total = shares([a + b for a, b in pair])
print("the pair ", round(entropy([1/36] * 36), 3))
print("the total", round(entropy(total.values()), 3))


w = [5 if x % 10 == 0 else 1 for x in range(1, 101)]
ps = [x / sum(w) for x in w]
print("with the habit", round(entropy(ps), 3))
print("with no habit ", round(log2(100), 3))
