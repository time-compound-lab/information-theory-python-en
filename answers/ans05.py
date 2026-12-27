"""Answers to the exercises for Chapter 5 (Appendix A)

Run: python3 answers/ans05.py
Runs the code of Chapter 5 (ch05.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch05.py").read_text(encoding="utf-8"))

fib = [1, 1, 2, 3, 5, 8, 13, 21]
ls = huffman(dict(enumerate(fib)))
print(list(ls.values()))


import re

story = open("text/alice.txt").read()
words = re.findall("[A-Za-z]+|[^A-Za-z]", story)
ls = huffman(shares(words))
body = sum(ls[w] for w in words) / 8
table = sum(len(w) + 2 for w in ls)
print(f"body {body:.0f}, table {table},",
      f"total {body + table:.0f}")


english = open("text/alice.txt", "rb").read()
french = open("text/alice_fr.txt", "rb").read()
counts = {x: english.count(x) + 1
          for x in range(256)}
ls = huffman(counts)
print(sum(ls[x] for x in french) // 8,
      "bytes, from", len(french))
