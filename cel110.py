"""CEL on Rule 110 in the Love Model: mortal Subjects, no global clock."""
import random
from collections import namedtuple

N, STEPS, GENERATIONS = 14, 5, 3
# cell = lineage of the CEL; step 0 = gene (RNA), step > 0 = RNA product
Subject = namedtuple("Subject", "cell step pos bit depth ttl")


def run(genome, gene_ttl, product_ttl, order_seed):
    rng = random.Random(order_seed)
    S, todo = {}, []  # S: (cell, step, pos) -> Subject

    def birth(cell, step, pos, bit, depth):
        ttl = gene_ttl if step == 0 else product_ttl
        S[cell, step, pos] = Subject(cell, step, pos, bit, depth, ttl)
        if step < STEPS:  # offer Rule 110 contexts
            todo.extend((cell, step + 1, (pos + d) % N) for d in (-1, 0, 1))
        if step in (0, STEPS) and len(cell) < GENERATIONS:
            todo.append((cell, "divide", pos))

    for i, bit in enumerate(genome):
        birth("", 0, i, bit, 0)

    done = set()
    while todo:
        k = todo.pop(rng.randrange(len(todo)))  # any order
        cell, step, i = k
        if step == "divide":
            keys = [(cell, 0, i), (cell, STEPS, i)]  # (gene, product, -)
        else:                                        # (left, right, observer)
            keys = [(cell, step - 1, (i + d) % N) for d in (-1, 1, 0)]
        if k in done or not all(q in S for q in keys):
            continue
        done.add(k)
        x = [S[q] for q in keys]
        ignition = 1 + max(s.depth for s in x)
        born = ignition + 1
        if any(born > s.depth + s.ttl for s in x):
            continue  # A3: someone dies before the birth can occur
        if step == "divide":
            for daughter in "01":
                birth(cell + daughter, 0, i, x[0].bit, born)
        else:
            left, right, centre = (s.bit for s in x)
            bit = (110 >> (left * 4 + centre * 2 + right)) & 1
            birth(cell, step, i, bit, born)
    return S


def complete_cels(S, generation):
    cells = {s.cell for s in S.values() if len(s.cell) == generation}
    return sum(all((c, 0, i) in S for i in range(N)) for c in cells)


if __name__ == "__main__":
    genome = [int(b) for b in "00010011011111"]  # Rule 110 ether tile
    need = 2 * STEPS + 2
    for gene_ttl, product_ttl in [(need, 2), (need - 1, 2), (need, 1)]:
        S = run(genome, gene_ttl, product_ttl, 0)
        assert all(run(genome, gene_ttl, product_ttl, n) == S
                   for n in range(1, 50))
        print(f"gene TTL {gene_ttl}, product TTL {product_ttl}: CELs",
              [complete_cels(S, g) for g in range(GENERATIONS + 1)])
