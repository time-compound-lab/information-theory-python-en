"""Chapter 2: Mutual Information: How Much Does One Letter Tell You about the Next?

Run: python3 ch02.py
"""
from info import entropy

table = {("rain", "umb"): 0.24,
         ("rain", "none"): 0.06,
         ("sun", "umb"): 0.07,
         ("sun", "none"): 0.63}


def margin(joint, i):
    """The table's totals (i=0 rows, i=1 columns)"""
    out = {}
    for pair, p in joint.items():
        out[pair[i]] = out.get(pair[i], 0) + p
    return out


def H(joint):
    return entropy(joint.values())


hx, hy = H(margin(table, 0)), H(margin(table, 1))
left = 0
for y, py in margin(table, 1).items():
    row = [p / py for (_, b), p in table.items()
           if b == y]
    left += py * entropy(row)
print(f"H(X) = {hx:.3f}  H(X|Y) = {left:.3f}")
print(f"I(X;Y) = {hx - left:.3f} bits")


import re
from info import shares

alice = open("text/alice.txt").read()
alice = alice.lower()
alice = re.sub("[^a-z]+", " ", alice)


def mutual(xs, ys):
    """Apparent mutual information of two sequences"""
    both = [*zip(xs, ys)]
    return (entropy(shares(xs).values())
            + entropy(shares(ys).values())
            - entropy(shares(both).values()))


h1 = entropy(shares(alice).values())
print(len(alice), "letters,",
      round(h1, 3), "bits each")
for d in (1, 2, 3, 5, 10, 20, 50, 100, 1000):
    seen = mutual(alice, alice[d:])
    print(f"{d:5} apart  {seen:.4f}")


import random

rng = random.Random(2)
print("  pairs   apparent    formula")
for n in (100, 1000, 10000, 100000):
    xs = rng.choices(range(27), k=n)
    ys = rng.choices(range(27), k=n)
    guess = 26 * 26 / (2 * n * 0.6931)
    print(f"{n:7} {mutual(xs, ys):10.4f}",
          f"{guess:10.4f}")


def floor(xs, ys, times=5):
    """What is left after shuffling (average)"""
    total = 0
    for _ in range(times):
        total += mutual(xs, rng.sample(ys, len(ys)))
    return total / times


print("apart  apparent  by chance  difference")
for d in (1, 2, 5, 10, 20, 50, 1000):
    ys = alice[d:]
    seen = mutual(alice, ys)
    by_luck = floor(alice, ys)
    print(f"{d:5} {seen:9.4f} {by_luck:10.4f}",
          f"{seen - by_luck:10.4f}")


def kind(c):
    if c == " ":
        return "space"
    return "vowel" if c in "aeiou" else "consonant"


prev, now = alice, alice[1:]
rough = [kind(c) for c in prev]
seen_all = mutual(prev, now)
left_over = mutual(rough, now)
print(f"{seen_all:.4f} from the letter itself")
print(f"{left_over:.4f} from its kind")
lost = 1 - left_over / seen_all
print(f"{lost:.0%} lost in processing")
