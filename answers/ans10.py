"""Answers to the exercises for Chapter 10 (Appendix A)

Run: python3 answers/ans10.py
Runs the code of Chapter 10 (ch10.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch10.py").read_text(encoding="utf-8"))

for n in range(1200, 1901, 100):
    low, up = both_sides(n, 0.45)
    print(n, f"{low:.4f} {up:.4f}",
          "possible" if up < 0.01 else
          "impossible" if low > 0.01 else "unknown")


def fair_trial(n, k):
    words = [rng.getrandbits(n)
             for _ in range(2 ** k)]
    noise = sum((rng.random() < P) << i
                for i in range(n))
    got, d = words[0] ^ noise, noise.bit_count()
    ds = [(w ^ got).bit_count() for w in words]
    if min(ds) < d:
        return True
    return rng.random() > 1 / ds.count(d)


for k, n, tries in ((2, 8, 20000), (10, 40, 1500)):
    a = sum(trial(n, k) for _ in range(tries)) / tries
    b = sum(fair_trial(n, k)
            for _ in range(tries)) / tries
    print(f"length {n:2}  ties lose {a:.3f}",
          f" draw lots {b:.3f}")


from math import comb

real = sum(comb(100, i) for i in range(12))
bound = 2 ** (100 * h2(0.11))
print(f"true {real:.3g}  limit {bound:.3g}",
      f" ratio {bound / real:.1f}")
print("per bit",
      round(log(bound / real) / log(2) / 100, 4))
