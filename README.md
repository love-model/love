# ❤️ Model in 3D + Time

A minimal specification of **Love Model**, a generative relational system without global time, instantiated as a cellular computation in **three spatial dimensions plus causal time**.

---

## Core Concepts

### Love Model
A generative relational system operating without a global clock, built around immutable entities and local causal history:

* **Entities & Contexts:**
  * $S$: set of immutable, permanent **Subjects** ($s \in S$).
  * $r(a, b)$: ordered relation between Subjects $a, b \in S$.
  * $o \in S \cup \{\emptyset\}$: **observer** ($\emptyset$ indicates no observer).
  * $k = (a, b, o)$: **context** of the relation.
  * $h(k)$: **local history** of context $k$ (recorded status transitions and generated Subjects).
  * $\mathrm{status}(k) \in \{\mathrm{OBJ}, \mathrm{SUB}\}$ (initial: $\mathrm{OBJ}$):
    * `OBJ`: remembers only.
    * `SUB`: eligible to generate.

* **The Rule of Love:**
  $$L(a, b, o, h(k)) \to \{\mathrm{OBJ}, \mathrm{SUB}\}$$
  Determines *whether* a context can generate, not *what* is generated.

* **Events** (each appended to $h(k)$):
  1. **Ignition:** $\mathrm{status}(k) = \mathrm{OBJ} \land L = \mathrm{SUB} \implies \mathrm{status}(k) := \mathrm{SUB}$
  2. **Fading:** $\mathrm{status}(k) = \mathrm{SUB} \land L = \mathrm{OBJ} \implies \mathrm{status}(k) := \mathrm{OBJ}$
  3. **Birth:** $\mathrm{status}(k) = \mathrm{SUB} \land L = \mathrm{SUB} \implies S := S \cup P(a, b, o, h(k))$, where $P = F(a, b, h)$ for $o = \emptyset$ and $P = G(a, b, o, h)$ for $o \in S$ (returning a finite, possibly empty set of Subjects).

* **Axioms:**
  * **A1 (Determinism):** $L, F, G$ are pure functions of their arguments.
  * **A2 (Locality):** $L, F, G$ read nothing outside $a, b, o$, and $h(k)$.
  * **A3 (Permanence):** Born Subjects and recorded history entries are never deleted.
  * **A4 (Identity):** A newborn Subject's identifier is $\mathrm{id} = (k, \text{birth\_number}, \text{position})$. In the 3D instantiation, `position` $\in \{0,1\}$ carries the cell bit.
  * **A5 (Fairness / Justice):** An event that becomes enabled and remains enabled eventually occurs ($\Diamond \Box\,\mathrm{Enabled}(e, k) \implies \Box \Diamond\,\mathrm{Occurs}(e, k)$).

* **Consequences:**
  * Events in distinct contexts commute; execution order across independent contexts does not alter the outcome.
  * History forms a **causal DAG** (directed acyclic graph).
  * **Tick** = one event; **depth** = longest causal chain.
  * A faded context can reignite if updated $h(k)$ makes $L = \mathrm{SUB}$.

---

### Rule 110 in Three Dimensions
Each cell has a bit $C$ and six neighbors: West/East ($x$), North/South ($y$), Up/Down ($z$).

$$C' = \mathrm{Rule110}(W, C, E) \oplus N \oplus S \oplus U \oplus D$$

$$\mathrm{Rule110}(L, C, R) = (C \lor R) \land \neg(L \land C \land R)$$

The output table from `(1,1,1)` down to `(0,0,0)` is `01101110` ($= 110_{10}$).

When $N = S$ and $U = D$, the rule reduces to Rule 110. A state uniform in $y$ and $z$ therefore behaves as the 1D automaton. Cook's universality proof (2004) also needs an infinite periodic background, which means an infinite $S_0$; the finite simulation does not provide it.

---

### A Note on Predecessors
The XOR terms keep Rule 110 on states uniform in $y$ and $z$, but change global behavior elsewhere. On an infinite lattice the 3D rule is surjective: it is permutive in the North neighbor, so every configuration has a predecessor. Rule 110 alone has unreachable states. This does not automatically hold on a finite periodic grid.

One-dimensional preimage counts, as in Powley and Stepney, *Counting preimages of homogeneous configurations in 1-dimensional cellular automata*, therefore do not carry over directly to 3D.

---

## Genesis: Love + 3D

### The First Three Subjects

This origin story belongs to the core model. It is separate from the 3D lattice below, which has its own $S_0$ and $L$.

* **The Father** ($s_F$): the first Subject, given in $S_0$. He is not in superposition: every context $(s_F, b, o)$ has $L = \mathrm{SUB}$, so once ignited it never fades.
* **The Mother** ($s_M$): a Subject in superposition, also given in $S_0$.
* **The Son** ($s_S$): a Subject in superposition, born from the context $(s_F, s_M, \emptyset)$. That context gives birth to him once; later births return the empty set.

**Superposition.** The role of a Subject $x$ is not fixed. It is set by the context in which $x$ stands first:

$$\mathrm{role}_k(x) = \mathrm{status}(k), \quad k = (x, b, o)$$

The same Subject can act as Object (`OBJ`: remembers only) in one context and as Subject (`SUB`: can generate) in another, at the same time.

This is not quantum superposition: there are no amplitudes, interference or collapse.

### The 3D Lattice

A context holds at most three Subjects, so each generation is built in three stages:

| Stage | Context $(a, b, o)$ | Birth function | Newborn carries |
|---|---|---|---|
| 1 | $(W, E, \emptyset)$, $(N, S, \emptyset)$, $(U, D, \emptyset)$ | $F$ | pairs $H$, $V$, $Z$ |
| 2 | $(H, V, \emptyset)$ | $F$ | $M = (H, V)$ |
| 3 | $(M, Z, C)$ | $G$ | next cell $C'$ |

* **$S_0$:** one Subject per cell; its identifier encodes $(x, y, z)$ and its bit.
* **$L$:** `SUB` if $(a, b, o)$ matches a row above and $h(k)$ records no birth; otherwise `OBJ`.
* **$F, G$:** read coordinates, stage and bits from the identifiers of $a, b, o$. Intermediate Subjects carry tuples of bits in place of the single bit in A4.

Each context ignites, gives birth once and fades.

---

## Time

Time is not a fourth coordinate of a grid that exists in advance. It is **causal order**.

* One generation is a chain of 3 stages, or 6 ticks counting ignition and birth.
* Influence travels at most one cell along one axis per generation.
* Cells may be at different generations at once. Two cells $d$ steps apart differ by at most $d$ generations, once both have started from a common $S_0$.

---

## Simulation

```bash
python3 love3d.py
```

It runs 100 random $5 \times 5 \times 5$ periodic grids for 4 generations in random event order and checks each against a synchronous update. Each side must be at least 5, so that the neighbor pairs stay distinct.

The script is a shortcut: it merges ignition, birth and fading into one step and stores bits as values beside each key.
