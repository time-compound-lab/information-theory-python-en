"""Chapter 8: Prediction: Beating xz and bzip2 in 65 Lines

Run: python3 ch08.py
"""
import bz2
import lzma
import zlib

ali = open("text/alice.txt", "rb").read()
fra = open("text/alice_fr.txt", "rb").read()
STRONG = 9 | lzma.PRESET_EXTREME


def rivals(data):
    """The standard tools, each at full strength"""
    return {
        "zlib": len(zlib.compress(data, 9)),
        "xz": len(lzma.compress(data, preset=STRONG)),
        "bzip2": len(bz2.compress(data, 9))}


print("original", len(ali))
for tool, size in rivals(ali).items():
    print(f"{tool:8}", size)


from math import log2


def alone(data, k):
    """Bytes needed if we look at k previous bytes"""
    memory, bits = {}, 0
    for i, byte in enumerate(data):
        seen = data[max(0, i - k):i]
        page = memory.setdefault(seen, {})
        node = 1
        for j in range(7, -1, -1):
            bit = byte >> j & 1
            p, n = page.get(node, (0.5, 1.5))
            bits -= log2(p if bit else 1 - p)
            # move toward the answer
            p += (bit - p) / n
            p = min(max(p, 1 / 4096), 4095 / 4096)
            page[node] = p, min(n + 1, 255)
            node = 2 * node + bit
    return round(bits / 8)


print(" k  English   French")
for k in (0, 1, 2, 3, 4, 6, 9):
    print(f"{k:2} {alone(ali, k):8,}",
          f"{alone(fra, k):8,}")


from info import Predictor


def costs(data, model):
    """Length paid for each byte, in bits"""
    out = []
    for byte in data:
        bits = 0
        for j in range(7, -1, -1):
            bit = byte >> j & 1
            p = model.guess()
            bits -= log2(p if bit else 1 - p)
            model.learn(bit)
        out.append(bits)
    return out


english, french = Predictor(), Predictor()
c_ali, c_fra = costs(ali, english), costs(fra, french)
print("          zlib    xz bzip2    ours")
for name, data, c in (("English", ali, c_ali),
                      ("French ", fra, c_fra)):
    print(name, " ", *rivals(data).values(),
          "", round(sum(c) / 8))


from info import expand, squeeze

for name, data in (("English", ali),
                   ("French ", fra)):
    z = squeeze(data, Predictor())
    back = expand(z, len(data), Predictor())
    print(name, len(z), "restored:", back == data)


story = ali.decode()
name = "Mock Turtle"
found = [i for i in range(len(story))
         if story.startswith(name, i)]
print(len(found), "times")
print("          total    M  ock  Turtle")
for nth in (1, 2, 3, 10, 51):
    i = found[nth - 1]
    c = c_ali[i:i + len(name)]
    print(f"no. {nth:2} {sum(c):8.1f} {c[0]:5.1f}",
          f"{sum(c[1:4]):4.1f} {sum(c[4:]):6.1f}")


import random
import textwrap
from copy import deepcopy

dice = random.Random(1948)
coin = dice.randbytes(400)
print(coin[:12].hex(" "), "...")
text = expand(coin, 700, deepcopy(english))
text = text.decode("ascii", "ignore")
text = " ".join(text.split())
for row in textwrap.wrap(text, 38)[:12]:
    print(row)


def after(reader, data):
    c = costs(data, deepcopy(reader))
    return round(sum(c) / 8)


print("the predictor has    to compress")
print("already read     English  French")
print("nothing         ",
      f"{sum(c_ali) / 8:7.0f} {sum(c_fra) / 8:7.0f}")
print("the English book",
      f"{after(english, ali):7}",
      f"{after(english, fra):7}")
print("the French book ",
      f"{after(french, ali):7}",
      f"{after(french, fra):7}")
print("pages remembered",
      len(english.memory), len(french.memory))


dice = random.Random(7)
noise = dice.randbytes(20000)
z = squeeze(noise, Predictor())
print(len(noise), "->", len(z))


import re

plain = re.sub("[^a-z]+", " ", story.lower())
plain = plain.encode()
print(f"as it is    {sum(c_ali) / len(ali):.2f}",
      "bits per letter")
c = costs(plain, Predictor())
print(f"27 letters  {sum(c) / len(plain):.2f}",
      "bits per letter")


z = bytearray(squeeze(ali[:30000], Predictor()))
z[1000] ^= 1  # flip a single bit
back = expand(bytes(z), 30000, Predictor())
same = next(i for i in range(30000)
            if back[i] != ali[i])
print(f"flipped 1 bit in {len(z)} bytes")
print("damage starts at byte", same)
part = back[same - 50:same + 160]
# show only the printable characters
part = part.decode("ascii", "ignore")
part = re.sub("[^!-~]+", " ", part)
for row in textwrap.wrap(part, 38):
    print(row)
