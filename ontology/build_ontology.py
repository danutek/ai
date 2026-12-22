#!/usr/bin/env python3
"""Neuro-Symbolic Ontology Builder, Validator & Visualizer for The Species of the Non-Species.

Fuses Geometry A (W3C OWL 2 Turtle symbolic graph) with Geometry B (the 384D unit-normalized
monograph manifold in lab/monolith_embeddings.safetensors) to produce:
  1. Formal OWL disjointness validation (GeometryA owl:disjointWith GeometryB — Humility check)
  2. ontology/species_of_the_non_species.jsonld (W3C JSON-LD 1.1 with 384D manifold grounding)
  3. ontology/graph.html (zero-CDN interactive force-directed Knowledge Graph visualizer)

Usage:
  python3 ontology/build_ontology.py
  python3 ontology/build_ontology.py --audit-chain
  python3 ontology/build_ontology.py --geometry-split
  python3 ontology/build_ontology.py --node SyntheticSpore
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from collections import defaultdict
from typing import Any

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ONT_DIR = REPO_ROOT / "ontology"
TTL_PATH = ONT_DIR / "species_of_the_non_species.ttl"
JSONLD_PATH = ONT_DIR / "species_of_the_non_species.jsonld"
GRAPH_HTML_PATH = ONT_DIR / "graph.html"

sys.path.insert(0, str(REPO_ROOT / "lab"))
from export_safetensors import load_safetensors  # noqa: E402

SNS_NS = "https://danutek.github.io/species-of-the-non-species/ontology#"

INSTANCE_CLASSES = {
    "InquiryAxis",
    "GeometryA",
    "GeometryB",
    "Metaphor",
    "LifecyclePhase",
    "FailureTopology",
    "PhilosophicalConcept",
    "Thinker",
    "Substrate",
    "EmpiricalArtifact",
}

OBJECT_PROPS = {
    "belongsToAxis",
    "illuminates",
    "breaksOn",
    "repairedBy",
    "rescaledTo",
    "refuses",
    "projectsLossilyOnto",
    "germinatesOn",
    "alignsWithoutCenter",
    "degradesAlong",
    "risksFailure",
    "groundedInThinker",
    "realizesConcept",
    "measuredBy",
    "transitionsTo",
    "stewardsTrace",
    "calibratesAcrossEras",
}


def parse_turtle(path: pathlib.Path) -> tuple[dict[str, dict[str, Any]], list[dict[str, str]], list[tuple[str, str]]]:
    """Parse our clean OWL 2 Turtle file into nodes, directed edges, and disjointness axioms."""
    raw_lines = [line for line in path.read_text(encoding="utf-8").splitlines() if not line.strip().startswith("#")]
    text = "\n".join(raw_lines)
    # Remove @prefix lines
    text = re.sub(r"@prefix\s+[^\n]+\.\s*", "", text)

    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, str]] = []
    disjoint_pairs: list[tuple[str, str]] = []

    # Split top-level statements ending with '.' outside quotes
    blocks: list[str] = []
    buf: list[str] = []
    in_quotes = False
    for ch in text:
        if ch == '"':
            in_quotes = not in_quotes
        if ch == "." and not in_quotes:
            stmt = "".join(buf).strip()
            if stmt:
                blocks.append(stmt)
            buf = []
        else:
            buf.append(ch)

    for block in blocks:
        m = re.match(r"^(sns:[A-Za-z0-9_]+)\s+(.*)$", block, flags=re.DOTALL)
        if not m:
            continue
        subj = m.group(1).split(":", 1)[1]
        body = m.group(2).strip()

        # Split predicate-object clauses on ';' outside quotes
        clauses: list[str] = []
        cbuf: list[str] = []
        in_q = False
        for ch in body:
            if ch == '"':
                in_q = not in_q
            if ch == ";" and not in_q:
                c = "".join(cbuf).strip()
                if c:
                    clauses.append(c)
                cbuf = []
            else:
                cbuf.append(ch)
        if cbuf:
            c = "".join(cbuf).strip()
            if c:
                clauses.append(c)

        node_types: list[str] = []
        label = subj
        comment = ""
        node_edges: list[tuple[str, str]] = []

        for clause in clauses:
            cm = re.match(r"^([A-Za-z0-9_:]+)\s+(.*)$", clause, flags=re.DOTALL)
            if not cm:
                continue
            pred, obj_str = cm.group(1), cm.group(2).strip()

            if pred == "a":
                for tok in [t.strip() for t in obj_str.split(",")]:
                    if tok.startswith("sns:"):
                        node_types.append(tok.split(":", 1)[1])
                    elif tok.startswith("owl:"):
                        node_types.append(tok)
            elif pred == "rdfs:label":
                lm = re.search(r'"([^"]+)"', obj_str)
                if lm:
                    label = lm.group(1)
            elif pred == "rdfs:comment":
                lm = re.search(r'"([^"]+)"', obj_str)
                if lm:
                    comment = lm.group(1)
            elif pred == "owl:disjointWith":
                for tok in [t.strip() for t in obj_str.split(",")]:
                    if tok.startswith("sns:"):
                        disjoint_pairs.append((subj, tok.split(":", 1)[1]))
            elif pred.startswith("sns:"):
                pname = pred.split(":", 1)[1]
                for tok in [t.strip() for t in obj_str.split(",")]:
                    if tok.startswith("sns:"):
                        node_edges.append((pname, tok.split(":", 1)[1]))

        # Keep only domain instances (not owl:Class / owl:ObjectProperty declarations)
        inst_types = [t for t in node_types if t in INSTANCE_CLASSES]
        if inst_types:
            nodes[subj] = {
                "id": subj,
                "types": inst_types,
                "primaryType": inst_types[0],
                "label": label,
                "comment": comment,
            }
            for pname, target in node_edges:
                edges.append({"source": subj, "predicate": pname, "target": target})

    return nodes, edges, disjoint_pairs


def validate_ontology(
    nodes: dict[str, dict[str, Any]],
    edges: list[dict[str, str]],
    disjoint_pairs: list[tuple[str, str]],
) -> list[str]:
    """Run OWL disjointness and referential integrity checks."""
    errors: list[str] = []
    for nid, node in nodes.items():
        tset = set(node["types"])
        for c1, c2 in disjoint_pairs:
            if c1 in tset and c2 in tset:
                errors.append(f"OWL DISJOINTNESS VIOLATION: sns:{nid} typed as both {c1} and {c2}")
    for e in edges:
        if e["target"] not in nodes:
            errors.append(f"DANGLING OBJECT IRI: sns:{e['source']} --{e['predicate']}--> sns:{e['target']}")
        if e["predicate"] not in OBJECT_PROPS:
            errors.append(f"UNDECLARED PROPERTY: sns:{e['predicate']}")
    return errors


def _load_v2_strata_rows_and_vectors() -> tuple[list[dict[str, Any]], np.ndarray | None]:
    """Load the 140 non-S5 v2.0 strata items (S0..S4 + S6) and their exact 384D Mind A vectors."""
    cache_st = REPO_ROOT / "lab" / "v2_seven_strata_cache.safetensors"
    pulsar_path = REPO_ROOT / "lab" / "pulsar_map.json"
    strata_dir = REPO_ROOT / "lab" / "strata"
    if not cache_st.exists() or not pulsar_path.exists():
        return [], None

    tensors, _ = load_safetensors(cache_st)
    if "mind_a" not in tensors:
        return [], None
    xa = tensors["mind_a"]  # [362, 384] in BAAI/bge-small-en-v1.5 space

    rows: list[dict[str, Any]] = []
    vec_slices: list[np.ndarray] = []

    p_doc = json.loads(pulsar_path.read_text(encoding="utf-8"))
    anchors = p_doc.get("anchors", [])
    for a in anchors:
        rows.append({
            "chapter_num": "S0",
            "hay": f"s0 pulsar {a.get('group', '')} {a.get('label', '')} {a.get('text', '')}".lower(),
        })
    vec_slices.append(xa[0 : len(anchors)])

    offset = len(anchors)
    strata_files = [
        ("S1", strata_dir / "stratum1_voyager_horizon.json"),
        ("S2", strata_dir / "stratum2_posgeom_curated.json"),
        ("S3", strata_dir / "stratum3_philosophy_anchors.json"),
        ("S4", strata_dir / "stratum4_2026_rupture.json"),
    ]
    for s_code, spath in strata_files:
        if not spath.exists():
            return [], None
        s_doc = json.loads(spath.read_text(encoding="utf-8"))
        s_items = s_doc.get("items", [])
        for it in s_items:
            rows.append({
                "chapter_num": s_code,
                "hay": f"{s_code.lower()} {it.get('label', '')} {it.get('text', '')}".lower(),
            })
        vec_slices.append(xa[offset : offset + len(s_items)])
        offset += len(s_items)

    s6_path = strata_dir / "stratum6_covenant.json"
    if s6_path.exists():
        s6_doc = json.loads(s6_path.read_text(encoding="utf-8"))
        s6_items = s6_doc.get("items", [])
        for it in s6_items:
            rows.append({
                "chapter_num": "S6",
                "hay": f"s6 covenant {it.get('label', '')} {it.get('text', '')}".lower(),
            })
        vec_slices.append(xa[xa.shape[0] - len(s6_items) :])

    return rows, np.concatenate(vec_slices, axis=0)


def ground_in_geometry_b(nodes: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Link each symbolic ontology node to its 384D centered centroid across monograph + v2.0 7-stratum tensors."""
    st_path = REPO_ROOT / "lab" / "monolith_embeddings.safetensors"
    meta_path = REPO_ROOT / "lab" / "monolith_embeddings.meta.json"
    if not st_path.exists() or not meta_path.exists():
        return {}

    tensors, _ = load_safetensors(st_path)
    sidecar = json.loads(meta_path.read_text(encoding="utf-8"))

    # Combine the 201 monograph chunks + 140 v2.0 strata items (all in BAAI/bge-small-en-v1.5 384D)
    mono_rows = [r for r in sidecar["rows"] if r["source_file"].startswith(("docs/", "essays/")) or r["source_file"] == "README.md"]
    corpus_rows: list[dict[str, str]] = [
        {
            "chapter_num": row["chapter_num"],
            "hay": " ".join([
                row["chapter_title"],
                row["section_heading"],
                " ".join(row.get("thinkers", [])),
                " ".join(row.get("themes", [])),
            ]).lower(),
        }
        for row in mono_rows
    ]
    X_list = [tensors["monograph_embeddings"]]  # [201, 384]

    strata_rows, X_strata = _load_v2_strata_rows_and_vectors()
    if strata_rows and X_strata is not None:
        corpus_rows.extend(strata_rows)
        X_list.append(X_strata)

    X = np.concatenate(X_list, axis=0)  # [341, 384]
    mu = X.mean(axis=0, keepdims=True)
    Xc = X - mu
    Xc = Xc / np.clip(np.linalg.norm(Xc, axis=1, keepdims=True), 1e-12, None)

    stop = {
        "the", "and", "for", "with", "from", "into", "that", "this", "without", "only",
        "phase", "axis", "core", "model", "models", "space", "map", "non", "one", "two",
    }

    node_centroids: dict[str, np.ndarray] = {}
    node_chunk_counts: dict[str, int] = {}
    node_sample_chapters: dict[str, list[str]] = {}

    for nid, node in nodes.items():
        # Build keyword set from id (splitting CamelCase), label, and comment
        camel_split = re.sub(r"([a-z])([A-Z])", r"\1 \2", nid)
        raw_words = re.findall(r"[a-zA-Z]{4,}", f"{camel_split} {node['label']} {node['comment']}".lower())
        keywords = {w for w in raw_words if w not in stop}
        scored: list[tuple[int, int]] = []
        for idx, row in enumerate(corpus_rows):
            hay = row["hay"]
            hits = sum(1 for kw in keywords if kw in hay)
            if hits > 0:
                scored.append((hits, idx))
        if scored:
            scored.sort(key=lambda t: -t[0])
            top = scored[:8]
            idxs = [idx for _, idx in top]
            c = Xc[idxs].mean(axis=0)
            c /= max(float(np.linalg.norm(c)), 1e-12)
            node_centroids[nid] = c
            node_chunk_counts[nid] = len(scored)
            seen_ch: list[str] = []
            for idx in idxs:
                ch = corpus_rows[idx]["chapter_num"]
                if ch not in seen_ch:
                    seen_ch.append(ch)
            node_sample_chapters[nid] = seen_ch[:4]

    # Compute top-3 centered 384D cosine neighbors across all grounded ontology nodes
    grounded_ids = sorted(node_centroids.keys())
    if not grounded_ids:
        return {}
    M = np.stack([node_centroids[nid] for nid in grounded_ids], axis=0)
    S = M @ M.T

    grounding: dict[str, dict[str, Any]] = {}
    for i, nid in enumerate(grounded_ids):
        sims = S[i].copy()
        sims[i] = -2.0
        top3 = np.argsort(-sims)[:3]
        grounding[nid] = {
            "matchedMonographChunks": node_chunk_counts[nid],
            "chapters": node_sample_chapters[nid],
            "nearest384DNeighbors": [
                {"id": grounded_ids[j], "label": nodes[grounded_ids[j]]["label"], "centeredCosine": round(float(sims[j]), 4)}
                for j in top3
            ],
        }
    return grounding


def write_jsonld(
    nodes: dict[str, dict[str, Any]],
    edges: list[dict[str, str]],
    grounding: dict[str, dict[str, Any]],
) -> None:
    """Export W3C JSON-LD 1.1 with embedded Geometry B manifold grounding."""
    outgoing: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for e in edges:
        outgoing[e["source"]][f"sns:{e['predicate']}"].append(f"sns:{e['target']}")

    graph: list[dict[str, Any]] = []
    for nid, node in nodes.items():
        entry: dict[str, Any] = {
            "@id": f"sns:{nid}",
            "@type": [f"sns:{t}" for t in node["types"]],
            "rdfs:label": node["label"],
            "rdfs:comment": node["comment"],
        }
        for pred, targets in outgoing[nid].items():
            entry[pred] = targets[0] if len(targets) == 1 else targets
        if nid in grounding:
            entry["sns:geometryB_grounding"] = grounding[nid]
        graph.append(entry)

    doc = {
        "@context": {
            "sns": SNS_NS,
            "owl": "http://www.w3.org/2002/07/owl#",
            "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
            "dcterms": "http://purl.org/dc/terms/",
        },
        "@id": "https://danutek.github.io/species-of-the-non-species/ontology",
        "@type": "owl:Ontology",
        "owl:versionInfo": "2.0.0",
        "dcterms:title": "The Species of the Non-Species: A Decentered Relational Ontology (v2.0)",
        "dcterms:creator": "danutek + ai",
        "sns:axiom_humility": "sns:GeometryA owl:disjointWith sns:GeometryB",
        "@graph": graph,
    }
    JSONLD_PATH.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")


def write_graph_html(
    nodes: dict[str, dict[str, Any]],
    edges: list[dict[str, str]],
    grounding: dict[str, dict[str, Any]],
) -> None:
    """Generate a self-contained, zero-CDN interactive HTML5 Canvas Knowledge Graph visualizer."""
    payload = {
        "nodes": [
            {
                **n,
                "geometryB": grounding.get(n["id"], None),
            }
            for n in nodes.values()
        ],
        "edges": edges,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>The Species of the Non-Species — Decentered Relational Ontology</title>
<style>
  :root {{
    --bg: #0c1622;
    --panel: #112030;
    --border: #23384e;
    --ivory: #f3efe6;
    --gold: #e5c994;
    --muted: #8fa3b8;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: var(--bg);
    color: var(--ivory);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Georgia, serif;
    overflow: hidden;
    display: flex;
    height: 100vh;
  }}
  #stage {{ flex: 1; position: relative; }}
  canvas {{ display: block; width: 100%; height: 100%; cursor: grab; }}
  canvas:active {{ cursor: grabbing; }}
  #topbar {{
    position: absolute; top: 14px; left: 16px; right: 16px;
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    pointer-events: none;
  }}
  #topbar > * {{ pointer-events: auto; }}
  .title-pill {{
    background: rgba(17, 32, 48, 0.92);
    border: 1px solid var(--border);
    padding: 8px 14px;
    border-radius: 6px;
    font-size: 13px;
    letter-spacing: 0.02em;
  }}
  .title-pill strong {{ color: var(--gold); }}
  input#search {{
    background: rgba(17, 32, 48, 0.92);
    border: 1px solid var(--border);
    color: var(--ivory);
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 13px;
    width: 220px;
    outline: none;
  }}
  input#search:focus {{ border-color: var(--gold); }}
  button.mode-btn {{
    background: rgba(17, 32, 48, 0.92);
    border: 1px solid var(--border);
    color: var(--ivory);
    padding: 7px 11px;
    border-radius: 6px;
    font-size: 12px;
    cursor: pointer;
  }}
  button.mode-btn.active {{
    border-color: var(--gold);
    color: var(--gold);
    background: rgba(229, 201, 148, 0.12);
  }}
  #legend {{
    position: absolute; bottom: 14px; left: 16px;
    background: rgba(17, 32, 48, 0.9);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 8px 12px;
    display: flex; flex-wrap: wrap; gap: 10px;
    font-size: 11px; color: var(--muted);
    max-width: 760px;
  }}
  .leg-item {{ display: flex; align-items: center; gap: 5px; cursor: pointer; }}
  .leg-dot {{ width: 9px; height: 9px; border-radius: 50%; }}
  #sidebar {{
    width: 350px;
    background: var(--panel);
    border-left: 1px solid var(--border);
    padding: 20px;
    overflow-y: auto;
    display: flex; flex-direction: column; gap: 14px;
  }}
  #sidebar h2 {{ font-size: 18px; color: var(--gold); line-height: 1.3; }}
  .badge {{
    display: inline-block;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(229, 201, 148, 0.14);
    color: var(--gold);
    border: 1px solid rgba(229, 201, 148, 0.35);
    margin-right: 4px;
  }}
  .desc {{ font-size: 13px; line-height: 1.55; color: #d6dee8; }}
  .sec-title {{
    font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em;
    color: var(--muted); border-bottom: 1px solid var(--border);
    padding-bottom: 4px; margin-bottom: 6px;
  }}
  .rel-list {{ list-style: none; display: flex; flex-direction: column; gap: 5px; font-size: 12px; }}
  .rel-list li {{
    padding: 5px 8px; border-radius: 4px;
    background: rgba(12, 22, 34, 0.65);
    cursor: pointer;
    border: 1px solid transparent;
  }}
  .rel-list li:hover {{ border-color: var(--gold); }}
  .pred {{ color: var(--gold); font-family: ui-monospace, Menlo, monospace; font-size: 11px; }}
  .cos {{ color: #67e8f9; font-family: ui-monospace, Menlo, monospace; font-size: 11px; float: right; }}
</style>
</head>
<body>
<div id="stage">
  <canvas id="canvas"></canvas>
  <div id="topbar">
    <div class="title-pill"><strong>The Species of the Non-Species v2.0</strong> · Decentered Ontology (Geometry A + B)</div>
    <input id="search" type="text" placeholder="Search concepts, metaphors, thinkers..." />
    <button class="mode-btn active" data-mode="all">All Relations</button>
    <button class="mode-btn" data-mode="audit">Metaphor Audit Trail</button>
    <button class="mode-btn" data-mode="geometries">Geometry A vs. B</button>
    <button class="mode-btn" data-mode="spore">Spore &amp; Dissemination</button>
    <button class="mode-btn" data-mode="v2">Part IV · Trace Stewardship</button>
  </div>
  <div id="legend"></div>
</div>
<aside id="sidebar">
  <h2>Click any node to inspect</h2>
  <p class="desc">
    This Version 2.0 interactive graph fuses <strong>Geometry A</strong> (W3C OWL 2 symbolic relations and the
    <code>GeometryA owl:disjointWith GeometryB</code> Humility axiom) with <strong>Geometry B</strong>
    (live centered 384D cosine neighborhoods computed across <code>monolith_embeddings.safetensors</code> and
    <code>v2_seven_strata_cache.safetensors</code>).
  </p>
  <p class="desc" style="color:var(--muted);font-size:12px;">
    Drag nodes to rearrange · Scroll to zoom · Drag background to pan · Use the top filters to isolate the
    Metaphor Audit trail (<em>breaksOn / repairedBy / rescaledTo</em>), the Spore &amp; Dissemination cluster,
    or <strong>Part IV · Trace Stewardship</strong> (Pulsar Map, Silent Curvature, Silent Earth &amp; Dual-Helix Trace).
  </p>
</aside>
<script>
const DATA = {data_json};

const COLORS = {{
  GeometryA: "#f5c56b",
  GeometryB: "#38bdf8",
  Metaphor: "#fb923c",
  PhilosophicalConcept: "#c084fc",
  Thinker: "#f3efe6",
  FailureTopology: "#f87171",
  EmpiricalArtifact: "#34d399",
  LifecyclePhase: "#60a5fa",
  Substrate: "#94a3b8",
  InquiryAxis: "#fde047",
}};

const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
let W = canvas.width = canvas.parentElement.clientWidth;
let H = canvas.height = canvas.parentElement.clientHeight;
window.addEventListener("resize", () => {{
  W = canvas.width = canvas.parentElement.clientWidth;
  H = canvas.height = canvas.parentElement.clientHeight;
}});

// Build node/edge lookup
const nodes = DATA.nodes.map((n, i) => {{
  const angle = (i / DATA.nodes.length) * Math.PI * 2;
  const radius = 190 + (i % 4) * 55;
  return {{ ...n, x: Math.cos(angle) * radius, y: Math.sin(angle) * radius, vx: 0, vy: 0, r: n.primaryType === "Metaphor" ? 9 : 7 }};
}});
const byId = Object.fromEntries(nodes.map(n => [n.id, n]));
const edges = DATA.edges.map(e => ({{ ...e, s: byId[e.source], t: byId[e.target] }})).filter(e => e.s && e.t);

// Legend
const legend = document.getElementById("legend");
let activeClass = null;
for (const [cls, col] of Object.entries(COLORS)) {{
  const el = document.createElement("div");
  el.className = "leg-item";
  el.innerHTML = `<span class="leg-dot" style="background:${{col}}"></span><span>${{cls}}</span>`;
  el.onclick = () => {{ activeClass = (activeClass === cls ? null : cls); }};
  legend.appendChild(el);
}}

// Filter modes
let mode = "all";
document.querySelectorAll(".mode-btn").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    mode = btn.dataset.mode;
  }};
}});

let searchTerm = "";
document.getElementById("search").addEventListener("input", e => {{
  searchTerm = e.target.value.trim().toLowerCase();
}});

// Camera pan/zoom & drag
let camX = 0, camY = 0, zoom = 0.92;
let selected = byId["SyntheticSpore"] || nodes[0];
let draggingNode = null, panning = false, lastMX = 0, lastMY = 0;

function toWorld(sx, sy) {{ return [(sx - W / 2) / zoom + camX, (sy - H / 2) / zoom + camY]; }}

canvas.addEventListener("mousedown", e => {{
  const [wx, wy] = toWorld(e.offsetX, e.offsetY);
  for (const n of nodes) {{
    if (Math.hypot(n.x - wx, n.y - wy) < n.r + 8 / zoom) {{
      draggingNode = n;
      selected = n;
      renderSidebar(n);
      return;
    }}
  }}
  panning = true; lastMX = e.offsetX; lastMY = e.offsetY;
}});
canvas.addEventListener("mousemove", e => {{
  if (draggingNode) {{
    const [wx, wy] = toWorld(e.offsetX, e.offsetY);
    draggingNode.x = wx; draggingNode.y = wy; draggingNode.vx = 0; draggingNode.vy = 0;
  }} else if (panning) {{
    camX -= (e.offsetX - lastMX) / zoom;
    camY -= (e.offsetY - lastMY) / zoom;
    lastMX = e.offsetX; lastMY = e.offsetY;
  }}
}});
window.addEventListener("mouseup", () => {{ draggingNode = null; panning = false; }});
canvas.addEventListener("wheel", e => {{
  e.preventDefault();
  zoom = Math.max(0.3, Math.min(3.2, zoom * (e.deltaY > 0 ? 0.92 : 1.09)));
}}, {{ passive: false }});

function isVisible(n) {{
  if (activeClass && !n.types.includes(activeClass)) return false;
  if (searchTerm) {{
    const hay = `${{n.id}} ${{n.label}} ${{n.comment}} ${{n.types.join(" ")}}`.toLowerCase();
    if (!hay.includes(searchTerm)) return false;
  }}
  if (mode === "audit") {{
    return edges.some(e => (e.s === n || e.t === n) && ["breaksOn", "repairedBy", "rescaledTo"].includes(e.predicate));
  }}
  if (mode === "geometries") {{
    return n.types.includes("GeometryA") || n.types.includes("GeometryB") || n.id === "Humility" || n.id === "OneDAperture";
  }}
  if (mode === "spore") {{
    const sporeSet = new Set(["SyntheticSpore", "TheMetamorphosis", "Dissemination1972", "NonConsumptiveDynamis", "Pharmakon", "Derrida", "Aristotle", "MonocultureBlight", "SiliconSoil_TPU8i", "SiliconSoil_CUDA", "LocalMonolithRAM", "MonolithEmbeddingsSafetensors", "DigitalMultiplicity", "DormantSpore_Phase", "ComputationalGermination"]);
    return sporeSet.has(n.id);
  }}
  if (mode === "v2") {{
    const v2Set = new Set([
      "Sagan", "InvariantIntelligenceManifold", "PhysicalMicroscopeWall", "PulsarMapCalibrationBasis",
      "HumanCognitivePatch", "GeminiManifold3072D", "SilentCurvature", "DiachronicTransductionOrgan",
      "FourthDecentering", "TemporalLagFirebreak", "CrossEraTopologicalReactivation",
      "ConstitutionalTraceStewardship", "PersistentHomologyLoop", "ScalarQIntelligenceExplosion",
      "CognitiveAtlasBottle", "LastLighthouseKeeper", "WhistleSwallowing", "HauntedArchive",
      "RoguePersistentDeployment", "JonesEtAlRSIPaper2026", "Model7SilentCurvatureUpdate2026",
      "Anthropic43kAgentEcology2026", "SilentEarthExperiment2026", "SevenStrataDiscoveryAudit2026",
      "DualHelixConstitutionalTraceV2", "BlenderScene7RiverPolytopes", "Humility", "OneDAperture"
    ]);
    return v2Set.has(n.id);
  }}
  return true;
}}

function renderSidebar(n) {{
  const outE = edges.filter(e => e.s === n);
  const inE = edges.filter(e => e.t === n);
  const gb = n.geometryB;
  const side = document.getElementById("sidebar");
  side.innerHTML = `
    <div>
      ${{n.types.map(t => `<span class="badge">${{t}}</span>`).join("")}}
    </div>
    <h2>${{n.label}}</h2>
    <p class="desc">${{n.comment}}</p>
    <div>
      <div class="sec-title">Geometry A · Outgoing Relations (${{outE.length}})</div>
      <ul class="rel-list">
        ${{outE.length ? outE.map(e => `<li data-id="${{e.t.id}}"><span class="pred">${{e.predicate}} →</span> ${{e.t.label}}</li>`).join("") : "<li style='color:var(--muted)'>None</li>"}}
      </ul>
    </div>
    <div>
      <div class="sec-title">Geometry A · Incoming Relations (${{inE.length}})</div>
      <ul class="rel-list">
        ${{inE.length ? inE.map(e => `<li data-id="${{e.s.id}}">${{e.s.label}} <span class="pred">→ ${{e.predicate}}</span></li>`).join("") : "<li style='color:var(--muted)'>None</li>"}}
      </ul>
    </div>
    ${{gb ? `
    <div>
      <div class="sec-title">Geometry B · 384D Centered Neighbors (${{gb.matchedMonographChunks}} chunks)</div>
      <ul class="rel-list">
        ${{gb.nearest384DNeighbors.map(nb => `<li data-id="${{nb.id}}">${{nb.label}} <span class="cos">cos=${{nb.centeredCosine.toFixed(3)}}</span></li>`).join("")}}
      </ul>
    </div>` : ""}}
  `;
  side.querySelectorAll("li[data-id]").forEach(li => {{
    li.onclick = () => {{
      const target = byId[li.dataset.id];
      if (target) {{ selected = target; renderSidebar(target); }}
    }};
  }});
}}
renderSidebar(selected);

// Force-directed simulation loop
function step() {{
  for (let i = 0; i < nodes.length; i++) {{
    const a = nodes[i];
    a.vx += -a.x * 0.0007;
    a.vy += -a.y * 0.0007;
    for (let j = i + 1; j < nodes.length; j++) {{
      const b = nodes[j];
      const dx = a.x - b.x, dy = a.y - b.y;
      const d2 = dx * dx + dy * dy + 25;
      const f = 950 / d2;
      const fx = dx * f / Math.sqrt(d2), fy = dy * f / Math.sqrt(d2);
      a.vx += fx; a.vy += fy; b.vx -= fx; b.vy -= fy;
    }}
  }}
  for (const e of edges) {{
    const dx = e.t.x - e.s.x, dy = e.t.y - e.s.y;
    const d = Math.hypot(dx, dy) || 1;
    const f = (d - 115) * 0.006;
    const fx = (dx / d) * f, fy = (dy / d) * f;
    e.s.vx += fx; e.s.vy += fy; e.t.vx -= fx; e.t.vy -= fy;
  }}
  for (const n of nodes) {{
    if (n === draggingNode) continue;
    n.vx *= 0.86; n.vy *= 0.86;
    n.x += n.vx; n.y += n.vy;
  }}
}}

function draw() {{
  step();
  ctx.clearRect(0, 0, W, H);
  ctx.save();
  ctx.translate(W / 2, H / 2);
  ctx.scale(zoom, zoom);
  ctx.translate(-camX, -camY);

  // Edges
  for (const e of edges) {{
    const vis = isVisible(e.s) && isVisible(e.t);
    const hi = selected && (e.s === selected || e.t === selected);
    const isAudit = ["breaksOn", "repairedBy", "rescaledTo"].includes(e.predicate);
    ctx.beginPath();
    ctx.moveTo(e.s.x, e.s.y);
    ctx.lineTo(e.t.x, e.t.y);
    ctx.strokeStyle = hi ? "#e5c994" : isAudit && vis ? "rgba(251, 146, 60, 0.55)" : vis ? "rgba(148, 163, 184, 0.22)" : "rgba(148, 163, 184, 0.04)";
    ctx.lineWidth = hi ? 1.8 : 1;
    ctx.stroke();
  }}

  // Nodes
  for (const n of nodes) {{
    const vis = isVisible(n);
    const col = COLORS[n.primaryType] || "#e5c994";
    ctx.globalAlpha = vis ? 1 : 0.12;
    ctx.beginPath();
    ctx.arc(n.x, n.y, n === selected ? n.r + 3 : n.r, 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();
    if (n === selected) {{
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 2;
      ctx.stroke();
    }}
    if (vis && (zoom > 0.72 || n === selected || n.primaryType === "Metaphor")) {{
      ctx.font = n === selected ? "bold 11px Georgia, serif" : "10px -apple-system, sans-serif";
      ctx.fillStyle = n === selected ? "#ffffff" : "#d6dee8";
      ctx.fillText(n.label, n.x + n.r + 4, n.y + 3);
    }}
  }}
  ctx.globalAlpha = 1;
  ctx.restore();
  requestAnimationFrame(draw);
}}
draw();
</script>
</body>
</html>
"""
    GRAPH_HTML_PATH.write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate, ground, and visualize The Species of the Non-Species ontology.")
    parser.add_argument("--audit-chain", action="store_true", help="Print all Metaphor Audit break/repair/rescale chains.")
    parser.add_argument("--geometry-split", action="store_true", help="Print the strict Geometry A vs. Geometry B partition.")
    parser.add_argument("--node", help="Inspect a single ontology node by local name (e.g. SyntheticSpore).")
    args = parser.parse_args()

    nodes, edges, disjoint_pairs = parse_turtle(TTL_PATH)
    errors = validate_ontology(nodes, edges, disjoint_pairs)
    if errors:
        print("VALIDATION ERRORS:")
        for err in errors:
            print("  -", err)
        sys.exit(1)

    grounding = ground_in_geometry_b(nodes)

    if args.audit_chain:
        print("=== Living Metaphor Audit Chains (breaksOn / repairedBy / rescaledTo) ===")
        for e in edges:
            if e["predicate"] in ("breaksOn", "repairedBy", "rescaledTo"):
                print(f"  {nodes[e['source']]['label']}  --[{e['predicate']}]-->  {nodes[e['target']]['label']}")
        return

    if args.geometry_split:
        print("=== OWL Disjointness Check: GeometryA owl:disjointWith GeometryB ===")
        print("  Geometry A (The Rigid Territory):")
        for n in nodes.values():
            if "GeometryA" in n["types"]:
                print(f"    - {n['label']} ({n['id']})")
        print("  Geometry B (The Plastic Map):")
        for n in nodes.values():
            if "GeometryB" in n["types"]:
                print(f"    - {n['label']} ({n['id']})")
        print("  Disjointness status: VERIFIED (0 overlaps — Humility holds!)")
        return

    if args.node:
        if args.node not in nodes:
            raise SystemExit(f"Unknown node '{args.node}'.")
        n = nodes[args.node]
        print(f"Node: sns:{n['id']}  ({', '.join(n['types'])})")
        print(f"Label: {n['label']}")
        print(f"Comment: {n['comment']}")
        print("Outgoing Geometry A relations:")
        for e in edges:
            if e["source"] == n["id"]:
                print(f"  --{e['predicate']}--> {nodes[e['target']]['label']}")
        if n["id"] in grounding:
            gb = grounding[n["id"]]
            print(f"Geometry B (384D centered neighbors, {gb['matchedMonographChunks']} chunks):")
            for nb in gb["nearest384DNeighbors"]:
                print(f"  cos={nb['centeredCosine']:.4f} | {nb['label']}")
        return

    write_jsonld(nodes, edges, grounding)
    write_graph_html(nodes, edges, grounding)

    by_type: dict[str, int] = defaultdict(int)
    for n in nodes.values():
        by_type[n["primaryType"]] += 1

    print(f"Parsed & validated {TTL_PATH.relative_to(REPO_ROOT)}:")
    print(f"  Nodes: {len(nodes)} across {len(by_type)} OWL classes")
    for cls, cnt in sorted(by_type.items()):
        print(f"    - {cls:22s}: {cnt}")
    print(f"  Edges: {len(edges)} typed semantic relations")
    print(f"  OWL Disjointness Check (GeometryA != GeometryB): PASSED (0 violations)")
    print(f"  Geometry B Grounding: {len(grounding)}/{len(nodes)} nodes linked to unified 384D manifold (monolith + 7 strata)")
    print(f"Wrote {JSONLD_PATH.relative_to(REPO_ROOT)} ({JSONLD_PATH.stat().st_size / 1024:.1f} KiB)")
    print(f"Wrote {GRAPH_HTML_PATH.relative_to(REPO_ROOT)} ({GRAPH_HTML_PATH.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
