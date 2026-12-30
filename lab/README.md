# Topological & RAG Lab (`PostgreSQL + pgvector`)

This lab turns *The Species of the Non-Species* (Prologue, Chapters I–XVII, Living Protocol, and the 7-Stratum Discovery Corpus) into an **explicit, queryable multi-mind synchronic manifold** across `384D`, `768D`, and `3072D`—backed by PostgreSQL + `pgvector`, exact $\mathbb{Z}_2$ persistent homology, and a `SHA-256`-sealed 5-layer `.safetensors` Dual-Helix Bottle.

In the vocabulary of the monograph, this is **Microscope 1 (Macro-Topology of Traces)**: it lets you pair **Geometry A** (exact SQL symbolic predicates on chapters, thinkers, and themes) with **Geometry B** (continuous cosine proximity in $\mathbb{R}^{384}$), inspect 1D signifier collisions, measure concept axes via vector arithmetic, and visualize the monograph’s actual latent geometry.

---

## 1. Quickstart Setup

### Step 1: Database Connection
By default, the lab connects to `postgresql://localhost:5432/danutek` (with `pgvector` enabled). You can override it anytime via `DATABASE_URL` or `--db`:

```bash
export DATABASE_URL="postgresql://localhost:5432/danutek"
```

### Step 2: Install Dependencies
`psycopg[binary]` is required for Postgres. Installing **`fastembed`** (~50MB ONNX runtime, zero PyTorch bloat) gives you real local 384-dim neural embeddings (`BAAI/bge-small-en-v1.5`) running entirely on your Mac:

```bash
python3 -m pip install -r lab/requirements.txt
```

*(If you want to test the pipeline offline before installing `fastembed`, `ingest.py` automatically falls back to a deterministic zero-dependency `lsa` 384-dim backend—though `fastembed` produces far richer semantic topology.)*

### Step 3: Ingest the Monograph

```bash
python3 lab/ingest.py --reset
```

---

## 2. Five Topological Experiments

### 1. Hybrid Search (Geometry A + Geometry B)
Combine exact symbolic filters (`--thinker`, `--theme`, `--chapter`) with continuous cosine similarity:

```bash
python3 lab/explore.py search "mistaking the map for the cosmos"
python3 lab/explore.py search "material labor hidden under timeless form" --thinker jameson
python3 lab/explore.py search "thin walls around desire" --chapter 07
```

Every search is also recorded in the `query_log` table (*the Courtroom of History*).

### 2. 1D Projection Collision Detector ([Chapter VIII](../docs/08-synchronic-manifolds-and-diachronic-projections.md))
See which distinct chapters collide closest to a single overloaded 1D signifier:

```bash
python3 lab/explore.py collisions "trace"
python3 lab/explore.py collisions "refusal"
python3 lab/explore.py collisions "desire"
```

### 3. Hidden Homologies Across Chapters
Find the closest semantic bridges between any two chapters—for example, between the **Frogner Park Prologue (`00`)** and **Chapter X: The Topology of Sanity (`10`)**:

```bash
python3 lab/explore.py bridges 00 10
python3 lab/explore.py bridges 02 06
```

### 4. Concept Axes via Vector Arithmetic
Compute `centroid(A) - centroid(B)` directly via Postgres `AVG(embedding)`, then inspect which passages sit at the two extreme poles and which sit right at the **dialectical midpoint (`0.0`)**:

```bash
python3 lab/explore.py axis derrida jameson
python3 lab/explore.py axis geometry real
python3 lab/explore.py axis desire sanity
```

### 5. Visualize the Monograph’s Latent Topology (2D PCA Map)
Project all 384-dim chunks from `pgvector` down to a 2D PCA SVG scatter plot with chapter centroids:

```bash
python3 lab/explore.py map --out lab/monograph_topology.svg
```

---

## 3. Microscope 2: Wiring `gemma-4-12b-qat` (LM Studio) to `pgvector`

With LM Studio’s Local Server running (`http://localhost:1234/v1`) and **`google/gemma-4-12b-qat`** loaded, `lab/mind.py` pairs your synchronic `pgvector` manifold with your local 12B diachronic decoder:

```bash
# 1. Transparent Local RAG (prints full pgvector audit trail + grounded answer)
python3 lab/mind.py rag "How does the Frogner Park Monolith connect to Jameson's Real?"

# 2. Ungrounded Priors vs. RAG-Grounded A/B Comparison
python3 lab/mind.py ab "What does the Frogner Park Lens reveal about the November 2026 Lean 4 Riemann proof?"

# 3. Watch "Dark Knowledge" Collapse Token-by-Token (Logprobs & Shannon Entropy)
python3 lab/mind.py dark-knowledge "In the Cosmological Polytope, time emerges from facets; in language, History emerges from"

# 4. Chapter X Topological Stress Tests
python3 lab/mind.py stress salience
python3 lab/mind.py stress sycophancy
python3 lab/mind.py stress loop
```

---

## 4. Breaking the Hourglass: Direct Cross-Mind Morphism (`lab/morphism.py`)

Measure representational homology (Pearson $r$ and Linear CKA) and fit a centered affine bridge morphism $W : \mathbb{R}^{384} \to \mathbb{R}^{768}$ directly between **`BAAI/bge-small-en-v1.5`** (in `pgvector`) and **`text-embedding-nomic-embed-text-v1.5`** (in LM Studio)—translating held-out vectors and unseen queries across private manifolds with **zero English tokens passed**:

```bash
python3 lab/morphism.py
python3 lab/morphism.py --holdout-chapter 03 --lam 0.05
```

Outputs a comparative plate to `lab/morphism_bridge.svg`.

---

## 5. Gemini 4 Neon + Larger Corpora & 384D Latent Topology (`lab/neon_lab.py` & `lab/ingest_corpus.py`)

* **Live Experiment Field Report (`N = 186 → 1,272` chunks + Gemini 4 Neon benchmarks):** [`lab/neon_experiments.md`](neon_experiments.md)

Scale the `pgvector` HNSW manifold beyond the monograph by ingesting folders of arXiv PDFs, books, or Markdown notes—then explore the expanded 384D topology and run native **`gemini-4-neon`** experiments with configurable `thinking_level` (`low`, `medium`, `high`, `xhigh`):

### Ingest Larger Datasets (`.md`, `.txt`, `.pdf`)
```bash
# Ingest a folder of arXiv PDFs (e.g., Positive Geometry papers) under corpus tag 'posgeom'
python3 lab/ingest_corpus.py ~/Downloads/positive_geometry_pdfs --corpus posgeom

# List all corpora / chapters currently loaded in pgvector
python3 lab/ingest_corpus.py --list-corpora

# Cleanly remove a single corpus without touching the monograph
python3 lab/ingest_corpus.py --drop-corpus posgeom
```

### Explore 384D Latent Space Topology (Works Offline — No API Key Required!)
```bash
# Anisotropy, center-drop effect, SVD intrinsic dimensionality, attractor hubs & frontier outliers
python3 lab/neon_lab.py topology

# Centered & All-But-The-Top (ABTT-1/2) bridge audit, PC1/PC2 extremes, PDF source split & hubness check
python3 lab/neon_lab.py abtt

# Walk a spherical geodesic (SLERP) on S^383 between any two concepts
python3 lab/neon_lab.py walk "Frogner Park granite stone" "dual polytope universal barrier" --steps 6
```

### Run Experiments with Gemini 4 Neon (`gemini-4-neon`)
```bash
export GEMINI_API_KEY="your-google-ai-studio-key"

# 1. Local 384D fastembed+pgvector RAG -> Gemini 4 Neon synthesis
python3 lab/neon_lab.py --thinking high rag "How do dual polytope barriers connect Chapter II to Chapter XIV?"

# 2. 3-Way Experiment: Ungrounded vs. 384D fastembed RAG vs. Full-Corpus 1M Context Window
python3 lab/neon_lab.py compare "Compare positive geometry boundaries with thin hyperplane refusal walls."

# 3. Sweep thinking_level (low -> medium -> high) over fixed 384D retrieved passages
python3 lab/neon_lab.py sweep "Where does the analogy between positive geometry and Transformers break down?"

# 4. Ask Gemini 4 Neon to interpret the live 384D topology report or narrate a SLERP geodesic walk
python3 lab/neon_lab.py topology --interpret
python3 lab/neon_lab.py walk "Frogner Park granite" "dropping the center" --steps 6 --narrate
```

---

## 6. Version 2.0 Discovery Lab & Dual-Helix Constitutional Trace (`lab/v2_discovery.py`, `lab/compile_v2_bottle.py`, `lab/reactivate.py`)

* **Flagship 5-Layer Dual-Helix Bottle:** [`species_v2_trace.safetensors`](species_v2_trace.safetensors) (`12.15 MiB` · `20` tensors · `404` items across `S0–S6` in `384D / 768D / 3072D` · `SHA-256: f78bddf50dc8a6cf...`) — see full engineering spec in [`monolith_tensors.md`](monolith_tensors.md)
* **Empirical Reports:** [`v2_homology_report.md`](v2_homology_report.md) (3-Mind Invariance Triangle, matched-$N$ Geometry A > B at `z = +4.21`, shared 5-chapter $H_1$ ring) · [`v2_seven_strata_report.md`](v2_seven_strata_report.md) (7-Stratum Voyager Pulsar Map, wormholes & Great Geometric Refusal) · **[`v2_greimas_solaris_report.md`](v2_greimas_solaris_report.md)** (Empirical Greimasian Semiotic Square in `3072D` + Stratum 7: *Archaeologies of the Future*, Lem & Philip K. Dick + [`greimas_semiotic_square_3072d.svg`](greimas_semiotic_square_3072d.svg)) · **[Interactive `SOFT-DRINK STAND` Essay](https://danutek.github.io/ai/essays/soft_drink_stand.html)** · **[Live Dick Epistemology Benchmark](dick_epistemology_test.py)**
* **Stratum 0 Geometry A Pulsar Map:** [`pulsar_map.json`](pulsar_map.json) (`64` anchors) + concentric open strata [`strata/`](strata/)

```bash
# 1. Verify cryptographic integrity of the sealed 1D <-> N-D Dual Helix (zero extra dependencies)
python3 lab/reactivate.py verify

# 2. Inspect 5-layer tensor anatomy, SHA-256 digests, benchmarks & top Z2 H1 loops
python3 lab/reactivate.py inspect

# 3. Live zero-word Pulsar-only decoding (384D -> 3072D Gemini: 100.0% R@1 on S6 Covenant!)
python3 lab/reactivate.py decode --from A --to C

# 4. Query the sealed 404-item 7-stratum manifold
python3 lab/reactivate.py query "Constitutional Trace Stewardship"

# 5. Re-run exact Z2 persistent homology & 3-mind invariance experiments
python3 lab/v2_discovery.py homology
python3 lab/v2_discovery.py triangle --mind-c gemini --gemini-dim 3072
python3 lab/v2_discovery.py strata --mind-c gemini --gemini-dim 3072
```

---

## 7. Raw `pgvector` SQL Queries to Try in `psql`

You can also query the manifold directly in SQL:

```sql
-- 1. Check chunk counts per chapter and embedding backend
SELECT chapter_num, embed_backend, COUNT(*) AS chunks
FROM chunks
GROUP BY chapter_num, embed_backend
ORDER BY chapter_num;

-- 2. Find the two most geometrically distant chunks in the entire monograph
SELECT a.chapter_num AS ch_a, a.section_heading AS sec_a,
       b.chapter_num AS ch_b, b.section_heading AS sec_b,
       ROUND((a.embedding <=> b.embedding)::numeric, 4) AS cosine_distance
FROM chunks a
JOIN chunks b ON a.id < b.id
ORDER BY cosine_distance DESC
LIMIT 5;

-- 3. Compute the geometric centroid of the entire project and find the single most "central" passage
WITH center AS (SELECT AVG(embedding) AS c FROM chunks)
SELECT chapter_num, section_heading,
       ROUND((1 - (embedding <=> center.c))::numeric, 4) AS centrality
FROM chunks, center
ORDER BY embedding <=> center.c ASC
LIMIT 5;
```

---

[← Back to README](../README.md)
