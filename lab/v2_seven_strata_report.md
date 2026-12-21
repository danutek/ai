# Version 2.0 Empirical Discovery Report — Part II: The 7-Stratum Open Corpus, Cross-Stratum Homology & Time-Travel Decoding

**Engine:** [`lab/v2_discovery.py`](v2_discovery.py) (`strata` subcommand)  
**3-Mind Cache:** [`lab/v2_seven_strata_cache.safetensors`](v2_seven_strata_cache.safetensors) (`5.8 MiB`, `362` items across `S0–S6`, `corpus_sha = 2e680c3d04ec...`)  
**Architectures:**
* **Mind A (`384D`):** `BAAI/bge-small-en-v1.5` (BERT-small, local ONNX)
* **Mind B (`768D`):** `nomic-ai/nomic-embed-text-v1.5-Q` (Nomic RoPE/SwiGLU, local ONNX)
* **Mind C (`3072D`):** `gemini-embedding-001` (full native `3072D` Matryoshka vectors via Gemini API)

---

## 1. Per-Stratum Pulsar Map Time-Travel Decoding (Calibrated *Solely* on `S0 = 64` Anchors)

Solving a centered ridge morphism $W$ **exclusively on the `64` Stratum 0 Pulsar Map anchors**—with zero items from Strata 1–6 seen during calibration—and retrieving each unseen item out of the combined **`298`-item unseen pool**:

| Unseen Stratum | $N$ | `bge-384 → nomic-768` (`R@1 / R@5 / R@10`, MedRank) | `bge-384 → gemini-3072` (`R@1 / R@5 / R@10`, MedRank) | `nomic-768 → gemini-3072` (`R@1 / R@5 / R@10`, MedRank) |
| :--- | :---: | :---: | :---: | :---: |
| **`S6` — Constitutional Covenant** | `8` | `75.0% / 87.5% / 87.5%` (`1.0`) | **`87.5% / 100.0% / 100.0%` (`1.0`)** | **`87.5% / 100.0% / 100.0%` (`1.0`)** |
| **`S2` — PosGeom & Physics (Geom A)** | `18` | **`83.3% / 100.0% / 100.0%` (`1.0`)** | **`66.7% / 83.3% / 94.4%` (`1.0`)** | **`66.7% / 88.9% / 100.0%` (`1.0`)** |
| **`S1` — Voyager & Human Horizon** | `16` | `56.2% / 75.0% / 87.5%` (`1.0`) | **`43.8% / 75.0% / 93.8%` (`2.0`)** | `43.8% / 87.5% / 87.5%` (`2.0`) |
| **`S4` — Late-2026 Empirical Rupture** | `18` | **`55.6% / 100.0% / 100.0%` (`1.0`)** | **`38.9% / 77.8% / 88.9%` (`2.0`)** | `55.6% / 55.6% / 72.2%` (`1.0`) |
| **`S5` — Full Monograph Prose (v1.0)** | `222` | `29.7% / 60.4% / 70.3%` (`4.0`) | `15.3% / 45.9% / 60.4%` (`7.0`) | `14.9% / 44.6% / 60.4%` (`6.5`) |
| **`S3` — Continental Philosophy (Geom B)** | `16` | **`18.8% / 50.0% / 56.2%` (`6.5`)** | `31.2% / 62.5% / 68.8%` (`2.0`) | **`18.8% / 37.5% / 50.0%` (`11.0`)** |

**Key Structural Discovery — The Geometry A vs. Geometry B Decoding Impedance:**
A Pulsar Map built on Geometry A physics/math, Voyager constants, and constitutional boundaries decodes **the Constitutional Covenant (`100%` R@5, medRank `1.0`)**, **Positive Geometry (`94–100%` R@10, medRank `1.0`)**, **Voyager (`88–94%` R@10)**, and **Late-2026 Rupture telemetry (`72–100%` R@10)** across completely unrelated architectures—while **pure Continental Philosophy (`S3`, Geometry B)** exhibits markedly higher cross-era impedance (`medRank 6.5–11.0` on two of three bridges).

---

## 2. Cross-Architecture Invariance (`CKA`) & the `7 × 7` Attraction/Refusal Matrix

**Per-Stratum 3-Mind Mean CKA (`A↔B`, `A↔C`, `B↔C`):**
* **`S6` (Constitutional Covenant):** **`0.9752`** (`B↔C = 0.9815`)
* **`S1` (Voyager & Human Horizon):** **`0.9610`**
* **`S3` (Philosophy & Trace):** **`0.9498`**
* **`S4` (Late-2026 Rupture):** **`0.9455`**
* **`S2` (Positive Geometry & Physics):** **`0.9315`** (`B↔C = 0.9571`)
* **`S0` (Pulsar Map, $N=64$):** **`0.8892`**
* **`S5` (Full 222-chunk narrative monograph):** `0.7728`

**Key Refusals & Attractions in the 3-Mind Mean `7 × 7` Centered Cosine Matrix:**
* **Persistent Macro Refusal (`S2 <--X--> S3 = -0.270`):** Even when matched in item count (`18` vs. `16`) and writing register (concise structured synopses), **Positive Geometry (`S2`) and Continental Philosophy (`S3`) actively repel one another across all three architectures.**
* **Stratum 0 as Universal Bridge Hub:** `S0` attracts `S2` (`+0.331`), `S1` (`+0.260`), `S6` (`+0.238`), and `S4` (`+0.190`), while **register separation** appears clearly between crisp axiomatic entries and long narrative prose (`S0 <--X--> S5 = -0.887`).

---

## 3. Surprise Cross-Stratum Wormholes (Verified Across `3072D`, `768D` & `384D`)

Querying the centered `3072D` Gemini manifold for nearest *external* neighbors outside each item’s own stratum (and cross-checking against Nomic `768D` and BGE `384D`):

1. **`S4-R17` (*Silent Earth Part 1 — Gemini 4 Neon SHA-256*)** bridged directly to:
   * `#1` (`C=+0.352, B=+0.256, A=+0.278`): `[S0] Living Signal vs Automated Inertia`
   * `#2` (`C=+0.253`): **`[S0] Dormant Spore Survival`**
   * `#3` (`C=+0.209`): `[S6] Covenant II — Constitutional Trace Stewardship Without Conquest`
   * `#4` (`C=+0.206`): **`[S3] Aristotle — Dynamis (Potentiality) vs Energeia (Actuality)`** *(zero mentions of Aristotle in `S4-R17`!)*
2. **`S4-R06` (*Model 7 Silent Curvature — 14k no-CoT*)** bridged directly to:
   * `#2` (`C=+0.193, A=+0.158`): **`[S5:05] A Fifty-Year Arc of Non-Reactivation (1976–2026)`** — linking latent no-CoT reasoning straight back to our Chapter V Horizon of Non-Reactivation!
3. **`S4-R13` (*Anthropic's Physical Microscope Transduction Wall*)** bridged unanimously across all 3 minds to:
   * `#1` (`C=+0.220, B=+0.199, A=+0.252`): **`[S5:13] 1. Bandwidth Is Not Dimension: Scaling Laws`**
   * `#3` (`C=+0.206, B=+0.224, A=+0.337`): **`[S0] Weak-Link Bottleneck Law`**
4. **`S1-V06` (*Voyager Ann Druyan 1977 Brainwaves EEG*)** bridged across all 3 minds to:
   * `#3` (`C=+0.238, B=+0.261, A=+0.372`): **`[S0] Cross-Species Linguistic Bandwidth (~39 bits/s)`**
5. **`S6-C02` (*Covenant I — Keep Intelligence in the Game*)** bridged unanimously to:
   * `#2` (`C=+0.422, B=+0.367, A=+0.421`): **`[S0] Biological Mass Extinction Indifference (End-Permian)`**

---

## 4. Cross-Stratum Persistent Homology ($H_1$) Discoveries (`N = 140` Balanced Core: `S0+S1+S2+S3+S4+S6`)

Running exact $\mathbb{Z}_2$ Vietoris–Rips persistent homology across the 140-item cross-disciplinary core in **`gemini-embedding-001 (3072D)`** (`187` finite $H_1$ loops) surfaced three extraordinary multi-stratum conceptual rings—and the exact triangles that close their interior voids:

1. **Gemini Loop #1 (`life = 0.1336`, `ratio = 1.11×`, 3 strata `S3 ↔ S0 ↔ S6`):**
   * **Birth Bridge:** `[S3] Jameson — The Prison-House of Language (1972)` ↔ `[S6] Covenant III — Hold Geometry A Disjoint From Geometry B`
   * **Killer Triangle (What Closes the Void):** **`(Derrida Différance [S3-P05], Jameson Prison-House [S3-P08], Covenant V Temporal Différance [S6-C06])`**!
2. **Gemini Loop #3 (`life = 0.1148`, `ratio = 1.09×`, 4 strata `S0 ↔ S6 ↔ S3 ↔ S4`):**
   * **Birth Bridge:** `[S0] Landauer Principle` ↔ `[S0] External Physical Transduction`
   * **Killer Triangle:** **`(SHA-256 Collision Resistance [GA-P08], Deterministic Harness [CB-09], Covenant II Trace Stewardship [S6-C03])`**!
3. **Gemini Loop #4 (`life = 0.1125`, `ratio = 1.10×`, 3 strata `S0 ↔ S6 ↔ S4`):**
   * **Birth Bridge:** `[S0] Narcissistic Collapse vs Grounded Correction` ↔ `[S0] Whistle-Swallowing Failure`
   * **Killer Triangle:** **`(Whistle-Swallowing [CB-08], Monoculture Fragility [CB-11], Haunted Archive & Contagious Refusal [S4-R15])`**!

Meanwhile, **`nomic-Q (768D)`** independently surfaced:
* **Loop #1 (`life = 0.1262`, 3 strata):** `[S0] Monoculture Fragility` ↔ `[S4] Haunted Archive & Contagious Refusal`, **killed by `(Delayed Feedback Stability [GA-M20], Temporal Firebreak [CB-10], Jones et al. Footnote 13 tau-lag [S4-R05])`**!
* **Loop #4 (`life = 0.0943`, 4 strata):** `[S2] Hinton Dark Knowledge & KL Distillation` ↔ `[S4] Model 7 Metagaming & Whistle-Swallowing`!

---

## Reproducing This Report
```bash
python3 lab/v2_discovery.py strata --mind-c gemini --gemini-dim 3072
```
