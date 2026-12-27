"""Answers to the exercises for Chapter 2 (Appendix A)

Run: python3 answers/ans02.py
Runs the code of Chapter 2 (ch02.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch02.py").read_text(encoding="utf-8"))

odd = {("sun", "no cloud"): 0.90,
       ("rain", "no cloud"): 0.00,
       ("sun", "cloud"): 0.05,
       ("rain", "cloud"): 0.05}
sky = margin(odd, 0).values()
print("H(X), seeing nothing", round(entropy(sky), 3))
print("on a day with cloud ", entropy([.5, .5]))
print("on average          ", 0.1 * entropy([.5, .5]))


part = alice[:2000]
now2, next2 = part[:-1], part[1:]
seen = mutual(now2, next2)
by_luck = floor(now2, next2)
print("apparent  ", round(seen, 3))
print("by chance ", round(by_luck, 3))
print("difference", round(seen - by_luck, 3))
