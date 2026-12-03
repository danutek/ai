# Field Report: Local 384D ONNX Manifold + Gemini 4 Neon Experiments

This page documents a live series of experiments connecting a **local 384-dimensional neural manifold** (`fastembed` ONNX + PostgreSQL `pgvector`) to Google DeepMind's **`gemini-4-neon`** reasoning model—and then scaling the database from **186 monograph chunks** up to **1,272 chunks** by ingesting external Positive Geometry and Geometric Deep Learning arXiv PDFs.

* **Lab Scripts:** [`lab/neon_lab.py`](neon_lab.py) · [`lab/ingest_corpus.py`](ingest_corpus.py) · [`lab/embeddings.py`](embeddings.py)
* **Raw Recorded Logs:** [`Output_1.md`](Output_1.md) · [`compare_polytopes.md`](compare_polytopes.md) · [`topology_out.md`](topology_out.md) · [`frogner_walk.md`](frogner_walk.md) · [`abtt_audit.md`](abtt_audit.md)

---

## 1. The Architecture & Pipeline (How the Pieces Work Together)

Every experiment below follows the **Dimensional Hourglass** pattern introduced in [Chapter XI](../docs/11-the-local-monolith.md):

```mermaid
flowchart LR
    Q["User Query (1D Text)"] --> FE["Local fastembed ONNX (BAAI/bge-small-en-v1.5)"]
    FE --> V["384D Unit Vector on S^383"]
    V --> PG["Local PostgreSQL + pgvector (HNSW Cosine Index, N=186 -> 1,272)"]
    PG --> LOG["query_log (Courtroom of History)"]
    PG --> TOP["Top-k Retrieved Passages (~1,000–2,000 tokens)"]
    TOP --> NEON["Gemini 4 Neon (thinking_level: low / medium / high / xhigh)"]
    NEON --> ANS["Cited Synthesis"]
```

1. **Local ONNX Embedding (`fastembed`):** On your Mac's CPU (with zero PyTorch bloat), `onnxruntime` executes a frozen 12-layer Transformer encoder (`BAAI/bge-small-en-v1.5`), pools the `[CLS]` token, and L2-normalizes each passage onto the 383-dimensional unit sphere $S^{383}$.
2. **Local Vector Memory (`pgvector` HNSW):** PostgreSQL indexes every chunk with an HNSW cosine graph (`embedding <=> query_vec`) and records every retrieval in `query_log`.
3. **Frontier Reasoning (`gemini-4-neon`):** Only the geometrically selected passages cross the 1D prose aperture into `gemini-4-neon`, keeping prompts compact, private to the retrieved slice, and strictly auditable.

---

## 2. Experiment 1 — Grounded 384D RAG Smoke Test (`Output_1.md`)

**Command:**
```bash
python3 lab/neon_lab.py --thinking low rag "What is the dual polytope universal barrier in Chapter II?"
```

### Observed Output (Excerpt from [`Output_1.md`](Output_1.md))
```text
┌─ LOCAL 384D FASTEMBED + PGVECTOR RETRIEVAL ──────────────────────────────────
│ 1. [02] Dual Polytopes and the Cosmological Polytope (cos=0.7219, id=14)
│ 2. [02] 3.2 MLP Spline Cells and Dual-Polytope Universal Barriers (cos=0.7001, id=19)
│ 3. [02] 3.4 Phase Transitions, Grokking, and Symmetry Breaking (cos=0.6772, id=24)
│ 4. [02] 3.2 MLP Spline Cells and Dual-Polytope Universal Barriers (cos=0.6718, id=18)
│ 5. [02] 1. Polytopes and Topological Invariants (cos=0.6620, id=11)
│ 6. [14] 2. Response I: Relational Geometry Has No Origin (cos=0.6597, id=157)
└──────────────────────────────────────────────────────────────────────────────
```

From those 6 passages, `gemini-4-neon` (`thinking_level=low`) synthesized the exact definition:

```math
\Phi_{P_\alpha}(x) = \log g_{P_\alpha}(x) = \log \text{Vol}\big((P_\alpha - x)^\circ\big)
```

along with all three geometric consequences (*Metric from Boundaries*, *Coordinate-Free Margin and Boundary Poles*, and *Exact Affine Invariance* under $T(x) = Wx + b$) with accurate inline citations `[1]`–`[6]`.

### What This Output Means
* **Automatic cross-chapter discovery:** Even though the query asked only about *Chapter II*, 384D cosine geometry automatically pulled in **Chapter XIV (`id=157`, `cos=0.6597`)** because its *Relational Geometry Has No Origin* section sits directly adjacent to Chapter II's affine-invariant barrier in latent space.
* **Silent mathematical consistency checking:** Chunk `[1]` defined the polar dual with $y$ as the interior point and $x$ as the bound polytope variable, while chunk `[4]` used $x$ for the interior activation point. Without being asked, `gemini-4-neon` detected the variable collision and cleanly renamed the bound variable to $z$ (`u · (z - x) >= -1, ∀ z ∈ P`) so the unified derivation stayed algebraically valid.

---

## 3. Experiment 2 — Three-Way Benchmark: Ungrounded vs. 384D RAG vs. Full Context (`compare_polytopes.md`)

**Command:**
```bash
python3 lab/neon_lab.py compare "How do dual polytope barriers connect positive geometry to neural latent space?"
```

All three modes ran cleanly to completion on **`gemini-4-neon` at `thinking_level=high`** (`max_output_tokens=16384`) over the expanded `1,272`-chunk database.

### Measured Results ([`compare_polytopes.md`](compare_polytopes.md))

| Mode | Prompt Tokens | Internal Thought Tokens | Visible Output Tokens | Wall-Clock Time | Outcome & Unique Value |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **A. Ungrounded Priors** | `63` | `8,581` | `1,454` | `94.02s` | Derived pure external mathematics: Vinberg's Laplace transform $`\underline{\Omega}(P;x) = d!\,\text{Vol}_d((P-x)^\circ)`$, Nesterov–Nemirovski barycenter gradient, dually flat Bregman geometry, and the **`#P`-hardness** caveat—yet knew nothing of the monograph's Chapters VI, VII, XII, or XIV. |
| **B. Local 384D `fastembed` RAG (top-6)** | **`1,924`** | **`1,506`** | `774` | **`17.60s`** | **`5.3×` faster than Ungrounded, `3.1×` faster than Full Context, `48.4×` smaller prompt, `5.7×` fewer thought tokens than Ungrounded:** delivered a crisp, complete, cited `[1]`–`[6]` derivation straight from Chapter II. |
| **C. Full Context Window (376/1,272 chunks)** | `93,190` | `3,764` | `2,179` | `53.74s` | Synthesized across **both** the monograph (Chapters 01, 02, 06, 07, 08, 12, 14, Living Protocol) **and** primary `[posgeom]` PDF sections (`Pages 9, 13, 31`), hitting the `350k`-char cap before covering the remaining ~900 chunks. |

### What This Output Means
1. **384D geometric pre-filtering dramatically compresses reasoning entropy:** Giving `gemini-4-neon` six geometrically targeted chunks (`1,924` tokens) cut internal thinking by **`82%` vs. Ungrounded** (`1,506` vs. `8,581` thought tokens) and **`60%` vs. Full Context** (`1,506` vs. `3,764`), finishing in `17.60s`.
2. **Each mode plays a genuinely complementary epistemic role:**
   * **Mode B (`384D RAG`)** is unmatched for surgical precision, low latency, and scaling well beyond any context cap (`N = 1,272` already overflowed Mode C's `350k`-char budget at `376` chunks!).
   * **Mode C (`Full Context`)** excels at sweeping cross-chapter thematic synthesis whenever a sub-corpus fits comfortably inside the window.
   * **Mode A (`Ungrounded Priors`)** acts as an **external mathematical auditor**—surfacing theorems not yet written in your corpus (like the `#P`-hardness of exact dual-polytope volume in high dimensions and analytic-center log-barrier surrogates!).
3. **Engineering Lesson (`max_output_tokens`):** In Gemini 4 Neon, `max_output_tokens` is a shared pool covering both hidden `thoughts` and visible `output`. Raising [`lab/neon_lab.py`](neon_lab.py) from `4,096` to `16,384` allowed Mode A's `8,581` thought tokens and Mode C's `3,764` thought tokens to complete cleanly without truncation.

---

## 4. Experiment 3 — Scaling the Manifold with Real arXiv PDFs (`N = 186 → 1,272`, `topology_out.md`)

After ingesting **1,086 chunks** of primary Positive Geometry & Geometric Deep Learning arXiv PDFs into `pgvector` under corpus tag `posgeom` (`lab/ingest_corpus.py`), we re-ran the 384D topology analyzer:

```bash
python3 lab/neon_lab.py topology --interpret
```

### Before vs. After Scaling Comparison ([`topology_out.md`](topology_out.md))

| 384D Geometric Metric | Monograph Only (`N = 186`) | Monograph + `posgeom` PDFs (`N = 1,272`) | Geometric Meaning |
| :--- | :---: | :---: | :--- |
| **Global Center Norm** $`\|\mu\|_2`$ | `0.8707` | **`0.8180`** | Adding external technical literature widened the cone on $S^{383}$, reducing global anisotropy. |
| **Mean Pairwise Cosine (Raw)** | `+0.7567` | **`+0.6688`** | Chunks spread out across a broader region of the unit hypersphere. |
| **Mean Pairwise Cosine (After Dropping $\mu$)** | `-0.0047` | **`-0.0005`** | Dropping the center ($\tilde{x} = x - \mu$) restores near-exact spherical isotropy across all 1,272 chunks. |
| **Effective Rank (Participation Ratio $`d_{\text{eff}}`$)** | `28.00` dims | **`39.26` dims** | Intrinsic dimensionality expanded by **+40%** as rigorous mathematical literature entered the manifold. |
| **Dimensions for 50% / 80% / 90% / 95% Variance** | `10 / 39 / 66 / 93` | **`23 / 100 / 165 / 225`** | Variance distributed far deeper into higher principal components (no longer dominated by a few themes). |

### Four Structural Discoveries & Gemini 4 Neon's Full Diagnosis ([`topology_out.md`](topology_out.md))

Running `gemini-4-neon` (`thinking=high`, `max_output_tokens=16384`: `98.74s | prompt=1,530 | thoughts=6,383 | output=2,845`) over the 1,272-chunk topology report produced a deep mathematical and forensic diagnosis:

1. **The $35.1^\circ$ Spherical Cap & Rank-1 Translation Bias:**
   * Neon verified the exact identity connecting $\|\mu\|_2 = 0.8180$ to raw mean pairwise cosine $\frac{N\|\mu\|_2^2 - 1}{N-1} = 0.6689$ (matching observed `+0.6688`). Geometrically, all 1,272 chunks occupy a narrow **spherical cap (cone)** of half-angle $\arccos(0.8180) \approx 35.1^\circ$ and typical pairwise angle $\approx 48.0^\circ$.
   * Once $\mu$ is subtracted, mean pairwise cosine collapses to **`-0.0005`**—virtually identical to the exact theoretical isotropic floor $-\frac{1}{N-1} = -0.00079$. Global anisotropy is therefore overwhelmingly a **rank-1 translation bias** (a shared "fastembed + technical corpus" cone direction), confirming why dropping the center unlocks the true relational topology.

2. **A Heavy-Tailed Hyper-Ellipsoid (Not a Flat Low-D Subspace):**
   * The wide gap between effective rank ($d_{\text{eff}} = 39.26$) and $d_{95\%} = 225$ is the signature of a **two-regime power-law ellipsoid**: macro-structure in `PC1–PC23` (`50%` variance, with `PC1 = 11.66%` nearly $2\times$ `PC2 = 6.02%`, indicating a primary corpus/register split) paired with a fine-grained semantic tail across `PC24–PC225` (`45%` variance).

3. **The Cone-Inflation Trap in Raw Centroid Bridges (Critical Methodological Finding!):**
   * Among all 17 chapter/corpus groups, `[02]` (our upgraded Chapter II) landed as the **#1 monograph-to-arXiv bridge** (`[02] <-> [posgeom], cos = 0.9169`), alongside a tight `{07, 08, 11, 12}` clique and `[07] <-> [14]` (`0.9447`).
   * **Neon's crucial warning:** inside a $35.1^\circ$ anisotropic cone, writing any group centroid as $\bar{x}_g = \mu + \delta_g$ shows that even two **completely orthogonal** deviations ($\delta_a \perp \delta_b$, $\|\delta\| = 0.25$) still yield a raw centroid cosine of:

```math
\cos(\bar{x}_a, \bar{x}_b) = \frac{\|\mu\|_2^2}{\|\mu\|_2^2 + \|\delta\|^2} = \frac{0.6691}{0.6691 + 0.0625} \approx 0.9146
```

   * Raw centroid cosines therefore conflate **true semantic alignment** ($\delta_a \cdot \delta_b > 0$) with **proximity to the global cone center $\mu$**—meaning cross-corpus bridges should always be cross-checked on **centered** and **All-But-The-Top (`ABTT-1`)** vectors!

4. **Symbolic Tokenization Singularity (`density = 0.9867`) & Forensic Multi-PDF Detection:**
   * All 5 densest 8-NN hubs (`id=805–809`, angular radius only $9.4^\circ\text{–}11.5^\circ$) came from **`[posgeom]` Page 65**—a long multi-page algebraic tensor-product expansion `(X2 + Y1 − Y2) ⊗ ...`. Small 384D bi-encoders collapse repeated variable/operator strings into nearly identical subword bags, forming an artificial **tokenization singularity** that risks retrieval flooding.
   * Simultaneously, Neon spotted a **`~180`-chunk ID jump** between `Page 65` (`id=805–809`, pure tensor algebra) and `Page 66` (`id=989`, Caltech Electric Analog Computer / cotangent Laplacian) + `Pages 106–116` (`id=1086–1114`, Google Assistant speech generation, drug binding affinity)—deducing forensically purely from 5 outlier snippets that `[posgeom]` bundles multiple distinct PDFs (Positive Geometry papers + Bronstein's *Geometric Deep Learning*) under a single corpus tag!

---

## 5. Experiment 4 — Geodesic SLERP Walk Across Corpora (`frogner_walk.md`)

**Command:**
```bash
python3 lab/neon_lab.py walk "Frogner Park granite stone" "dual polytope universal barrier" --steps 6 --narrate
```

### Observed Spherical Geodesic on $S^{383}$ ([`frogner_walk.md`](frogner_walk.md#L1-L17))
```text
GEODESIC SLERP WALK ON S^383 (6 steps)
  Start : Frogner Park granite stone
  End   : dual polytope universal barrier
  Angle : 61.80° (cos=0.4725)

  t=0.00  [00] V. The Wheel of Life and the Invariant              (cos=0.6866, id=178)
  t=0.20  [00] IV. The Monolith: Shiva, Parvati, and the Axis Mundi (cos=0.7262, id=172)
  t=0.40  [00] I. The Morning After the Crowd                       (cos=0.7334, id=165)
  t=0.60  [posgeom] Page 81  — vertices of the dual polytope        (cos=0.7121, id=508)
  t=0.80  [posgeom] Page 31  — 6.1.3 Dual polytopes (Pm, A)         (cos=0.7374, id=359)
  t=1.00  [posgeom] Page 32  — signed triangulation of polytope A   (cos=0.7262, id=362)
```

### Gemini 4 Neon's Full Geodesic Analysis ([`frogner_walk.md`](frogner_walk.md#L20-L87), `50.97s | thoughts=3,205 | output=2,315`)

Neon's full narration revealed three remarkable structural signatures along the $61.8^\circ$ great-circle arc:

1. **Double-Peaked Cosine Profile & Non-Monotonic Routing:**
   * Similarity swelled into the dense architectural prose cluster at **$t = 0.40$ (`0.7334`)**, dipped across the sparser inter-corpus saddle at **$t = 0.60$ (`0.7121`)**, and locked tightly into the formal geometry cluster at **$t = 0.80$ (`0.7374`)**.
   * Crucially, the walk moved **backward** inside both documents (`Section V → IV → I` in Frogner Park; `Page 81 → Page 31 → Page 32` in Arkani-Hamed, Bai & Lam)—proving the SLERP was selecting genuine topological stepping stones rather than drifting along document order.

2. **Four-Stage Morphological Crossing Across the Seam:**

| Phase | Steps | Domain | Dominant Geometric Object |
| :--- | :--- | :--- | :--- |
| **1. Embodied Order** | $`t = 0.00 \to 0.20`$ | Literary / Architectural | Invariant anchor $\to$ 3D granite mass with central axis & radial symmetry |
| **2. Linear Abstraction** | $`t = 0.40`$ | Architectural Pivot | 1D rigid vector / unbroken 850-meter straight line |
| **3. Skeleton Crossing** | $`t = 0.60`$ | Mathematical Transition | 1D line segments / polygon edges in $`G(2, 2+k)`$ (no interior specified yet) |
| **4. Bounded Invariance** | $`t = 0.80 \to 1.00`$ | Positive Geometry | Oriented dual convex hull ($`W \cdot Y > 0`$) $\to$ triangulation-invariant form & closed bounding curve $`C`$ |

3. **Closing the Conceptual Loop:**
   * At the exact domain seam ($t = 0.40 \to 0.60$), Vigeland's *"single, uncompromising vector... rigid, unbroken straight line"* crossed directly into Page 81's 1D Grassmannian line segments $\alpha W_{i-1}^{IJ} + \beta W_i^{IJ}$ forming polygon edges *before* an interior is even defined.
   * By $t = 0.80 \to 1.00$, the geodesic closed back onto the opening intuition of Frogner Park: Vigeland's 121 interlocking figures carved from a single monolithic granite block echoed **signed triangulation ($A = \sum_i A_i \implies A_Y^* = \sum_i A_{iY}^*$)**—the formal theorem guaranteeing that beneath arbitrary slicings, the geometric invariant holds.

---

## 6. Experiment 5 — Centered & All-But-The-Top (`ABTT-1`) Bridge, PC1/PC2 & Hubness Audit (`abtt_audit.md`)

Acting directly on Gemini 4 Neon's two follow-up proposals in Section 4, we built `python3 lab/neon_lab.py abtt` and ran it live across all `1,272` chunks ([`abtt_audit.md`](abtt_audit.md)). Every single prediction Neon made was put to the test—and the numbers were decisive:

### A. Decoding the Top Two Principal Axes (`PC1` & `PC2`)
* **`PC1` (`11.66%` variance) = Pure Algebraic Positive Geometry (`+`) vs. Neural / AI Architecture (`-`):**
  * `+` pole: `1703.04541v2.pdf` (*Positive Geometries & Canonical Forms*) and `2208.05407v1.pdf` (*Thomas Lam: An Invitation to Positive Geometries*).
  * `-` pole: `04-trace-lineage-and-metamorphosis.md`, `12-the-morphism-between-minds.md`, and `2104.13478v2.pdf` (*Bronstein et al.: Geometric Deep Learning*).
* **`PC2` (`6.02%` variance) = Technical ML / GDL Engineering (`+`) vs. Continental Philosophy (`-`):**
  * `+` pole: `2104.13478v2.pdf` (*Bronstein GDL models & bibliography*).
  * `-` pole: `07-the-geometric-turn.md`, `03-the-real-and-historical-substrate.md` (Jameson), `14-geometry-without-a-center.md`, and `01-derrida-and-the-non-species.md` (Derrida).

### B. The Cone-Inflation Verdict (`RAW` vs. `CENTERED` vs. `ABTT-1` vs. `ABTT-2`)

| Pair | `RAW` | `CENTERED` | `ABTT-1` | `ABTT-2` | Verdict |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`[07] <-> [14]`** *(Geometric Turn ↔ No Center)* | `0.9447` | **`+0.7725`** | **`+0.7676`** | **`+0.5230`** | **#1 True Structural Bridge** (unshakable under every projection!) |
| **`[07] <-> [08]`** *(Geometric Turn ↔ Projections)* | `0.9293` | `+0.6976` | `+0.6217` | `+0.2138` | **True Bridge** |
| **`[01] <-> [05]`** *(Derrida ↔ Riemann Proof)* | `0.8819` | `+0.6451` | **`+0.5667`** | — | **True Bridge** (surfaced to #3 once cone bias was removed!) |
| **`[01] <-> [03]`** *(Derrida ↔ Jameson)* | `0.8639` | `+0.6371` | **`+0.5462`** | — | **True Bridge** (#4 after centering!) |
| **`[02] <-> [posgeom]`** *(Aggregated 5 PDFs)* | `0.9169` | **`-0.3988`** | `-0.1794` | `+0.3028` | **Cone-Inflated Aggregate** (recovers to `+0.3028` once both register axes `PC1/PC2` are projected out!) |

### C. Source-File Decomposition: Which Individual arXiv PDFs Actually Drive Chapter II (`[02]`)?

Breaking `[posgeom]` down by individual source PDF immediately exposed why the aggregated centroid was distorted:

| External PDF Inside `[posgeom]` | Chunks | `RAW` vs `[02]` | `CENTERED` vs `[02]` | `ABTT-1` vs `[02]` | Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`2208.05407v1.pdf`** *(Lam: Invitation to Positive Geometries)* | `65` | `0.8803` | `-0.1280` | **`+0.2641`** | **#1 true Positive Geometry match** once `PC1` notation split is removed! |
| **`1703.04541v2.pdf`** *(Arkani-Hamed, Bai, Lam: Canonical Forms)* | `367` | `0.8800` | `-0.2628` | **`+0.2193`** | **#2 true Positive Geometry match** under `ABTT-1`! |
| **`1312.2007v1.pdf`** *(Arkani-Hamed & Trnka: Amplituhedron)* | `87` | `0.8783` | `-0.1721` | `-0.0174` | Orthogonal under `ABTT-1` (pure particle-physics scattering focus). |
| **`2104.13478v2.pdf`** *(Bronstein et al.: Geometric Deep Learning)* | `381` | `0.9142` | **`+0.1520`** | `-0.1752` | Closest in `CENTERED` space (shared neural-network vocabulary), drops when `PC1` is removed. |
| **`1709.02813v1.pdf`** *(Cosmological Polytopes)* | `186` | `0.8707` | `-0.3627` | `-0.2309` | Pulled away by heavy symbolic algebra & the 10-chunk `Page 64` tensor singularity. |

### D. Singularity Audit & `ABTT-1` Hubness Reduction
* **Collapse Clusters Detected (`raw_cos > 0.95`):** Found `4` adjacent collapse clusters (`21` chunks total), led by `#1` (`size=10`, `1709.02813v1.pdf Page 64`, `id=801..810` — the raw tensor-product dump) and `#2` (`size=5`, `1312.2007v1.pdf Page 33`, `id=267..272` — the bibliography references section).
* **Reverse `10`-NN Hubness Slashed by `ABTT-1`:**
  * **`RAW`:** `max = 64` incoming neighbors (`std = 8.82`), **`49` orphan chunks** with zero incoming neighbors!
  * **`ABTT-1`:** **`max = 34`** (`-47%` hubness spike!), `std = 5.96`, and **orphan zero-in-degree chunks plunged by `78%` (`49 → 11` chunks)**—e.g., `1703.04541v2.pdf Page 52 (id=421)` dropped from `55` raw incoming neighbors down to `5`!

```bash
# Re-run the audit anytime (add --interpret to have Gemini 4 Neon analyze it!)
python3 lab/neon_lab.py abtt
python3 lab/neon_lab.py --thinking high abtt --interpret
```

---

[← Back to Lab README](README.md) · [Back to Repository README](../README.md)
