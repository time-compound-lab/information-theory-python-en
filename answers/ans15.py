"""Answers to the exercises for Chapter 15 (Appendix A)

Run: python3 answers/ans15.py
Runs the code of Chapter 15 (ch15.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch15.py").read_text(encoding="utf-8"))

P = 0.08
alarms = []
for i, word in enumerate(send(z)):
    _, ok = receive(channel(word))
    if not ok:
        alarms.append(i)
total = i + 1
print(len(alarms), "alarms in", total, "blocks")
print("the first is block", alarms[0] + 1)


f = len(alarms) / total
print(f"failure rate {f:.2f},",
      f"{1 / (1 - f):.2f} times the uses")
