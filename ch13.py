"""Chapter 13: The Gaussian Channel: How Quiet Can You Whisper?

Run: python3 ch13.py
"""
import random
from math import erfc, sqrt

rng = random.Random(13)


def tail(z):
    """Chance that a standard normal exceeds z"""
    return erfc(z / sqrt(2)) / 2


def average_of(times, sigma):
    """Receive +1 this many times and average"""
    return sum(1 + rng.gauss(0, sigma)
               for _ in range(times)) / times


print("times    errors   formula")
for times in (1, 10, 30, 100):
    bad = sum(average_of(times, 3) < 0
              for _ in range(20000)) / 20000
    print(f"{times:5} {bad:9.4f}",
          f"{tail(sqrt(times) / 3):9.4f}")


from math import log2


def shannon(ratio):
    return 0.5 * log2(1 + ratio)


for ratio in (1/9, 1, 3, 15, 1023, 2047):
    print(f"P/N = {ratio:7.2f} ->",
          f"{shannon(ratio):.3f} bits per use")


from math import log, log10


def dB(x):
    return 10 * log10(x)


def floor_price(R):
    return dB((4 ** R - 1) / (2 * R))


for R in (2, 1, 0.5, 0.1, 0.01, 0.001):
    print(f"rate {R:5}  lowest Eb/N0",
          f"{floor_price(R):7.3f} dB")
print("rock bottom", round(dB(log(2)), 3), "dB")


def need(target):
    """Eb/N0 for this error rate with no code"""
    lo, hi = 0.0, 100.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if tail(sqrt(2 * mid)) > target:
            lo = mid
        else:
            hi = mid
    return lo


x = need(1e-5)
print(f"sent as they are: {dB(x):.2f} dB,",
      f"{x / log(2):.1f} times the bottom")


def repeat(times, eb):
    """Errors from averaging and from voting"""
    # the noise is 1
    level = sqrt(2 * eb / times)
    got = [level + rng.gauss(0, 1)
           for _ in range(times)]
    votes = sum(y > 0 for y in got)
    return sum(got) < 0, votes < times / 2


eb = 10 ** 0.3  # 3 dB
print("sent once (formula)",
      f"{tail(sqrt(2 * eb)):.4f}")
runs = [repeat(101, eb) for _ in range(20000)]
for name, bad in zip(("average ", "majority"),
                     zip(*runs)):
    print(f"101 times, {name}",
          f"{sum(bad) / 20000:.4f}")


from math import exp, pi
from info import h2


def soft(s, cells=2000):
    """Capacity of +1/-1 when the values are used"""
    left = 0
    # slice the noise z finely
    for i in range(cells):
        z = -8 + 16 * (i + 0.5) / cells
        l = 2 * (1 + s * z) / s ** 2
        weight = exp(-z * z / 2) / sqrt(2 * pi)
        doubt = h2(1 / (1 + exp(min(l, 700))))
        left += weight * doubt * 16 / cells
    return 1 - left


def hard(s):
    return 1 - h2(tail(1 / s))


def price(capacity, R):
    """Find the noise that gives R; return Eb/N0"""
    lo, hi = 0.05, 50.0
    for _ in range(40):
        s = sqrt(lo * hi)
        if capacity(s) > R:
            lo = s
        else:
            hi = s
    return dB(1 / (2 * R * s * s))


print("rate   limit    soft    hard")
for R in (0.1, 0.25, 0.5, 0.75, 0.9):
    print(f"{R:4} {floor_price(R):7.3f}",
          f"{price(soft, R):7.3f}",
          f"{price(hard, R):7.3f}")
