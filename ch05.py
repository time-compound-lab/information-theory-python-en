"""Chapter 5: Huffman Codes: Building the Shortest Tree

Run: python3 ch05.py
"""
from info import codes, entropy, huffman, shares

p = {"A": 0.4, "B": 0.3, "C": 0.2, "D": 0.1}
ls = huffman(p)
mean = sum(p[x] * ls[x] for x in p)
print(codes(ls))
print(f"mean {mean:.3f}  H {entropy(p.values()):.3f}")


import random
from itertools import product

fits = [ls for ls in product(range(1, 6), repeat=6)
        if sum(2 ** -l for l in ls) <= 1]


def champion(ps):
    """Smallest mean over every set of lengths"""
    return min(sum(p * l for p, l in zip(ps, ls))
               for ls in fits)


rng = random.Random(5)
lose = 0
for _ in range(200):
    ps = [rng.random() ** 3 for _ in range(6)]
    ls = huffman(dict(enumerate(ps)))
    mine = sum(p * ls[i] for i, p in enumerate(ps))
    lose += mine > champion(ps) + 1e-12
print(len(fits), "sets of lengths, 200 contests,",
      lose, "losses")


from info import pack, unpack


def shrink(data):
    ls = huffman(shares(data))
    book = codes(ls)
    bits = [int(b) for x in data for b in book[x]]
    head = bytes(ls.get(x, 0) for x in range(256))
    return head + pack(bits)


def restore(z, size):
    ls = {x: l for x, l in enumerate(z[:256]) if l}
    book = {word: x for x, word in codes(ls).items()}
    bits, out, word = unpack(z[256:]), bytearray(), ""
    while len(out) < size:
        word += str(next(bits))
        if word in book:
            out.append(book[word])
            word = ""
    return bytes(out)


print("            size   line packed  same")
for name in ("alice", "alice_fr"):
    data = open(f"text/{name}.txt", "rb").read()
    z = shrink(data)
    h = entropy(shares(data).values())
    ok = restore(z, len(data)) == data
    print(f"{name:8} {len(data):7}",
          f"{h * len(data) / 8:6.0f}",
          f"{len(z):6}  {ok}")


import zlib

for name in ("alice", "alice_fr"):
    data = open(f"text/{name}.txt", "rb").read()
    tool = zlib.compressobj(
        9, zlib.DEFLATED, -15, 9, zlib.Z_HUFFMAN_ONLY)
    print(f"{name:8} zlib, Huffman only",
          len(tool.compress(data) + tool.flush()))


from math import prod

p = {"g": 0.95, "b": 0.05}
H = entropy(p.values())
print(f"line {H:.4f}")
print(" n  bits each  vs. line  table rows")
for n in (1, 2, 3, 4, 6, 8, 10):
    group = {"".join(g): prod(p[x] for x in g)
             for g in product(p, repeat=n)}
    ls = huffman(group)
    mean = sum(group[g] * ls[g] for g in group) / n
    print(f"{n:2} {mean:10.4f} {mean / H:9.3f}",
          f"{len(group):11}")
