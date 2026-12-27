"""Chapter 1: Entropy: How Many Questions Does It Take?

Run: python3 ch01.py
"""
from math import log2
from info import entropy, shares

for name, ps in (
        ("8 equal animals ", [1/8] * 8),
        ("4 with a habit  ", [1/2, 1/4, 1/8, 1/8]),
        ("a fair die      ", [1/6] * 6),
        ("rain 1 day in 10", [0.1, 0.9]),
        ("it never rains  ", [1.0])):
    print(name, round(entropy(ps) + 0, 4))


from functools import lru_cache
from itertools import combinations


@lru_cache(None)
def best(ps):
    """Fewest questions on average, over all ways"""
    if len(ps) == 1:
        return 0
    first, rest = ps[0], range(1, len(ps))
    found = []
    for k in range(len(rest)):
        for pick in combinations(rest, k):
            yes = (first, *(ps[i] for i in pick))
            no = tuple(ps[i] for i in rest
                       if i not in pick)
            found.append(best(yes) + best(no))
    # add the cost of this one question
    return sum(ps) + min(found)


print("4 with a habit", best((1/2, 1/4, 1/8, 1/8)))
for ps in ((0.4, 0.3, 0.2, 0.1), (0.9, 0.1),
           (0.6, 0.1, 0.1, 0.1, 0.1)):
    print(ps, f"fewest {best(ps):.3f}",
          f"H = {entropy(ps):.3f}")


import random

rng = random.Random(1)
gap = []
for _ in range(1000):
    raw = [rng.random() ** 3 for _ in range(6)]
    ps = tuple(x / sum(raw) for x in raw)
    gap.append(best(ps) - entropy(ps))
print(f"smallest gap {min(gap):.4f}",
      f" largest {max(gap):.4f}")


story = open("text/alice.txt").read()
p = shares(story)
top = sorted(p, key=p.get, reverse=True)
print(len(story), "letters,", len(p), "kinds")
print("most common", "".join(top[:13]))
print("if all kinds were equal",
      round(log2(len(p)), 2))
h = entropy(p.values())
print("with the real shares   ", round(h, 2))


import re

pairs = [story[i:i + 2]
         for i in range(0, len(story), 2)]
# a whole word, or one mark or space
words = re.findall("[A-Za-z]+|[^A-Za-z]", story)
print("         kinds  bits   count   bytes")
for name, seq in (("letters", story),
                  ("pairs", pairs), ("words", words)):
    h = entropy(shares(seq).values())
    print(f"{name:7} {len(shares(seq)):6} {h:5.2f}",
          f"{len(seq):7} {h * len(seq) / 8:7,.0f}")
