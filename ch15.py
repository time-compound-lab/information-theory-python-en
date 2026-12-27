"""Chapter 15: End to End: Sending a Book through a Broken Channel

Run: python3 ch15.py
"""
import random
from math import log
from info import (
    Predictor, crc32, encode, expand, gossip, pack,
    solve, squeeze, unpack, wiring)

rng = random.Random(15)
N, P = 6000, 0.07
checks = wiring(N, rng)
rows = solve(checks)
free = [v for v in range(N) if v not in rows]
# how many bytes fit in one block
ROOM = (len(free) - 32) // 8


def to_bits(data):
    source = unpack(data)
    return [next(source)
            for _ in range(8 * len(data))]


def send(data):
    """Bytes -> blocks of 6000 bits"""
    data += bytes(-len(data) % ROOM)
    for i in range(0, len(data), ROOM):
        part = data[i:i + ROOM]
        guard = crc32(part).to_bytes(4, "big")
        yield encode(to_bits(part + guard), rows, N)


def channel(word):
    """Flips 7% of the bits"""
    return [b ^ (rng.random() < P) for b in word]


def receive(got):
    """Repair and check -> (bytes, all right?)"""
    sure = log((1 - P) / P)
    word, _, _ = gossip(
        checks, [-sure if b else sure for b in got])
    body = [word[v] for v in free]
    data = pack(body[:8 * ROOM + 32])
    part, guard = data[:ROOM], data[ROOM:]
    want = crc32(part).to_bytes(4, "big")
    return part, want == guard


ali = open("text/alice.txt", "rb").read()
z = squeeze(ali, Predictor())
used = flipped = alarms = 0
arrived = b""
for word in send(z):
    got = channel(word)
    used += N
    flipped += sum(a != b for a, b in zip(word, got))
    part, ok = receive(got)
    arrived += part
    alarms += not ok
story = expand(
    arrived[:len(z)], len(ali), Predictor())

print("original text   ", 8 * len(ali), "bits")
print("compressed      ", 8 * len(z), "bits")
print("channel used    ", used, "times")
print("bits flipped    ", flipped)
print("alarms          ", alarms)
print("every letter the same:", story == ali)
opening = story.decode().split()
print(" ".join(opening)[:51])


def damaged(data):
    """Bytes sent straight through the channel"""
    return pack(channel(to_bits(data)))


raw = damaged(ali)
safe = sum(a == b for a, b in zip(raw, ali))
print("sent as it is: letters unharmed",
      f"{safe / len(ali):.1%}")

hurt = expand(damaged(z), 3000, Predictor())
same = next(i for i in range(3000)
            if hurt[i] != ali[i])
print("compressed only: unharmed up to byte", same)
blocks = -(-len(ali) // ROOM)
print("protected only: channel used",
      blocks * N, "times")


from info import h2

C = 1 - h2(P)
print(f"capacity {C:.3f}")
least = 8 * len(z) / C
print(f"uses needed to carry {8 * len(z)} bits:",
      round(least))
print(f"uses we made: {used},",
      f"{used / least:.2f} times the line")
