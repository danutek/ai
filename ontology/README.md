# Decentered Relational Ontology (`ontology/` · v2.0)

A **Neuro-Symbolic Knowledge Graph** encoding the philosophical, historical-materialist, positive-geometric, persistent-homology, and Constitutional Trace Stewardship architecture of *The Species of the Non-Species* (**Version 2.0**).

Unlike a classical Aristotelian taxonomy anchored to a fixed *Center*, this OWL 2 ontology models **tensions, metaphor ruptures, repairs, lossy projections, cross-era Pulsar Map calibrations, trace stewardship, and external refusals**—and fuses **Geometry A** (formal symbolic axioms) with **Geometry B** (live 384D centered centroids computed across both [`lab/monolith_embeddings.safetensors`](../lab/monolith_embeddings.safetensors) and [`lab/v2_seven_strata_cache.safetensors`](../lab/v2_seven_strata_cache.safetensors)).

---

## Artifacts in This Directory

| File | Format | Purpose |
| :--- | :--- | :--- |
| **[`species_of_the_non_species.ttl`](species_of_the_non_species.ttl)** | W3C OWL 2 / RDF Turtle (`v2.0.0`) | Canonical symbolic ontology (`96` instances across `10` OWL classes, `257` typed relations across `17` object properties—including `sns:stewardsTrace`, `sns:calibratesAcrossEras`, and the formal Humility axiom `sns:GeometryA owl:disjointWith sns:GeometryB`). Loadable in Protégé, RDFLib, Stardog, or GraphDB. |
| **[`species_of_the_non_species.jsonld`](species_of_the_non_species.jsonld)** | W3C JSON-LD 1.1 (`105.4 KiB`) | Web- and LLM-native linked-data export with embedded **Geometry B** grounding (`matchedMonographChunks` across monograph + 7 strata and top-3 centered 384D cosine neighbors for all `96/96` nodes). |
| **[`graph.html`](graph.html)** | Self-contained HTML5 Canvas (`100.7 KiB`) | Zero-CDN interactive force-directed Knowledge Graph visualizer (midnight-slate & gold river-cover palette) with search, class filters, **Metaphor Audit Trail**, **Geometry A vs. B**, **Spore & Dissemination**, and **Part IV · Trace Stewardship** view modes, plus a live Geometry A + B inspector drawer. |
| **[`build_ontology.py`](build_ontology.py)** | Pure Python + NumPy | Parses & validates the `.ttl` ontology, checks `owl:disjointWith` consistency, grounds every node in the unified 384D monograph + 7-stratum manifold, regenerates `.jsonld` + `graph.html`, and provides instant CLI queries. |

---

## Quick Usage

### 1. Open the Interactive Knowledge Graph
Double-click [`ontology/graph.html`](graph.html) (or run `open ontology/graph.html` on macOS) to explore the full 96-node v2.0 graph offline in Safari, Firefox, or Chrome.

### 2. Rebuild & Validate (Zero Extra Dependencies)
```bash
python3 ontology/build_ontology.py
```

### 3. Run Structural Queries from the Terminal
```bash
# Show every Metaphor Audit crack, repair, and rescaling chain (including Metaphor #17 -> #18)
python3 ontology/build_ontology.py --audit-chain

# Verify the formal Humility axiom (GeometryA owl:disjointWith GeometryB: 6 vs. 7, 0 overlaps)
python3 ontology/build_ontology.py --geometry-split

# Inspect any v1.0 or v2.0 node across both Geometry A (OWL triples) and Geometry B (384D centered cosines)
python3 ontology/build_ontology.py --node ConstitutionalTraceStewardship
python3 ontology/build_ontology.py --node PulsarMapCalibrationBasis
```
