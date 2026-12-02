"""One random small input for the seed in argv[1]."""
import random
import sys

r = random.Random(int(sys.argv[1]))
n = r.randint(1, 8)
pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
r.shuffle(pairs)
m = r.randint(0, len(pairs))
print(n, m)
for a, b in pairs[:m]:
    if r.random() < 0.5:
        a, b = b, a
    print(a, b, r.randint(1, 1000 if r.random() < 0.3 else 9))
