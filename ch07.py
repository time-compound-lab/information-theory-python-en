"""Chapter 7: LZ77: Making the Real zlib Read Your File

Run: python3 ch07.py
"""
def parse(data, tries=64, window=32768):
    """Bytes -> literals and (length, distance)"""
    places, out, i = {}, [], 0
    while i < len(data):
        best, where = 0, 0
        spots = places.get(data[i:i + 3], [])
        for j in reversed(spots[-tries:]):
            if i - j > window:
                break
            n = 3
            while (n < 258 and i + n < len(data)
                   and data[j + n] == data[i + n]):
                n += 1
            if n > best:
                best, where = n, j
        if best:
            out.append((best, i - where))
        else:
            out.append(data[i])
            best = 1
        end = i + best
        for i in range(i, min(end, len(data) - 2)):
            key = data[i:i + 3]
            places.setdefault(key, []).append(i)
        i = end
    return out


def replay(tokens):
    out = bytearray()
    for t in tokens:
        if isinstance(t, int):
            out.append(t)
        else:
            for _ in range(t[0]):
                out.append(out[-t[1]])
    return bytes(out)


print(parse(b"ABCABCABCX"))
ali = open("text/alice.txt", "rb").read()
tokens = parse(ali)
copies = [t[0] for t in tokens
          if not isinstance(t, int)]
print(len(ali), "bytes ->", len(tokens), "items")
print(len(copies), "are copies, averaging",
      round(sum(copies) / len(copies), 1), "bytes")
print("restored", replay(tokens) == ali)


def bands(first, extras):
    """For each number: (first value, extra bits)"""
    out = []
    for e in extras:
        out.append((first, e))
        first += 1 << e
    return out


four = [e for e in range(1, 6) for _ in range(4)]
SIZES = bands(3, [0] * 8 + four)
SIZES[28:] = [(258, 0)]
two = [e for e in range(1, 14) for _ in range(2)]
GAPS = bands(1, [0] * 4 + two)


def split(table, value):
    """value -> number, remainder, extra bits"""
    i = max(i for i, (a, _) in enumerate(table)
            if a <= value)
    return i, value - table[i][0], table[i][1]


def fixed(s):
    """Fixed table: symbol -> codeword, length"""
    if s < 144:
        return 48 + s, 8
    if s < 256:
        return 400 + s - 144, 9
    if s < 280:
        return s - 256, 7
    return 192 + s - 280, 8


print("length 100   ", split(SIZES, 100))
print("distance 5000", split(GAPS, 5000))


def deflate(tokens):
    bits = []

    # low bit first
    def low(value, n):
        bits.extend(value >> i & 1 for i in range(n))

    # high bit first
    def high(value, n):
        bits.extend(value >> i & 1
                    for i in range(n - 1, -1, -1))

    # the last block, using the fixed tables
    low(1, 1)
    low(1, 2)
    for t in tokens:
        if isinstance(t, int):
            high(*fixed(t))
            continue
        i, rest, n = split(SIZES, t[0])
        high(*fixed(257 + i))
        low(rest, n)
        i, rest, n = split(GAPS, t[1])
        high(i, 5)
        low(rest, n)
    # end mark
    high(*fixed(256))
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte = enumerate(bits[i:i + 8])
        out.append(sum(b << k for k, b in byte))
    return bytes(out)


import zlib

z = deflate(tokens)
print("ours", len(z), "bytes; zlib restores it:",
      zlib.decompress(z, -15) == ali)


def tool(data, strategy):
    c = zlib.compressobj(
        9, zlib.DEFLATED, -15, 9, strategy)
    return len(c.compress(data) + c.flush())


fra = open("text/alice_fr.txt", "rb").read()
for name, data in (("English", ali), ("French", fra)):
    mine = [len(deflate(parse(data, t)))
            for t in (4, 64, 1000)]
    print(name)
    print("  ours, trying 4, 64, 1000:", *mine)
    print("  zlib, fixed tables:      ",
          tool(data, zlib.Z_FIXED))
    print("  zlib, tables per file:   ",
          tool(data, zlib.Z_DEFAULT_STRATEGY))


import gzip

head = bytes([0x1f, 0x8b, 8, 0, 0, 0, 0, 0, 0, 255])
tail = (zlib.crc32(ali).to_bytes(4, "little")
        + len(ali).to_bytes(4, "little"))
with open("alice.txt.gz", "wb") as f:
    f.write(head + z + tail)
with gzip.open("alice.txt.gz") as f:
    print("gzip opens it:", f.read() == ali)


import random

once = zlib.compress(ali, 9)
twice = zlib.compress(once, 9)
rng = random.Random(7)
noise = rng.randbytes(len(ali))
print("once ", len(once))
print("twice", len(twice))
print("noise", len(noise), "->",
      len(zlib.compress(noise, 9)))
