"""Chapter 14: LDPC Codes: Gossiping Right Up to the Line

Run: python3 ch14.py
"""
import random
from info import encode, solve, wiring

rng = random.Random(14)
small = wiring(1200, rng)
rows = solve(small)
body = [rng.getrandbits(1)
        for _ in range(1200 - len(rows))]
word = encode(body, rows, 1200)
print("message", len(body), "bits -> 1200 bits")
print("satisfies every check:",
      all(sum(word[v] for v in c) % 2 == 0
          for c in small))


def fill_in(checks, lost):
    """How many blanks can't be filled"""
    lost = set(lost)
    moved = True
    while moved:
        moved = False
        for c in checks:
            blank = [v for v in c if v in lost]
            if len(blank) == 1:
                lost.remove(blank[0])
                moved = True
    return len(lost)


big = wiring(60000, rng)
for e in (0.38, 0.40, 0.42, 0.43, 0.44, 0.46):
    lost = [v for v in range(60000)
            if rng.random() < e]
    print(f"{e:.0%} erased -> {fill_in(big, lost)}",
          "left blank")


def settles(e, rounds=5000):
    x = e
    for _ in range(rounds):
        x = e * (1 - (1 - x) ** 5) ** 2
    return x < 1e-9


lo, hi = 0.3, 0.6
for _ in range(30):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if settles(mid) else (lo, mid)
print(f"the cliff is at {lo:.4f}")


from math import log
from info import gossip


def receive(word, p):
    """Flip bits, then turn them into confidence"""
    sure = log((1 - p) / p)
    return [-sure if b ^ (rng.random() < p) else sure
            for b in word]


def failures(checks, n, p, tries=40):
    bad = turns = 0
    for _ in range(tries):
        heard = receive([0] * n, p)
        got, turn, _ = gossip(checks, heard)
        bad += any(got)
        turns += turn
    return bad, turns / tries


large = wiring(6000, rng)
print("        length 1200     length 6000")
print("    p  fails  rounds   fails  rounds")
for p in (0.05, 0.06, 0.07, 0.075, 0.08, 0.09):
    a, s = failures(small, 1200, p)
    b, t = failures(large, 6000, p)
    print(f"{p:.3f} {a:6} {s:7.0f}",
          f"{b:7} {t:7.0f}")


print("errors left in 5 tries")
for rounds in (60, 600):
    wrong = []
    for seed in range(5):
        rng = random.Random(seed)
        got, _, _ = gossip(
            large, receive([0] * 6000, 0.09), rounds)
        wrong.append(sum(got))
    print(f"{rounds:3} rounds:", *wrong)
