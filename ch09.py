"""Chapter 9: Channel Capacity: A Channel That Always Lies Is Perfect

Run: python3 ch09.py
"""
from math import log2
from info import entropy


def carried(px, channel):
    """I(X;Y) when the inputs have probabilities px"""
    ys = range(len(channel[0]))
    py = [sum(p * row[y]
              for p, row in zip(px, channel))
          for y in ys]
    noise = sum(p * entropy(row)
                for p, row in zip(px, channel))
    return entropy(py) - noise


def flip(p):
    return [[1 - p, p], [p, 1 - p]]


print("Liar   ", carried([0.5, 0.5], flip(1.0)))
print("Coin   ", carried([0.5, 0.5], flip(0.5)))
print("Mumbler", round(
    carried([0.5, 0.5], flip(0.1)), 4))
print("Mumbler, sending 90% 0s", round(
    carried([0.9, 0.1], flip(0.1)), 4))


from info import h2

for p in (0.001, 0.01, 0.05, 0.11, 0.2, 0.3, 0.5):
    print(f"flips {p:5.1%} -> capacity",
          f"{1 - h2(p):.3f}")


def erase(e):
    return [[1 - e, 0, e], [0, 1 - e, e]]


for e in (0.1, 0.469, 0.5):
    print(f"erases {e:.1%} -> capacity",
          round(carried([0.5, 0.5], erase(e)), 4))


def capacity(channel, gap=1e-9):
    """Capacity and best inputs (Arimoto-Blahut)"""
    px = [1 / len(channel)] * len(channel)
    while True:
        py = [sum(p * x for p, x in zip(px, column))
              for column in zip(*channel)]
        d = [sum(a * log2(a / b)
                 for a, b in zip(row, py) if a > 0)
             for row in channel]
        low = sum(p * x for p, x in zip(px, d))
        if max(d) - low < gap:
            return low, px
        px = [p * 2 ** x for p, x in zip(px, d)]
        px = [p / sum(px) for p in px]


z_channel = [[1, 0], [0.5, 0.5]]
for name, channel in (("Mumbler", flip(0.1)),
                      ("erasure", erase(0.1)),
                      ("Z      ", z_channel)):
    c, px = capacity(channel)
    print(name, round(c, 5),
          [round(p, 3) for p in px])
print("Z, sent half and half",
      round(carried([0.5, 0.5], z_channel), 5))
print("Z in theory, log2(5/4)", round(log2(5 / 4), 5))


import random

rng = random.Random(9)


def repeat_errors(times, p, tries=200000):
    bad = 0
    for _ in range(tries):
        flips = sum(rng.random() < p
                    for _ in range(times))
        bad += flips > times / 2
    return bad / tries


print("times   rate   errors")
for times in (1, 3, 5, 7, 9, 11):
    print(f"{times:5} {1 / times:6.3f}",
          f"{repeat_errors(times, 0.1):8.5f}")
