"""Answers to the exercises for Chapter 7 (Appendix A)

Run: python3 answers/ans07.py
Runs the code of Chapter 7 (ch07.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch07.py").read_text(encoding="utf-8"))

print(parse(b"a" * 1000))


def longest(data, i, places, tries=64):
    """Longest copy from i: (length, distance)"""
    best = (0, 0)
    for j in reversed(places.get(data[i:i + 3], [])
                      [-tries:]):
        if i - j > 32768:
            break
        n = 3
        while (n < 258 and i + n < len(data)
               and data[j + n] == data[i + n]):
            n += 1
        if n > best[0]:
            best = n, i - j
    return best


def patient(data):
    places, out, i = {}, [], 0

    def remember(k):
        key = data[k:k + 3]
        places.setdefault(key, []).append(k)

    now = longest(data, 0, places)
    while i < len(data):
        remember(i)
        after = longest(data, i + 1, places)
        if now[0] and now[0] >= after[0]:
            out.append(now)
            for k in range(i + 1, i + now[0]):
                remember(k)
            i += now[0]
            now = longest(data, i, places)
        else:
            out.append(data[i])
            i, now = i + 1, after
    return out


for name, data in (("English", ali), ("French", fra)):
    t = patient(data)
    print(name, len(deflate(parse(data))), "->",
          len(deflate(t)), replay(t) == data)
