# Version 2.0 Empirical Discovery Report — Part I: Persistent Homology, Conceptual Loops & Topological Refusals

**Engine:** [`lab/v2_discovery.py`](v2_discovery.py) (`homology` subcommand — exact $\mathbb{Z}_2$ Vietoris–Rips $H_0$ & $H_1$ boundary reduction in pure NumPy)  
**Source Manifold:** [`lab/monolith_embeddings.safetensors`](monolith_embeddings.safetensors) (`1,287 × 384`, `BAAI/bge-small-en-v1.5`, `SHA-256: a87897d22a27c713...`)  
**Companion Calibration Basis:** [`lab/pulsar_map.json`](pulsar_map.json) (`64` Stratum 0 Geometry A & Constitutional Boundary anchors)  
**Runtime:** `0.65s` on local CPU (`42,951` exact triangles on the 201-chunk monograph manifold)

---

## 1. Five Empirical Discoveries From Exact $\mathbb{Z}_2$ Persistent Homology

Dropping the global cone center ($\tilde{x}_i = \frac{x_i - \mu}{\|x_i - \mu\|}$) and computing exact Vietoris–Rips persistent homology ($H_0$ connected components and $H_1$ 1-dimensional loops/voids) over chordal distances $d_{ij} = \sqrt{2(1 - \tilde{x}_i \cdot \tilde{x}_j)}$ surfaced five striking structural signatures:

### Discovery 1 — The Two Grand Dialectical Loops ($H_1$) of the Monograph
Across all `139` finite closed loops in the 201-chunk monograph, the **two longest-lived topological rings** are not random clusters—they literally trace the conceptual spine of the book:

1. **Loop #1 (`birth = 1.0420 → death = 1.2545`, lifetime `0.2125`, ratio `1.20×`, 11 nodes):**
   * **Ring:** `[01] Husserl & Origin of Geometry → [05] Riemann Proof → [09] Beyond 1D Aperture → [08] Synchronic/Diachronic Projections → [07] Closing the Circle (Husserl & Positive Geometry) → [01]`
   * **Birth Bridge:** `[01] 1. Husserl and the Origin of Geometry (1962)` ↔ `[07] 4. Closing the Circle: Husserl, Positive Geometries...`
   * **What Closes the Void (Killer Triangle):** `[01] / [05]` (*Husserl’s Origin of Geometry* meeting *the Riemann Proof’s Horizon of Non-Reactivation*).
2. **Loop #2 (`birth = 1.1314 → death = 1.3207`, lifetime `0.1892`, ratio `1.17×`, 9 nodes):**
   * **Ring:** `[02] Polytopes & Topological Invariants → [14] Geometry Without a Center → [07] Geometric Turn → [03] Jameson’s Real → [00] Frogner Park Bridge → [02]`
   * **Birth Bridge:** `[02] 1. Polytopes and Topological Invariants` ↔ `[00] II. The Bridge and the Mechanics of Positive Geometry`
   * **What Closes the Void (Killer Triangle):** **`[01] 2. The Rupture of the Center (1966)`!**
   * *Structural Meaning:* Persistent homology independently discovered that your monograph forms a 9-node topological ring wrapping around an empty center—connecting Positive Geometry, Geometry Without a Center, Jameson’s Real, and Frogner Park—whose exact interior void is closed by **Derrida’s 1966 *Rupture of the Center***!

---

### Discovery 2 — Two Unclosed Structural Voids (Exactly Where Version 2.0 Begins!)
Only **two essential $H_1$ voids** survived unclosed past the filtration cutoff (`eps_max = 1.3676`) across the entire v1.0 monograph—and **both span the exact gap between Chapter XIII (*The Cognitive Ecology*) and the Prologue (*Frogner Park*)**:

* **Void #1 (`birth = 1.3439`, unclosed):** `[13] Bandwidth Is Not Dimension` ↔ `[00] Frogner Park: The Morning After the Crowd` (`[13] → [04] → [03] → [00]`)
* **Void #2 (`birth = 1.3447`, unclosed):** `[13] Five Hard Walls of Jameson’s Real` ↔ `[00] Frogner Park: The Wheel of Life and the Invariant`

In `v1.0`, Chapter XIII was still largely prospective planetary swarm theory, leaving an open topological gap separating abstract swarm scaling from concrete, embodied lived reality. Version 2.0—anchoring the cognitive ecology in Anthropic’s **43,000-agent telemetry**, the **Physical Microscope wall**, and *Silent Earth*’s **Kyiv solar basement**—directly enters that unclosed void.

---

### Discovery 3 — Geometry A and Geometry B Exhibit Distinct Topological Textures
Comparing matched random samples of **$N = 180$ centered chunks** each from **Geometry A** (`posgeom` Positive Geometry & GDL arXiv PDFs + Ch. II) vs. **Geometry B** (monograph philosophy chapters excluding Ch. II):

| Persistent Homology Metric ($N = 180$ each) | Geometry A (Math / PosGeom / GDL) | Geometry B (Philosophy / Monograph) | Structural Interpretation |
| :--- | :---: | :---: | :--- |
| **$H_0$ Mean Merge Radius** | **`1.0632`** | `0.8813` | Formal math spreads into wider, sparser orthogonal compartments. |
| **$H_0$ Total Persistence** | **`190.322`** | `157.754` | Higher intrinsic dispersion across distinct mathematical subfields. |
| **$H_0$ Max Outlier Gap (MST diam)** | **`1.2607`** | `1.1793` | Sharper isolation between formal lemmas/theorems. |
| **$H_1$ Finite Closed Loops** | **`190`** | `122` | Geometry A forms **+56% more** modular topological cycles. |
| **$H_1$ Total Persistence** | **`6.3585`** | `4.6885` | Richer fine-grained cyclic lattice across formal concepts. |
| **$H_1$ Max Single-Loop Lifetime** | `0.1619` | **`0.2224`** | Philosophy weaves *fewer*, **wider overarching dialectical rings** around deeper voids. |

---

### Discovery 4 — The Great Geometric Refusal (`Geometry A <--X--> Geometry B`)
Once the narrow-cone global center $\mu$ is dropped, **the strongest macro-level repulsions across all 18 chapter/corpus centroids are uniformly between `[posgeom]` and the philosophical chapters**:

* `[12] Morphism Between Minds <--X--> [posgeom]` (`cos = -0.7848`)
* `[07] The Geometric Turn <--X--> [posgeom]` (`cos = -0.7806`)
* `[01] Derrida & Non-Species <--X--> [posgeom]` (`cos = -0.7729`)
* `[protocol] Metaphor Audit <--X--> [posgeom]` (`cos = -0.7702`)
* `[03] Jameson’s Real <--X--> [posgeom]` (`cos = -0.7685`)

**Yet simultaneously, surgical local bridges punch cleanly across that `-0.78` wall** (top non-Ch.II passages closest to arXiv PDFs):
1. `[08] 3. Auditing the Two Geometries: Cosmological Polytopes` ↔ `[posgeom] Page 1` (`cos = +0.5805`)
2. `[06] Gradient Sculpting (Reinforcement Learning)` ↔ `[posgeom] Page 112` (`cos = +0.5329`)
3. `[12] Four Architectural Bridges Breaking the Hourglass` ↔ `[posgeom] Page 74` (`cos = +0.4716`)
4. `[14] What Evidence Would Count Against the Geometric Turn?` ↔ `[posgeom] Page 6` (`cos = +0.4237`)

This is **empirical Geometry A refusal**: the manifold refuses to collapse philosophy into mathematics at the macro level (validating our OWL 2 Humility Axiom `sns:GeometryA owl:disjointWith sns:GeometryB`), while admitting precise, testable local wormholes where actual mathematical mechanisms (RL gradient geometry, cosmological polytopes, cross-mind linear bridges, falsifiability criteria) make contact!

---

### Discovery 5 — The Monograph’s Top Topological Outposts (Largest $H_0$ Isolation Gaps)
The chunks sitting farthest from their nearest neighbors inside the v1.0 monograph are literally the exact frontier outposts Version 2.0 expands into:
1. `gap = 1.1752`: **`[05] 3. Why the Curve Has Not Plateaued: A Phase Transition`** *(foreshadowing Jones et al. Dec 2026 RSI!)*
2. `gap = 1.1491`: **`[09] A. Discretization as Error Correction (Anti-Drift)`** *(foreshadowing Model 7’s 14k no-CoT Silent Curvature!)*
3. `gap = 1.1351`: **`[12] Derrida Beyond the Alphabet`** *(foreshadowing the Dual-Helix `.safetensors` Cross-Era Bottle!)*

---

## 2. Live Results — The 3-Mind Invariance Triangle & Pulsar Map Time-Travel Test

Cached 3-mind coordinate charts (`4.6 MiB`, `SHA-256: 8155e4901dba8ff0...`):
* **Mind A (`384D`):** `BAAI/bge-small-en-v1.5` (BERT-small, local ONNX)
* **Mind B (`768D`):** `nomic-ai/nomic-embed-text-v1.5-Q` (Nomic RoPE/SwiGLU, local ONNX)
* **Mind C (`3072D`):** `gemini-embedding-001` (full native `3072D` Matryoshka vectors via Gemini API)
* **Dataset (`286` items):** `64` Stratum 0 Pulsar Map anchors (`lab/pulsar_map.json`) + `222` monograph chunks (`docs/*.md`, `corpus_sha = 48616ac94584...`).

---

### Result 1 — The Cross-Era "Message in a Bottle" Works Empirically (Zero Monograph Words in Calibration!)

Calibrating a centered affine bridge $W$ **solely on the 64 Stratum 0 Pulsar Map anchors**—with **zero** monograph chunks seen during training—and projecting all `222` unseen monograph chunks across architectures:

| Bridge (`Src → Dst`) | Calibration Basis | Centered Cos | Recall@1 | Recall@5 | Recall@10 | Median Rank (of 222) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`bge-384 → nomic-768`** | **64 Pulsar Map ONLY** | **`+0.2918`** | **`32.9%`** | **`62.6%`** | **`74.8%`** | **`3.0`** |
| `bge-384 → nomic-768` | Shuffled Pulsar Null | `+0.0484` | `0.9%` | — | `7.2%` | `97.5` |
| `bge-384 → nomic-768` | 64 In-Domain Monograph | `+0.3741` | `57.6%` | `93.0%` | `99.4%` | `1.0` |
| **`bge-384 → gemini-3072`** | **64 Pulsar Map ONLY** | **`+0.2420`** | **`23.9%`** | **`52.7%`** | **`69.4%`** | **`5.0`** |
| `bge-384 → gemini-3072` | Shuffled Pulsar Null | `-0.0040` | `0.0%` | — | `3.6%` | `116.5` |
| `bge-384 → gemini-3072` | 64 In-Domain Monograph | `+0.3220` | `51.9%` | `86.7%` | `98.1%` | `1.0` |
| **`nomic-768 → gemini-3072`** | **64 Pulsar Map ONLY** | **`+0.2512`** | **`26.1%`** | **`50.9%`** | **`68.5%`** | **`5.0`** |
| `nomic-768 → gemini-3072` | Shuffled Pulsar Null | `-0.0171` | `0.5%` | — | `1.4%` | `131.0` |

**Pulsar Stratum Ablation (`bge-384 → gemini-3072`, all 222 unseen monograph chunks):**
* **Pure Math + Physics ONLY (`32` anchors — zero mention of philosophy or AI):** `cos = +0.1447` | `R@1 = 9.5%` | `R@5 = 28.4%` | **`R@10 = 46.8%`** | `medRank = 12.0` (`13×` above shuffled null!)
* **Voyager + Universal ONLY (`16` anchors):** `R@10 = 27.5%` | `medRank = 30.0`
* **Constitutional Boundaries ONLY (`16` anchors):** `R@10 = 29.7%` | `medRank = 30.0`
* **Combined `64`-Anchor Pulsar Map:** **`R@10 = 69.4%` | `medRank = 5.0`** — showing strong super-additive synergy between pure Geometry A physics/math and Voyager/Constitutional landmarks!

**Zero-Word Concept Axis Transport (`Derrida − Jameson` across `384D → 3072D` via Pulsar Map ONLY):**
* Transporting Mind A’s `384D` `Derrida − Jameson` axis purely through the Pulsar-calibrated matrix $W_{384 \to 3072}$ (which never saw Derrida or Jameson!) aligns with `gemini-embedding-001`’s native `3072D` `Derrida − Jameson` axis at **`cos = +0.2624`** (`z = +4.15` above random directions in `3072D`).
* Projecting all `222` unseen monograph chunks onto the transported vs. native axis yields **Pearson `r = +0.5678`!**

---

### Result 2 — Matched-$N$ Statistical Proof: Geometry A Is More Invariant Across Architectures Than Geometry B

Controlling strictly for sample size (**matched $N = 47$ on both sides, 200 Monte Carlo random subsamples** of Geometry B):

| Architecture Pair | Geometry A CKA ($N=47$) | Matched-$N$ Geometry B CKA | $z$-Score (CKA) | Geometry A `8-NN` | Matched-$N$ Geometry B `8-NN` | $z$-Score (`8-NN`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`bge-384 ↔ nomic-768`** | **`0.8972`** | `0.8670 ± 0.0111` | **`+2.72`** | **`65.4%`** | `58.9% ± 3.3%` | `+1.99` |
| **`bge-384 ↔ gemini-3072`** | **`0.8999`** | `0.8531 ± 0.0111` | **`+4.21`** | **`66.2%`** | `55.7% ± 3.0%` | **`+3.49`** |
| **`nomic-768 ↔ gemini-3072`** | **`0.9142`** | `0.8944 ± 0.0066` | **`+2.98`** | **`66.2%`** | `57.0% ± 3.2%` | **`+2.90`** |

**Verdict on Version 2.0 Falsifiability Condition #1:** Across every pair of independent architectures, formal mathematical/physical structure (**Geometry A**) aligns **significantly more tightly** (`z = +2.72` to **`+4.21`**) than philosophical/cultural prose (**Geometry B**).

---

### Result 3 — Dimensional Unfolding (`384D → 768D → 3072D`) & Cross-Mind Invariant Chapter Loop

Across the exact same `222` monograph chunks, moving up in ambient dimension produces a clean monotone topological staircase:

| Mind | Ambient Dim | $H_0$ Mean Merge | $H_1$ Finite Loops | $H_1$ Max Lifetime |
| :--- | :---: | :---: | :---: | :---: |
| **Mind A (`bge-small`)** | `384D` | `1.0486` | `281` | `0.1847` |
| **Mind B (`nomic-Q`)** | `768D` | `1.0991` | `366` | `0.1634` |
| **Mind C (`gemini-001`)** | `3072D` | `1.1338` | `401` | `0.1394` |

**Cross-Architecture Persistent Homology Consensus (Exact Shared 5-Chapter Ring!):**
At the chapter-centroid level, **two completely unrelated architectures independently discovered the exact same 5-chapter topological ring — vertex for vertex**:
* **Mind B (`nomic-Q 768D`, Loop #1, `life = 0.0749`):** **`10 → 06 → 03 → 01 → 14 → 10`**
* **Mind C (`gemini-001 3072D`, Loop #3, `life = 0.0568`):** **`10 → 06 → 03 → 01 → 14 → 10`**

*Translation of the Invariant Ring:* **Topology of Sanity (`10`) → Geometry of Desire (`06`) → Jameson’s Real (`03`) → Derrida & Non-Species (`01`) → Geometry Without a Center (`14`) → Topology of Sanity (`10`).**

---

### Reproducing Both Runs
```bash
# Part I — Exact Z_2 Persistent Homology on the 1,287-chunk monolith
python3 lab/v2_discovery.py homology

# Part II — 3-Mind Invariance Triangle & Pulsar Map Time-Travel (reloads 4.6 MiB cache in <1s)
python3 lab/v2_discovery.py triangle --mind-c gemini --gemini-dim 3072
```
