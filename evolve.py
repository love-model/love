"""Darwin-type evolution of Rule 110 CELs in the Love Model."""
import hashlib
import random

N, STEPS = 14, 5
GENE_TTL = 2 * STEPS + 2 * (N - 1) + 2  # just enough for one cycle
FOUNDER = [int(b) for b in "00010011011111"]


def mutation_site(lineage):  # deterministic (A1): read from ancestry
    return hashlib.sha256(bytes(lineage)).digest()[0] % N


def offspring(score, select):
    return max(0, min(3, score - 6)) if select else 2


def run(generations, select, order_seed=0):
    rng = random.Random(order_seed)
    S, todo, done, scores = {}, [], set(), {}

    def birth(key, val, depth):
        cell, kind, step, i = key
        S[key] = (val, depth, GENE_TTL)
        if kind == "r":  # RNA: genes (step 0) and Rule 110 products
            if step < STEPS:
                todo.extend((cell, "r", step + 1, (i + d) % N) for d in (-1, 0, 1))
            else:        # sum the phenotype along the ring
                todo.append((cell, "sum", 0, max(i, 1)))
        elif kind == "sum" and i < N - 1:
            todo.append((cell, "sum", 0, i + 1))
        if len(cell) < generations:
            if kind == "r" and step == 0:
                todo.append((cell, "div", 0, i))
            elif kind == "sum" and i == N - 1:
                todo.extend((cell, "div", 0, j) for j in range(N))

    for i, bit in enumerate(FOUNDER):
        birth(((), "r", 0, i), bit, 0)

    while todo:
        k = todo.pop(rng.randrange(len(todo)))  # any order
        cell, kind, step, i = k
        if kind == "r":    # (left, right, observer = centre)
            keys = [(cell, "r", step - 1, (i + d) % N) for d in (-1, 1, 0)]
        elif kind == "sum":
            prev = (cell, "r", STEPS, 0) if i == 1 else (cell, "sum", 0, i - 1)
            keys = [prev, (cell, "r", STEPS, i)]
        else:              # (gene, product, observer = total)
            keys = [(cell, "r", 0, i), (cell, "r", STEPS, i), (cell, "sum", 0, N - 1)]
        if k in done or not all(q in S for q in keys):
            continue
        done.add(k)
        x = [S[q] for q in keys]
        born = 2 + max(d for _, d, _ in x)  # ignition, then birth
        if any(born > d + ttl for _, d, ttl in x):
            continue                        # A3: too late, someone is dead
        v = [val for val, _, _ in x]
        if kind == "r":
            birth(k, (110 >> (v[0] * 4 + v[2] * 2 + v[1])) & 1, born)
        elif kind == "sum":
            birth(k, v[0] + v[1], born)
        else:
            scores[cell] = v[2]
            for j in range(offspring(v[2], select)):
                child = cell + (j,)
                flip = j > 0 and i == mutation_site(child)  # child 0 is exact
                birth((child, "r", 0, i), v[0] ^ flip, born)
    # score the last generation
    for (cell, kind, _, i), (val, _, _) in S.items():
        if kind == "sum" and i == N - 1:
            scores[cell] = val
    return S, scores


if __name__ == "__main__":
    assert all(run(4, True, n)[0] == run(4, True, 0)[0] for n in range(1, 20))
    for select in (True, False):
        scores = run(7, select)[1]
        print("selection" if select else "control (no selection)")
        for g in range(8):
            s = [v for c, v in scores.items() if len(c) == g]
            if s:
                print(f"  gen {g}: {len(s):5d} CELs, mean score {sum(s)/len(s):.2f}, max {max(s)}")
