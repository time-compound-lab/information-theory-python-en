"""Chapter 11: Hamming Codes: A Trick That Catches One Lie

Run: python3 ch11.py
"""
def broken(word):
    """XOR of the positions of the 1s; 0 is good"""
    out = 0
    for place, bit in enumerate(word, 1):
        if bit:
            out ^= place
    return out


def protect(four):
    """Put 4 bits at 3, 5, 6, 7; work out the rest"""
    a, b, c, d = four
    word = [0, 0, a, 0, b, c, d]
    s = broken(word)
    # positions 1, 2, 4 balance the books
    for i in range(3):
        word[(1 << i) - 1] = s >> i & 1
    return word


sent = protect([1, 0, 1, 1])
print("sent    ", sent, "check", broken(sent))
got = sent[:]
# damage position 5
got[5 - 1] ^= 1
print("received", got, "check", broken(got))


cards = [[x for x in range(16)
          if protect([x >> 3 & 1, x >> 2 & 1,
                      x >> 1 & 1, x & 1])[j]]
         for j in range(7)]
for j, card in enumerate(cards, 1):
    print(f"Card {j}:", *card)


def reveal(answers):
    """7 answers -> (number, which one was a lie)"""
    word = answers[:]
    lie = broken(word)
    if lie:
        word[lie - 1] ^= 1
    return int("".join(map(str, (
        word[2], word[4], word[5], word[6]))), 2), lie


def play(x, lie):
    answers = [int(x in card) for card in cards]
    if lie:
        answers[lie - 1] ^= 1
    return reveal(answers)


print(all(play(x, lie) == (x, lie)
          for x in range(16) for lie in range(8)))


from itertools import combinations, product

words = [protect(f)
         for f in product((0, 1), repeat=4)]
pairwise = min(sum(a != b for a, b in zip(u, v))
               for u, v in combinations(words, 2))
lightest = min(sum(w) for w in words if any(w))
print("smallest over all pairs", pairwise)
print("fewest 1s in a codeword", lightest)


import random

rng = random.Random(11)


def blocks_lost(p, tries=100000):
    """Share of blocks and message bits left wrong"""
    lost = wrong = 0
    for _ in range(tries):
        word = [int(rng.random() < p)
                for _ in range(7)]
        # we sent all 0s
        s = broken(word)
        if s:
            word[s - 1] ^= 1
        lost += any(word)
        wrong += word[2] + word[4] + word[5] + word[6]
    return lost / tries, wrong / tries / 4


print("    p  blocks formula message bits")
for p in (0.001, 0.01, 0.05, 0.11, 0.3):
    lost, wrong = blocks_lost(p)
    f = 1 - (1 - p) ** 7 - 7 * p * (1 - p) ** 6
    print(f"{p:5} {lost:.5f} {f:.5f} {wrong:.5f}")


sent = protect([1, 0, 1, 1])
got = sent[:]
# damage two positions
for place in (3, 6):
    got[place - 1] ^= 1
s = broken(got)
print(f"check says position {s} is damaged")
got[s - 1] ^= 1
print("repaired", got)
print("original", sent)
print("places that differ:",
      sum(a != b for a, b in zip(got, sent)))
print("check again:", broken(got))


def check8(word):
    s, odd = broken(word[:7]), sum(word) % 2
    if odd:
        return "one error, can fix"
    if s:
        return "two errors, hands off"
    return "all fine"


eight = protect([1, 0, 1, 1])
eight.append(sum(eight) % 2)
seen = {}
for n in (0, 1, 2):
    for places in combinations(range(8), n):
        got = eight[:]
        for q in places:
            got[q] ^= 1
        key = n, check8(got)
        seen[key] = seen.get(key, 0) + 1
for (n, says), times in seen.items():
    print(f"{n} damaged -> {says} ({times} of them)")
