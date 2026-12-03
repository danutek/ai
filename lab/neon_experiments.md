# Field Report: Local 384D ONNX Manifold + Gemini 4 Neon Experiments

This page documents a live series of experiments connecting a **local 384-dimensional neural manifold** (`fastembed` ONNX + PostgreSQL `pgvector`) to Google DeepMind's **`gemini-4-neon`** reasoning model—and then scaling the database from **186 monograph chunks** up to **1,272 chunks** by ingesting external Positive Geometry and Geometric Deep Learning arXiv PDFs.

* **Lab Scripts:** [`lab/neon_lab.py`](neon_lab.py) · [`lab/ingest_corpus.py`](ingest_corpus.py) · [`lab/embeddings.py`](embeddings.py)
* **Raw Recorded Logs:** [`Output_1.md`](Output_1.md) · [`compare_polytopes.md`](compare_polytopes.md) · [`topology_out.md`](topology_out.md) · [`frogner_walk.md`](frogner_walk.md)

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

All three modes ran on **`gemini-4-neon` at `thinking_level=high`** under an initial shared `max_output_tokens=4096` cap (`thoughts + visible output <= 4096`).

### Measured Results ([`compare_polytopes.md`](compare_polytopes.md))

| Mode | Prompt Tokens | Internal Thought Tokens | Visible Output Tokens | Wall-Clock Time | Outcome |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **A. Ungrounded Priors** | `63` | `4,096` | `0` (`None`) | `32.74s` | Exhausted entire 4,096 budget spinning in internal thought trying to guess the monograph's specific framing; emitted no visible answer. |
| **B. Local 384D `fastembed` RAG (top-6)** | `1,924` | `1,914` | `745` | **`18.97s`** | **Fastest & cleanest:** complete, fully cited `[1]`–`[6]` derivation covering spline cells, polar dual volume, universal barrier, Hessian metric, poles, and affine invariance. |
| **C. Full Context Window (186/186 chunks)** | `37,497` | `3,123` | `973` | `31.91s` | Synthesized broadly across Chapters 01, 02, 06, 07, 10, 12, 14, and Living Protocol, but `3,123 + 973 = 4,096` hit the token cap and truncated mid-sentence (`canonical Riemannian`). |

### What This Output Means
1. **384D geometric pre-filtering slashes reasoning entropy:** Notice that **Mode B (`384D RAG`)** did not merely use **`19.5×` fewer prompt tokens** than Mode C (`1,924` vs. `37,497`)—it also required **`39%` fewer internal thought tokens** (`1,914` vs. `3,123`) and **`53%` fewer thought tokens than Ungrounded Mode A** (`4,096`), finishing in almost half the time (`18.97s` vs. `32.74s`). Giving a reasoning model a tight geometric neighborhood prevents it from burning thousands of thought tokens searching an ambiguous space.
2. **RAG vs. 1M Context is a real tradeoff—not an obsolete one:** Mode C (Full Context) did catch broader peripheral cross-references (linking the Living Protocol guardrail and Chapters 06/10 alongside Chapter 02), whereas Mode B focused razor-sharply on Chapter 02's core mathematical mechanism. When you scale to thousands of PDF chunks, 384D RAG becomes indispensable for speed, precision, and cost.
3. **Practical SDK Discovery (Fixed in `neon_lab.py`):** In Gemini 4 Neon, `max_output_tokens` is a **shared pool** covering both hidden thinking tokens and visible answer tokens. Under `thinking_level=high`, `4,096` is too tight for open-ended or large-context prompts (which is why Mode A, `topology --interpret`, and `walk --narrate` all hit `thoughts=4096 | output=None`). [`lab/neon_lab.py`](neon_lab.py) has now been upgraded to **`max_output_tokens=16384`** with explicit `MAX_TOKENS` diagnostics so `high` and `xhigh` runs never clip.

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

### Three Remarkable Structural Discoveries in [`topology_out.md`](topology_out.md)

1. **Chapter II Automatically Locked Onto the External arXiv Corpus (`cos = 0.9169`):**
   Among all 17 chapter/corpus groups in the expanded database, the **#4 strongest centroid bridge in the entire manifold**—and the **#1 bridge between the monograph and the 1,086-chunk external PDF corpus**—was:
   ```text
   • [02]  <── cos=0.9169 ──>  [posgeom]
   ```
   Without any manual linking, our upgraded Chapter II (*Invariants, Positive Geometries, and Neural Architecture*) aligned directly with the primary arXiv literature by Arkani-Hamed, Bai, Lam, Telen, Sturmfels, and Bronstein.

2. **Real-World RAG Pathology Caught Live — The "Formula Gravity Well" (`density = 0.9867`):**
   Look at the top 5 densest 8-NN hubs in [`topology_out.md`](topology_out.md#L22-L32):
   ```text
   • density=0.9867  [posgeom] Page 65 (id=808)
     ) + (X2 + Y1 −Y2 ) ⊗ (X3 + Y2 ) ⊗ (X1 + Y1 ) − (X2 + Y1 −Y2 ) ⊗ (X2 + X3 + Y1 ) ...
   • density=0.9841  [posgeom] Page 65 (id=809)
   • density=0.9837  [posgeom] Page 65 (id=807)
   • density=0.9803  [posgeom] Page 65 (id=805)
   • density=0.9801  [posgeom] Page 65 (id=806)
   ```
   A multi-page raw tensor-product symbol expansion extracted from a PDF collapsed into 5 nearly identical chunks (`cos > 0.98`), forming an artificial hyper-dense cluster. In production RAG pipelines, raw equation dumps, bibliography pages, and boilerplate tables create exactly these **degenerate attractor wells**—and the `topology` microscope caught it immediately.

3. **Frontier Outliers Reveal the True Edges of the Expanded World (`density = 0.61–0.70`):**
   The lowest-density frontier points (`[posgeom] Pages 66, 106, 109, 113, 116`) were concrete engineering and domain-application passages from *Geometric Deep Learning*—*Google Assistant speech deployment*, *drug-molecule binding affinity*, and the *Caltech Electric Analog Computer*. Geometrically, applied industrial deployment sits farthest out on the rim from pure algebraic geometry and Continental philosophy.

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

### What This Output Means
Before ingesting the external arXiv PDFs, this exact `61.80°` spherical geodesic stepped from Frogner Park (`[00]`) directly into your own Chapter II (`[02]`). **Once the 1,086 external PDF chunks entered the manifold, the second half of the geodesic (`t = 0.60 → 1.00`) crossed straight out of your Oslo narrative into the primary mathematical literature**—landing verbatim on **Section 6.1.3 (*Dual Polytopes*)** and **signed triangulations of convex polytopes**!

In other words, on the unit hypersphere $S^{383}$, your philosophical genesis in Oslo's stone axis and Arkani-Hamed, Bai, and Lam's dual-polytope theorems now live on the **same smooth continuous arc**.

---

## 6. Recommended Follow-Up Runs (Now with `max_output_tokens=16384`)

Because [`lab/neon_lab.py`](neon_lab.py) now allocates `16,384` tokens for `thoughts + output`, you can immediately re-run the two Neon narrations that previously hit the `4,096` thinking ceiling—plus query across your combined 1,272-chunk manifold:

```bash
# 1. Get Neon's full topological interpretation of the 1,272-chunk manifold
python3 lab/neon_lab.py --thinking high topology --interpret

# 2. Get Neon's narration of the Oslo -> Dual Polytopes geodesic bridge
python3 lab/neon_lab.py --thinking high walk "Frogner Park granite stone" "dual polytope universal barrier" --steps 6 --narrate

# 3. Cross-corpus RAG synthesis: bridge your monograph with the primary arXiv PDFs!
python3 lab/neon_lab.py --thinking high rag --top 8 "Compare how the posgeom papers define polar dual polytopes and canonical forms with how Chapter II uses them for ReLU spline cells."
```

---

[← Back to Lab README](README.md) · [Back to Repository README](../README.md)
