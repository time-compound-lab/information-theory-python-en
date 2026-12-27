"""Chapter 3: Cross-Entropy and KL Divergence: The Price of Being Wrong

Run: python3 ch03.py
"""
from info import cross, entropy, kl

p = [1/8, 1/8, 1/4, 1/2]
q = [1/2, 1/4, 1/8, 1/8]
print("H(p)     ", entropy(p))
print("H(p, q)  ", cross(p, q))
print("D(p || q)", kl(p, q))


fair = [1/6] * 6
loaded = [0.05, 0.05, 0.05, 0.05, 0.05, 0.75]
print("really loaded, believed fair",
      round(kl(loaded, fair), 3))
print("really fair, believed loaded",
      round(kl(fair, loaded), 3))


import random
from math import log2

rng = random.Random(3)


def rolls_needed(dice, goal=10):
    """Roll until the score reaches goal or -goal"""
    score = count = 0
    while abs(score) < goal:
        face = rng.choices(range(6), dice)[0]
        score += log2(loaded[face] / fair[face])
        count += 1
    return count, score > 0


for name, dice in (("loaded", loaded),
                   ("fair", fair)):
    runs = [rolls_needed(dice) for _ in range(10000)]
    mean = sum(c for c, _ in runs) / len(runs)
    says = sum(s for _, s in runs)
    print(f"{name:6}: settled in {mean:.1f} rolls,",
          f'said "loaded" {says} times')
print("10 / D =", round(10 / kl(loaded, fair), 1),
      round(10 / kl(fair, loaded), 1))


from math import exp, log

for loss in (2.303, 1.32, 0.693, 0.1):
    print(f"{loss:5} nats =",
          f"{loss / log(2):.3f} bits,",
          f"like {exp(loss):5.2f} equal choices")


from collections import Counter

line = entropy([0.7, 0.1, 0.1, 0.1])


def source(n):
    out = [0] * 8
    for _ in range(n):
        step = rng.choices([1, 0, 2, 3],
                           [7, 1, 1, 1])[0]
        out.append((out[-1] + step) % 4)
    return out


def pairs(xs, k):
    """Every (previous k symbols, next symbol)"""
    return [(tuple(xs[i - k:i]), xs[i])
            for i in range(8, len(xs))]


def loss(xs, k, seen, small=0.01):
    """Loss in bits when predicting xs from counts"""
    past = Counter()
    for (before, _), c in seen.items():
        past[before] += c
    total = 0
    for before, x in pairs(xs, k):
        q = ((seen[before, x] + small)
             / (past[before] + 4 * small))
        total -= log2(q)
    return total / (len(xs) - 8)


train, fresh = source(2000), source(2000)
print(f"line H = {line:.3f}")
print(" k  learned from      new")
for k in range(8):
    seen = Counter(pairs(train, k))
    print(f"{k:2} {loss(train, k, seen):13.3f}",
          f"{loss(fresh, k, seen):8.3f}")
