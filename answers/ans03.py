"""Answers to the exercises for Chapter 3 (Appendix A)

Run: python3 answers/ans03.py
Runs the code of Chapter 3 (ch03.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch03.py").read_text(encoding="utf-8"))

from info import cross

for name, p, q in (
        ("always 0.3", [.3, .7], [.3, .7]),
        ("always 0.5", [.3, .7], [.5, .5]),
        ("0.01/0.99 ", [.9, .1], [.99, .01]),
        ("0.1/0.9   ", [.9, .1], [.9, .1])):
    print(name, round(cross(p, q), 3))


print(" k  small=0.01  small=1")
for k in (1, 7):
    seen = Counter(pairs(train, k))
    print(f"{k:2} {loss(fresh, k, seen):11.3f}",
          f"{loss(fresh, k, seen, 1):8.3f}")


loaded = [0.15] * 5 + [0.25]
print("predicted ", round(10 / kl(loaded, fair)))
runs = [rolls_needed(loaded)[0] for _ in range(300)]
print("experiment", round(sum(runs) / len(runs)))
