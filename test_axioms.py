"""Predictions that follow from the axioms, checked on evolve.py."""
import random

import evolve as e

real_random, real_site = random.Random, e.mutation_site
baseline = e.run(6, True, 0)[0]


def schedule(pick):
    class Order:
        def __init__(self, _): pass
        def randrange(self, n): return pick(n)
    return Order


# A1 + A2: the result does not depend on the order of events
assert all(e.run(6, True, s)[0] == baseline for s in range(1, 30))
print("PASS A1+A2: 29 random orders")

# A5: extreme but fair orders (newest first, oldest first) agree on finite runs
for pick in (lambda n: n - 1, lambda n: 0):
    e.random.Random = schedule(pick)
    assert e.run(6, True)[0] == baseline
e.random.Random = real_random
print("PASS A5: newest-first and oldest-first orders")

# A2: a changed gene reaches at most one cell further per Rule 110 step
founder = list(e.FOUNDER)
base = e.run(0, True)[0]
for j in range(e.N):
    e.FOUNDER = [b ^ (i == j) for i, b in enumerate(founder)]
    for key, subject in e.run(0, True)[0].items():
        _, kind, step, i = key
        if kind == "r" and subject[0] != base[key][0]:
            assert min((i - j) % e.N, (j - i) % e.N) <= step
e.FOUNDER = founder
print("PASS A2: light cone, all 14 single-gene changes")

# A3: one tick less than the life cycle ends the lineage
ttl = e.GENE_TTL
for value, expected in ((ttl, True), (ttl - 1, False)):
    e.GENE_TTL = value
    assert any(key[0] for key in e.run(2, False)[0]) == expected
e.GENE_TTL = ttl
print(f"PASS A3: daughters at TTL {ttl}, none at {ttl - 1}")

# Negative control: break A1 and order independence must fail
results = []
for s in (0, 1):
    shared = real_random(7)
    e.mutation_site = lambda lineage: shared.randrange(e.N)
    results.append(e.run(6, True, s)[0])
e.mutation_site = real_site
assert results[0] != results[1]
print("PASS control: impure mutation makes results depend on order")
