"""Chapter 4: Code Trees: Short Codewords Are on a Budget

Run: python3 ch04.py
"""
from info import codes


def spent(lengths):
    """Total budget spent (the Kraft sum)"""
    return sum(2 ** -l for l in lengths)


print(codes({"A": 1, "B": 2, "C": 3, "D": 3}))
print("spent", spent([1, 2, 3, 3]))
print("the code that failed", spent([1, 1, 2, 2]))


def two_readings(words):
    """A string that reads two ways, or None"""
    todo = [(a[len(b):], a)
            for a in words for b in words
            if a != b and a.startswith(b)]
    met = set()
    # each item: a tail, and the string so far
    while todo:
        tail, text = todo.pop(0)
        for w in words:
            if w == tail:
                return text
            if tail.startswith(w):
                new = tail[len(w):], text
            elif w.startswith(tail):
                rest = w[len(tail):]
                new = rest, text + rest
            else:
                continue
            if new[0] not in met:
                met.add(new[0])
                todo.append(new)


for words in (["0", "1", "01", "10"],
              ["0", "01", "011"],
              ["0", "10", "110", "111"],
              ["01", "1", "011", "10"]):
    print(*words, "spent", spent(map(len, words)),
          "->", two_readings(words))


from itertools import product


def count_good(lengths):
    pools = [[*map("".join, product("01", repeat=l))]
             for l in lengths]
    good = total = 0
    for words in product(*pools):
        total += 1
        good += (len(set(words)) == len(words)
                 and two_readings(words) is None)
    return good, total


print("lengths          spent  usable")
for ls in ((1, 2, 3, 3), (2, 2, 2, 2), (1, 2, 2, 3),
           (1, 1, 3, 3), (2, 2, 2, 2, 3)):
    good, total = count_good(ls)
    print(f"{str(ls):15} {spent(ls):6}",
          f" {good} of {total}")


from info import kl
from math import ceil, log2

ps = [0.4, 0.3, 0.2, 0.1]
ls = [ceil(-log2(p)) for p in ps]
K = spent(ls)
mean = sum(p * l for p, l in zip(ps, ls))
q = [2 ** -l / K for l in ls]
H = -sum(p * log2(p) for p in ps)
print("lengths", ls, "spent", K)
print(f"mean {mean:.3f} = H {H:.3f}")
print(f"+ wrong claims {kl(ps, q):.3f}")
print(f"+ unspent budget {-log2(K):.3f}")
