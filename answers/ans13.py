"""Answers to the exercises for Chapter 13 (Appendix A)

Run: python3 answers/ans13.py
Runs the code of Chapter 13 (ch13.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch13.py").read_text(encoding="utf-8"))

def speed(band, ratio):
    return band * log2(1 + ratio) / 1e6


print("as it is        ", round(speed(20e6, 1000), 1))
print("twice the band  ", round(speed(40e6, 500), 1))
print("twice the power ", round(speed(20e6, 2000), 1))


n = 1
while tail(sqrt(n) / 3) > 0.001:
    n += 1
print(n, "times")


gap = price(hard, 0.01) - price(soft, 0.01)
print("difference   ", round(gap, 3))
print("10 log10(pi/2)", round(dB(pi / 2), 3))
