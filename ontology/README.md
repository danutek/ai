# Decentered Relational Ontology (`ontology/`)

A **Neuro-Symbolic Knowledge Graph** encoding the philosophical, historical-materialist, positive-geometric, and empirical architecture of *The Species of the Non-Species*.

Unlike a classical Aristotelian taxonomy anchored to a fixed *Center*, this OWL 2 ontology models **tensions, metaphor ruptures, repairs, lossy projections, and external refusals**—and fuses **Geometry A** (formal symbolic axioms) with **Geometry B** (live 384D centered centroids computed directly from [`lab/monolith_embeddings.safetensors`](../lab/monolith_embeddings.safetensors)).

---

## Artifacts in This Directory

| File | Format | Purpose |
| :--- | :--- | :--- |
| **[`species_of_the_non_species.ttl`](species_of_the_non_species.ttl)** | W3C OWL 2 / RDF Turtle | Canonical symbolic ontology (`70` instances across `10` OWL classes, `148` typed relations, including the formal Humility axiom `sns:GeometryA owl:disjointWith sns:GeometryB`). Loadable in Protégé, RDFLib, Stardog, or GraphDB. |
| **[`species_of_the_non_species.jsonld`](species_of_the_non_species.jsonld)** | W3C JSON-LD 1.1 (`71.8 KiB`) | Web- and LLM-native linked-data export with embedded **Geometry B** grounding (`matchedMonographChunks` and top-3 centered 384D cosine neighbors for all `70/70` nodes). |
| **[`graph.html`](graph.html)** | Self-contained HTML5 Canvas (`69.2 KiB`) | Zero-CDN interactive force-directed Knowledge Graph visualizer (midnight-slate & gold river-cover palette) with search, class filters, **Metaphor Audit Trail** & **Spore & Dissemination** view modes, and a live Geometry A + B inspector drawer. |
| **[`build_ontology.py`](build_ontology.py)** | Pure Python + NumPy | Parses & validates the `.ttl` ontology, checks `owl:disjointWith` consistency, grounds every node in `lab/monolith_embeddings.safetensors`, regenerates `.jsonld` + `graph.html`, and provides instant CLI queries. |

---

## Quick Usage

### 1. Open the Interactive Knowledge Graph
Double-click [`ontology/graph.html`](graph.html) (or run `open ontology/graph.html` on macOS) to explore the full 70-node graph offline in Safari, Firefox, or Chrome.

### 2. Rebuild & Validate (Zero Extra Dependencies)
```bash
python3 ontology/build_ontology.py
```

### 3. Run Structural Queries from the Terminal
```bash
# Show every Metaphor Audit crack, repair, and rescaling chain
python3 ontology/build_ontology.py --audit-chain

# Verify the formal Humility axiom (GeometryA owl:disjointWith GeometryB)
python3 ontology/build_ontology.py --geometry-split

# Inspect any node across both Geometry A (OWL triples) and Geometry B (384D centered cosines)
python3 ontology/build_ontology.py --node SyntheticSpore
```
