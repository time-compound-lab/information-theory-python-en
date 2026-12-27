from collections import Counter
from math import exp, log, log2


def entropy(ps):
    """A list of probabilities -> entropy in bits"""
    return -sum(p * log2(p) for p in ps if p > 0)


def shares(seq):
    """The share of a sequence each item takes up"""
    n = len(seq)
    return {x: c / n for x, c in Counter(seq).items()}


def cross(p, q):
    """Average bits paid believing q when p is true"""
    return -sum(a * log2(b) for a, b in zip(p, q)
                if a > 0)


def kl(p, q):
    """The price of being wrong, in bits"""
    return cross(p, q) - entropy(p)


def codes(lengths):
    """{letter: length} -> {letter: codeword}.
    Shortest first, filling the tree from the left."""
    out, node, depth = {}, 0, 0
    for l, x in sorted(
            (l, x) for x, l in lengths.items()):
        node <<= l - depth
        depth = l
        out[x] = format(node, f"0{depth}b")
        node += 1
    return out


import heapq


def huffman(weights):
    """{letter: weight} -> {letter: code length}"""
    heap = [(w, i, [x]) for i, (x, w)
            in enumerate(weights.items())]
    heapq.heapify(heap)
    lengths = dict.fromkeys(weights, 0)
    count = len(heap)
    while len(heap) > 1:
        w1, _, a = heapq.heappop(heap)
        w2, _, b = heapq.heappop(heap)
        for x in a + b:
            lengths[x] += 1
        heapq.heappush(heap, (w1 + w2, count, a + b))
        count += 1
    return lengths


def pack(bits):
    """List of 0s and 1s -> bytes (padded with 0s)"""
    bits = bits + [0] * (-len(bits) % 8)
    digits = "1" + "".join(map(str, bits))
    size = len(bits) // 8 + 1
    return int(digits, 2).to_bytes(size, "big")[1:]


def unpack(data):
    """Bytes -> 0s and 1s (then 0s forever)"""
    for byte in data:
        for i in range(7, -1, -1):
            yield byte >> i & 1
    while True:
        yield 0


FULL, HALF, QUARTER = 2**32, 2**31, 2**30


class Span:
    """The interval, shrunk alike by both sides"""
    def __init__(self):
        self.lo, self.hi = 0, FULL - 1

    def narrow(self, a, b, n):
        """Shrink to [a/n, b/n); yield fixed digits"""
        width = self.hi - self.lo + 1
        self.hi = self.lo + width * b // n - 1
        self.lo += width * a // n
        while True:
            if self.hi < HALF:
                cut = 0
            elif self.lo >= HALF:
                cut = HALF
            elif (self.lo >= QUARTER
                  and self.hi < 3 * QUARTER):
                # carry
                cut = QUARTER
            else:
                return
            self.lo = 2 * (self.lo - cut)
            self.hi = 2 * (self.hi - cut) + 1
            yield cut


class Encoder(Span):
    def __init__(self):
        super().__init__()
        self.wait, self.out = 0, []

    def emit(self, bit):
        self.out += [bit] + [1 - bit] * self.wait
        self.wait = 0

    def put(self, a, b, n):
        for cut in self.narrow(a, b, n):
            if cut == QUARTER:
                self.wait += 1
            else:
                self.emit(int(cut == HALF))

    def finish(self):
        self.wait += 1
        self.emit(int(self.lo >= QUARTER))
        return pack(self.out)


class Decoder(Span):
    def __init__(self, data):
        super().__init__()
        self.bits, self.x = unpack(data), 0
        for _ in range(32):
            self.x = 2 * self.x + next(self.bits)

    def peek(self, n):
        """Which of n equal parts are we in?"""
        width = self.hi - self.lo + 1
        at = self.x - self.lo
        return ((at + 1) * n - 1) // width

    def take(self, a, b, n):
        """Shrink exactly as the encoder's put did"""
        for cut in self.narrow(a, b, n):
            self.x = 2 * (self.x - cut)
            self.x += next(self.bits)


ORDERS = (0, 1, 2, 3, 4, 6, 9)


class Predictor:
    def __init__(self):
        self.memory, self.trust = {}, {}
        self.past = bytes(9)
        self.turn()

    def turn(self):
        """New byte: the seven each find their page"""
        self.node = 1
        memory, past = self.memory, self.past
        self.pages = [
            memory.setdefault(past[9 - k:], {})
            for k in ORDERS]

    def guess(self):
        """Probability that the next bit is 1"""
        cells = [g.get(self.node) for g in self.pages]
        key = self.node, cells.count(None)
        for i, g in enumerate(self.pages):
            if cells[i] is None:
                cells[i] = g[self.node] = [0.5, 1.5]
        self.cells = cells
        self.x = [log(p / (1 - p)) for p, n in cells]
        self.w = self.trust.setdefault(key, [0.3] * 7)
        z = sum(a * b for a, b in zip(self.w, self.x))
        self.p = clip(1 / (1 + exp(-z)))
        return self.p

    def learn(self, bit):
        """See the answer; fix weights and pages"""
        step = 0.005 * (bit - self.p)
        self.w[:] = [a + step * b
                     for a, b in zip(self.w, self.x)]
        for c in self.cells:
            c[0] = clip(c[0] + (bit - c[0]) / c[1])
            c[1] = min(c[1] + 1, 255)
        self.node = 2 * self.node + bit
        if self.node >= 256:
            byte = bytes([self.node - 256])
            self.past = self.past[1:] + byte
            self.turn()


def clip(p):
    return min(max(p, 1 / 4096), 4095 / 4096)


def slot(q, bit):
    """The interval: [0, q) for 1, [q, 65536) for 0"""
    return (0, q, 65536) if bit else (q, 65536, 65536)


def squeeze(data, model):
    enc = Encoder()
    for byte in data:
        for j in range(7, -1, -1):
            bit = byte >> j & 1
            q = int(model.guess() * 65536)
            enc.put(*slot(q, bit))
            model.learn(bit)
    return enc.finish()


def expand(z, size, model):
    dec, out = Decoder(z), bytearray()
    for _ in range(size):
        byte = 0
        for _ in range(8):
            q = int(model.guess() * 65536)
            bit = int(dec.peek(65536) < q)
            dec.take(*slot(q, bit))
            model.learn(bit)
            byte = 2 * byte + bit
        out.append(byte)
    return bytes(out)


def h2(p):
    """Entropy of a coin: heads with prob. p"""
    return entropy([p, 1 - p])


def crc32(data):
    """The same guard as in ZIP, gzip, and PNG"""
    r = 0xFFFFFFFF
    for byte in data:
        r ^= byte
        for _ in range(8):
            r = r >> 1 ^ (0xEDB88320 if r & 1 else 0)
    return r ^ 0xFFFFFFFF


def wiring(n, rng):
    """Every check sees 6 bits, every bit 3 checks"""
    ends = [v for v in range(n) for _ in range(3)]
    rng.shuffle(ends)
    checks = [ends[i:i + 6]
              for i in range(0, 3 * n, 6)]
    while True:
        met, bad = set(), []
        for i, c in enumerate(checks):
            pairs = {(u, v) for u in c
                     for v in c if u < v}
            if len(pairs) < 15 or pairs & met:
                bad.append(i)
            met |= pairs
        if not bad:
            return checks
        # swap out the bad spots
        for i in bad:
            a, b = rng.randrange(6), rng.randrange(6)
            k = rng.randrange(len(checks))
            c = checks[k]
            checks[i][a], c[b] = c[b], checks[i][a]


def solve(checks):
    """-> {dependent bit: equation that sets it}"""
    rows = {}
    for c in checks:
        row = sum(1 << v for v in c)
        for v, r in rows.items():
            if row >> v & 1:
                row ^= r
        if row:
            v = row.bit_length() - 1
            for u, r in rows.items():
                if r >> v & 1:
                    rows[u] = r ^ row
            rows[v] = row
    return rows


def encode(body, rows, n):
    """Message in the free bits; the rest follow"""
    free = [v for v in range(n) if v not in rows]
    x = sum(b << v for v, b in zip(free, body))
    for v, row in rows.items():
        x |= ((x & row).bit_count() & 1) << v
    return [x >> v & 1 for v in range(n)]


from math import atanh, tanh


def gossip(checks, L, rounds=60):
    """Pass confidence L -> (bits, rounds, solved?)"""
    L = list(L)
    told = [[0.0] * 6 for _ in checks]
    for turn in range(1, rounds + 1):
        for c, old in zip(checks, told):
            t = [tanh((L[v] - m) / 2) or 1e-12
                 for v, m in zip(c, old)]
            whole = 1.0
            for x in t:
                whole *= x
            for i, v in enumerate(c):
                x = min(max(whole / t[i], -1 + 1e-12),
                        1 - 1e-12)
                new = 2 * atanh(x)
                L[v] += new - old[i]
                old[i] = new
        bits = [int(x < 0) for x in L]
        if not any(sum(bits[v] for v in c) % 2
                   for c in checks):
            return bits, turn, True
    return bits, rounds, False
