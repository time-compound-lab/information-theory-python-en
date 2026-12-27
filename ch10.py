"""Chapter 10: The Coding Theorem: Random Codes Reach the Line

Run: python3 ch10.py
"""
import random
from info import h2

P = 0.11
print("capacity", round(1 - h2(P), 4))
rng = random.Random(10)


def trial(n, k):
    """Send once with a random code. True if wrong"""
    words = [rng.getrandbits(n)
             for _ in range(2 ** k)]
    noise = sum((rng.random() < P) << i
                for i in range(n))
    got = words[0] ^ noise
    d = noise.bit_count()
    return any((w ^ got).bit_count() <= d
               for w in words[1:])


for k, n in ((2, 8), (4, 16), (6, 24), (8, 32),
             (10, 40), (6, 8), (9, 12), (12, 16)):
    bad = sum(trial(n, k) for _ in range(400)) / 400
    print(f"rate {k / n:.2f}  length {n:2}",
          f" errors {bad:.3f}")


from math import exp, inf, lgamma, log


def log_choose(n, i):
    return (lgamma(n + 1) - lgamma(i + 1)
            - lgamma(n - i + 1))


def add(a, b):
    """log(e**a + e**b)"""
    top, low = max(a, b), min(a, b)
    if low == -inf:
        return top
    return top + log(1 + exp(low - top))


def both_sides(n, R):
    """(limit nobody can beat, random-code result)"""
    # the share of one message (as a log)
    room = (1 - R) * n * log(2)
    V, fixed, up = -inf, 0, 0
    for w in range(n + 1):
        ways = log_choose(n, w)
        hit = exp(ways + w * log(P)
                  + (n - w) * log(1 - P))
        before, V = V, add(V, ways)
        up += hit * exp(min(0, V - room))
        if V <= room:
            fixed += hit
        elif before < room:
            # only some at this distance can be fixed
            part = exp(room - ways)
            part -= exp(before - ways)
            fixed += hit * part
    return max(1 - fixed, 0), up


for R in (0.40, 0.45, 0.50, 0.55):
    print(f"rate {R:.2f}")
    for n in (20, 100, 500, 2000, 5000):
        low, up = both_sides(n, R)
        print(f"  length {n:4}",
              f" {low:.6f} to {up:.6f}")


C = 1 - h2(P)
print("errors allowed  highest rate")
for e in (0, 0.001, 0.01, 0.05, 0.11):
    print(f"{e:14.1%} {C / (1 - h2(e)):13.3f}")
