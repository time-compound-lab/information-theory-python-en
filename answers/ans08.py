"""Answers to the exercises for Chapter 8 (Appendix A)

Run: python3 answers/ans08.py
Runs the code of Chapter 8 (ch08.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch08.py").read_text(encoding="utf-8"))

packed = zlib.compress(ali[:60000], 9)
print("        size  zlib    xz bzip2  ours")
for name, data in (
        ("source", open("info.py", "rb").read()),
        ("packed", packed)):
    c = costs(data, Predictor())
    sizes = (len(data), *rivals(data).values(),
             round(sum(c) / 8))
    print(name + "".join(f"{n:6}" for n in sizes))


mixed = list(story)
random.Random(8).shuffle(mixed)
mixed = "".join(mixed).encode()
print("looks back 0 bytes", alone(ali, 0), "->",
      alone(mixed, 0))
print("blend of seven", round(sum(c_ali) / 8), "->",
      round(sum(costs(mixed, Predictor())) / 8))


class One(dict):
    def setdefault(self, key, first):
        return super().setdefault("all", first)


flat = Predictor()
flat.trust = One()
print(round(sum(costs(ali, flat)) / 8))
