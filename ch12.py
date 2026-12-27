"""Chapter 12: CRCs and Cyclic Codes: Remainders That Stand Guard

Run: python3 ch12.py
"""
def remainder(a, g):
    """a divided by g (subtraction is XOR)"""
    size = g.bit_length()
    while a.bit_length() >= size:
        a ^= g << (a.bit_length() - size)
    return a


g = 0b1011
body = 0b1101
# make room for 3 bits of remainder
shifted = body << 3
r = remainder(shifted, g)
# put the remainder there
sent = shifted ^ r
print(f"remainder {r:03b}, so we send {sent:07b}")
print("divides evenly:", remainder(sent, g) == 0)
for i in range(7):
    print(f"digit {i} damaged -> remainder",
          f"{remainder(sent ^ 1 << i, g):03b}")


import random

rng = random.Random(12)
# x^8 + x^2 + x + 1
g8 = 0b100000111
missed = {}
for width in (4, 8, 9, 10, 30):
    miss = 0
    for _ in range(200000):
        inner = rng.getrandbits(width - 2)
        burst = 1 | inner << 1 | 1 << (width - 1)
        miss += remainder(burst, g8) == 0
    print(f"width {width:2}  missed",
          f"{miss / 200000:.5f}")
print("1/128 =", 1 / 128, " 1/256 =", 1 / 256)


import zlib
from info import crc32

ali = open("text/alice.txt", "rb").read()
nine = b"123456789"
print(f"{crc32(nine):08X}")
print(f"{crc32(ali):08X} {zlib.crc32(ali):08X}",
      crc32(ali) == zlib.crc32(ali))
hurt = bytearray(ali)
hurt[100000] ^= 1
print(f"with 1 bit damaged {crc32(hurt):08X}")


def steps(r, back):
    """32 inner steps of crc32, forward or backward"""
    for _ in range(32):
        if back:
            r = (r << 1 ^ 0x1DB710641 if r >> 31
                 else r << 1)
        else:
            r = r >> 1 ^ (0xEDB88320 if r & 1 else 0)
    return r


def patch(data, want):
    """4 bytes to append so that the CRC is want"""
    now = crc32(data) ^ 0xFFFFFFFF
    goal = steps(want ^ 0xFFFFFFFF, back=True)
    return (now ^ goal).to_bytes(4, "little")


honest = b"Invoice total: $1,000"
forged = b"Invoice total: $9,000"
forged += patch(forged, crc32(honest))
print(f"honest {zlib.crc32(honest):08X}")
print(f"forged {zlib.crc32(forged):08X}",
      "padding", forged[-4:].hex())
zero = ali + patch(ali, 0)
print(f"Alice + 4 bytes {zlib.crc32(zero):08X}")


from itertools import combinations

# a divisor of 12 digits
G = 0b110001110101
fix = {}
for n in range(4):
    for places in combinations(range(23), n):
        hurt = sum(1 << i for i in places)
        fix[remainder(hurt, G)] = hurt
print("2048 kinds of damage give", len(fix),
      "remainders")


def golay(body):
    return body << 11 ^ remainder(body << 11, G)


def repair(got):
    return (got ^ fix[remainder(got, G)]) >> 11


tests = 0
for _ in range(100000):
    body = rng.getrandbits(12)
    places = rng.sample(range(23), 3)
    hurt = sum(1 << i for i in places)
    tests += repair(golay(body) ^ hurt) == body
print("three errors repaired:", tests, "of 100000")


from math import comb


def fail(n, t, p):
    """Chance that over t of n bits are damaged"""
    return 1 - sum(
        comb(n, w) * p**w * (1 - p)**(n - w)
        for w in range(t + 1))


print("    p  Hamming (7,4)  Golay (23,12)")
for p in (0.001, 0.01, 0.03, 0.05, 0.08, 0.11):
    print(f"{p:5}  {fail(7, 1, p):13.7f}",
          f"{fail(23, 3, p):14.7f}")
