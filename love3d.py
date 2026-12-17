"""Love Model on a 3D torus, simulated with no global clock."""
import random

N, T = 5, 4  # side length (must be >= 5) and number of generations
AXES = {"h": (1, 0, 0), "v": (0, 1, 0), "z": (0, 0, 1)}


def rule(w, c, e, n, s, u, d):
    r110 = (0b01101110 >> (w * 4 + c * 2 + e)) & 1
    return r110 ^ n ^ s ^ u ^ d


def shift(p, axis, step):
    return tuple((a + step * b) % N for a, b in zip(p, AXES[axis]))


def parents(kind, t, p):
    if kind in AXES:  # context (low neighbor, high neighbor, no observer)
        return [("cell", t, shift(p, kind, -1)), ("cell", t, shift(p, kind, 1))]
    if kind == "m":   # context (H, V, no observer)
        return [("h", t, p), ("v", t, p)]
    # next cell: context (M, Z, old center as observer)
    return [("m", t - 1, p), ("z", t - 1, p), ("cell", t - 1, p)]


def children(kind, t, p):
    if kind == "cell" and t < T:
        yield ("cell", t + 1, p)
        for axis in AXES:
            for step in (-1, 1):
                yield (axis, t, shift(p, axis, step))
    elif kind in "hv":
        yield ("m", t, p)
    elif kind in "mz":
        yield ("cell", t + 1, p)


CELLS = [(x, y, z) for z in range(N) for y in range(N) for x in range(N)]


def run(seed, order_seed):
    rng = random.Random(order_seed)
    S, todo = {}, []

    def birth(key, val):
        S[key] = val
        todo.extend(children(*key))

    for p in CELLS:
        birth(("cell", 0, p), seed[p])

    while todo:
        k = todo.pop(rng.randrange(len(todo)))  # any order
        need = parents(*k)
        if k in S or not all(q in S for q in need):
            continue
        v = [S[q] for q in need]
        if k[0] == "cell":
            ((we, ns), ud, c) = v
            birth(k, rule(we[0], c, we[1], *ns, *ud))
        else:
            birth(k, tuple(v))
    return [{p: S["cell", t, p] for p in CELLS} for t in range(T + 1)]


def synchronous(g):
    out = [g]
    for _ in range(T):
        g = {p: rule(g[shift(p, "h", -1)], g[p], g[shift(p, "h", 1)],
                     *(g[shift(p, a, s)] for a in "vz" for s in (-1, 1)))
             for p in CELLS}
        out.append(g)
    return out


if __name__ == "__main__":
    for trial in range(100):
        r = random.Random(trial)
        g = {p: r.randint(0, 1) for p in CELLS}
        assert run(g, trial * 7 + 1) == synchronous(g)
    print("100 random grids, random event orders: all match synchronous")
