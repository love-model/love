### ❤️ Model + Rule 110:
Timeless Relational Computation
---

A minimal, concise specification and architectural overview of **Love Model**—a generative relational system without global time—instantiated with **Rule 110** to form an asynchronous, Turing-complete computation graph (causal DAG).

---

## Core Concepts

### Love Model
A generative relational system operating without a global clock, built around immutable entities and local causal history:

* **Entities & Contexts:**
  * $S$: set of immutable **Subjects**, each with a finite or infinite lifetime ($s \in S$).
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
  * **A3 (Mortality):** Each Subject $x$ gets $\mathrm{ttl}(x) \in \mathbb{N} \cup \{\infty\}$, fixed at birth by $F$ or $G$ (given directly for $S_0$). Its birth depth $d(x)$ is the depth of its birth event ($0$ for $S_0$). An event at depth $d_e$ in $k = (a, b, o)$ can occur only if $d_e \le d(x) + \mathrm{ttl}(x)$ for every Subject $x \in \{a, b, o\} \setminus \{\emptyset\}$. A dead Subject takes part in no new events; recorded history and identifiers are kept.
  * **A4 (Identity):** A newborn Subject's identifier is $\mathrm{id} = (k, \text{birth\_number}, \text{position})$.
  * **A5 (Fairness / Justice):** An event that becomes enabled and remains enabled eventually occurs ($\Diamond \Box\,\mathrm{Enabled}(e, k) \implies \Box \Diamond\,\mathrm{Occurs}(e, k)$).

* **Consequences:**
  * Events in distinct contexts commute; execution order across independent contexts does not alter the outcome.
  * History forms a **causal DAG** (directed acyclic graph).
  * Lifetime is counted in depth, not in clock time, so death does not depend on execution order.
  * **Tick** = one event; **depth** = longest causal chain.
  * A faded context can reignite if updated $h(k)$ makes $L = \mathrm{SUB}$.

---

### Bio Interpretation
An analogy for reading the model, not a claim about real biochemistry.

* `OBJ`: remembers only (**RNA**).
* `SUB`: eligible to generate (**RNA product, replicator**).
* **CEL**, the Cell (family): a productive group of configured `OBJ` and `SUB` contexts that can stably produce copies of itself (CELs).

A "copy" means the same pattern of contexts and relations built from new Subjects; by A4 no two Subjects are identical. A CEL that reproduces this way is not yet constructed: it needs concrete $S_0$, $L$, $F$ and $G$.

---

### A CEL on Rule 110
`python3 cel110.py` runs a CEL with a ring of 14 genes. Contexts $(L, R, C)$ apply Rule 110 for 5 steps; then each context $(\text{gene}, \text{product})$ gives birth to the two daughters' genes. With these settings a lineage survives only if gene TTL $\ge 2 \cdot 5 + 2 = 12$ and product TTL $\ge 2$.

Rule 110 sets the CEL's development, not the copying: daughters receive exact gene copies from the birth function, so there is no variation or selection.

---

### Darwin-type Evolution
`python3 evolve.py` adds three things to the CEL:

* **Heredity:** daughters receive the mother's genes.
* **Variation:** daughter 0 is exact; each other daughter has one gene flipped, at a site fixed by its ancestry.
* **Selection:** the score is the number of ones in the Rule 110 product. A CEL has $\min(3, \max(0, \mathrm{score} - 6))$ daughters.

Over 7 generations from 40 random founders, 16 lineages died out under selection. In all 24 survivors the final mean score was higher than in a control where every CEL has 2 daughters (on average 8.42 vs 7.50; this compares only founders whose lineage survived).

The fitness rule is chosen by us, not emergent, and CELs do not compete for resources.

---

### Predictions and Tests
`python3 test_axioms.py`

| Axioms | Prediction | Test on the evolving CEL |
|---|---|---|
| A1, A2 | Event order does not change the result | 29 random orders agree |
| A2 | Influence spreads at most one cell per Rule 110 step | each single-gene change stays in its light cone |
| A3 | A lineage ends if TTL is shorter than its life cycle | daughters at TTL 38, none at 37 |
| A5 | Fair orders reach the same finite history | newest-first and oldest-first agree |

As a negative control, making mutation depend on call order (breaking A1) makes results differ.

These tests check the code; they do not prove the claims for all inputs. A4 is not tested, because the code does not store full nested identifiers. A5 concerns unending runs and cannot be established by finite tests.

---

### Rule 110
The simplest known one-dimensional elementary cellular automaton proven **Turing-complete** (Matthew Cook, 2004).

* **Transition Rule:** A center cell updates from neighbor triple $(L, C, R)$ (left, center, right) according to:
  $$\mathrm{Rule110}(L, C, R) = (C \lor R) \land \neg(L \land C \land R)$$
  Binary output table from `(1,1,1)` down to `(0,0,0)`: `01101110` ($= 110_{10}$).
* **Dynamics:** Asymmetric local transitions produce a periodic background ("ether") supporting propagating **gliders** whose collisions act as logic gates, enabling universal computation.

---

## Genesis: Love + Rule 110

Combining **Rule 110** with **Love Model** pairs universal computation with asynchronous, clockless execution:

* **Rule 110** provides universal logical expressiveness.
* **Love Model** eliminates global time—replacing synchronized time steps with causal dependencies ($\prec$) and mortal Subjects in a **causal DAG**.
* In a structural instantiation (without external value labels), cell bits and neighborhood adjacency are encoded directly in Subject identifiers $\mathrm{id}(s) = (k, n, p)$ and birth tuple cardinality, letting independent branches advance asynchronously while converging on the same causal computation structure.

---

## Parameters to Configure

To run or implement a concrete simulation, specify:
1. Initial set of Subjects $S_0$.
2. Pure transition rule $L(a, b, o, h(k))$.
3. Birth functions $F(a, b, h)$ (for $o = \emptyset$) and $G(a, b, o, h)$ (for $o \in S$).
