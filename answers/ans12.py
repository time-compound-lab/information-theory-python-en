"""Answers to the exercises for Chapter 12 (Appendix A)

Run: python3 answers/ans12.py
Runs the code of Chapter 12 (ch12.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch12.py").read_text(encoding="utf-8"))

print(f"{remainder(0b1100101, 0b1011):03b}")


good = 0
for _ in range(10000):
    body = rng.getrandbits(12)
    places = rng.sample(range(23), 4)
    hurt = sum(1 << i for i in places)
    good += repair(golay(body) ^ hurt) == body
print(good, "of 10000")
