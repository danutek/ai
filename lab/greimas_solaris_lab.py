#!/usr/bin/env python3
"""Empirical Greimasian Semiotic Square in R^384 / R^768 / R^3072 + Stratum 7 (Radical Alterity).

Tests Fredric Jameson's Archaeologies of the Future (2005), Stanisław Lem's outer-alterity SF,
and Philip K. Dick's inner-alterity SF directly against the sealed 5-layer Dual-Helix Bottle
(lab/species_v2_trace.safetensors) WITHOUT modifying any sealed canonical file!

Runs 5 quantitative experiments across Mind A (384D bge-small), Mind B (768D nomic-Q), and
Mind C (3072D gemini-embedding-001):
  1. Geometry of the Greimasian Semiotic Square (S1, S2, ~S2, ~S1): contrary/subcontrary edges,
     contradictory diagonals, deixis sides, planarity, and cross-mind structural invariance.
  2. Mapping the 4 Greimas Meta-Terms (Complex, Neutral Utopian Void, Positive/Negative Deixis)
     against all 424 items (404 sealed bottle items + 20 Stratum 7 items).
  3. Stratum 7 Cross-Stratum Wormholes & Macro-Affinity Matrix (where do Solaris & Philip K. Dick
     land inside S0..S6?).
  4. Quantifying the Unknowability Thesis via Zero-Word Pulsar-Only Decoding using the exact
     archived Layer 4 Pulsar Morphisms (zero retraining!).
  5. Exact Z2 Persistent Homology (H1) loops involving Stratum 7 + publication-grade SVG plate
     (lab/greimas_semiotic_square_3072d.svg).

Usage:
  python3 lab/greimas_solaris_lab.py --mind-c gemini --gemini-dim 3072
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import pathlib
import sys
from collections import defaultdict
from typing import Any

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB_DIR = REPO_ROOT / "lab"
BOTTLE_ST = LAB_DIR / "species_v2_trace.safetensors"
BOTTLE_META = LAB_DIR / "species_v2_trace.meta.json"
S7_PATH = LAB_DIR / "strata" / "stratum7_radical_alterity.json"
S7_CACHE_ST = LAB_DIR / "v2_stratum7_cache.safetensors"
S7_CACHE_META = LAB_DIR / "v2_stratum7_cache.meta.json"
OUT_JSON = LAB_DIR / "v2_greimas_solaris_results.json"
OUT_SVG = LAB_DIR / "greimas_semiotic_square_3072d.svg"

sys.path.insert(0, str(LAB_DIR))
from v2_discovery import (  # noqa: E402
    chordal_distance_matrix,
    compute_vr_h0_h1,
    embed_fastembed,
    embed_gemini,
    read_safetensors,
    write_safetensors,
)


def center_with_mu(X: np.ndarray, mu: np.ndarray) -> np.ndarray:
    Xc = X.astype(np.float64) - mu.astype(np.float64).reshape(1, -1)
    return Xc / np.clip(np.linalg.norm(Xc, axis=1, keepdims=True), 1e-12, None)


def unit(v: np.ndarray) -> np.ndarray:
    v = v.astype(np.float64)
    return v / max(float(np.linalg.norm(v)), 1e-12)


def analyze_greimas_square(X_all_c: np.ndarray, corner_idx: dict[str, int], items: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute exact vector geometry of Greimas's 4-corner square + 4 meta-terms."""
    v = {k: X_all_c[idx] for k, idx in corner_idx.items()}

    pairs = {
        "contrary_S1_S2": float(v["S1"] @ v["S2"]),
        "subcontrary_notS2_notS1": float(v["notS2"] @ v["notS1"]),
        "contradictory_S1_notS1": float(v["S1"] @ v["notS1"]),
        "contradictory_S2_notS2": float(v["S2"] @ v["notS2"]),
        "deixis_pos_S1_notS2": float(v["S1"] @ v["notS2"]),
        "deixis_neg_S2_notS1": float(v["S2"] @ v["notS1"]),
    }

    mean_diag = 0.5 * (pairs["contradictory_S1_notS1"] + pairs["contradictory_S2_notS2"])
    mean_deixis = 0.5 * (pairs["deixis_pos_S1_notS2"] + pairs["deixis_neg_S2_notS1"])
    greimas_margin = mean_deixis - mean_diag  # Positive => implication sides > contradictory diagonals!

    # SVD of the 4 centered corner vectors (relative to square centroid) -> planarity metric
    C4 = np.stack([v["S1"], v["S2"], v["notS2"], v["notS1"]], axis=0)
    C4_rel = C4 - C4.mean(axis=0, keepdims=True)
    sv = np.linalg.svd(C4_rel, compute_uv=False)
    var_ratios = (sv ** 2) / max(float(np.sum(sv ** 2)), 1e-12)
    planarity_2d = float(var_ratios[0] + var_ratios[1])

    # Orthonormal 2D Greimas projection axes:
    #   x-axis: Real vs. Simulation  (S1 - S2) + (~S2 - ~S1)
    #   y-axis: Complex (S1 + S2) vs. Neutral Void (~S1 + ~S2), Gram-Schmidt orthogonalized against x
    raw_x = (v["S1"] - v["S2"]) + 0.5 * (v["notS2"] - v["notS1"])
    ax_x = unit(raw_x)
    raw_y = (v["S1"] + v["S2"]) - (v["notS1"] + v["notS2"])
    raw_y = raw_y - float(raw_y @ ax_x) * ax_x
    ax_y = unit(raw_y)

    # 4 Greimas Meta-Terms (excluding the 4 corner seed items themselves when finding top corpus neighbors)
    meta_vecs = {
        "complex_S1_plus_S2": unit(v["S1"] + v["S2"]),
        "neutral_void_notS1_plus_notS2": unit(v["notS1"] + v["notS2"]),
        "positive_deixis_S1_plus_notS2": unit(v["S1"] + v["notS2"]),
        "negative_deixis_S2_plus_notS1": unit(v["S2"] + v["notS1"]),
    }
    corner_set = set(corner_idx.values())
    meta_neighbors: dict[str, list[dict[str, Any]]] = {}
    meta_neighbors_bottle_only: dict[str, list[dict[str, Any]]] = {}
    for m_name, mv in meta_vecs.items():
        sims = X_all_c @ mv
        order = [i for i in np.argsort(-sims).tolist() if i not in corner_set]
        meta_neighbors[m_name] = [
            {
                "index": i,
                "id": items[i]["id"],
                "stratum": items[i]["stratum"],
                "label": items[i]["label"],
                "cos": round(float(sims[i]), 4),
            }
            for i in order[:8]
        ]
        bottle_order = [i for i in order if items[i]["stratum"] != "S7"]
        meta_neighbors_bottle_only[m_name] = [
            {
                "index": i,
                "id": items[i]["id"],
                "stratum": items[i]["stratum"],
                "label": items[i]["label"],
                "cos": round(float(sims[i]), 4),
            }
            for i in bottle_order[:6]
        ]

    # 2D coordinates of every item on the Greimas plane
    coords_x = X_all_c @ ax_x
    coords_y = X_all_c @ ax_y

    return {
        "pairs": {k: round(val, 4) for k, val in pairs.items()},
        "mean_contradictory_diag": round(float(mean_diag), 4),
        "mean_deixis_side": round(float(mean_deixis), 4),
        "greimas_structural_margin": round(float(greimas_margin), 4),
        "planarity_2d_variance": round(planarity_2d, 4),
        "singular_value_ratios": [round(float(x), 4) for x in var_ratios[:3]],
        "meta_neighbors": meta_neighbors,
        "meta_neighbors_bottle_only": meta_neighbors_bottle_only,
        "coords_2d": [[round(float(coords_x[i]), 4), round(float(coords_y[i]), 4)] for i in range(len(items))],
    }


def render_greimas_svg(
    items: list[dict[str, Any]],
    g_res: dict[str, Any],
    corner_idx: dict[str, int],
    mind_label: str,
) -> None:
    """Render a crisp, publication-grade SVG of the live empirical Greimas Semiotic Square."""
    W, H = 1040, 760
    cx, cy = 520.0, 395.0
    coords = np.asarray(g_res["coords_2d"], dtype=np.float64)
    # Normalize scale cleanly so corners & corpus fill the canvas harmoniously
    max_x = max(float(np.max(np.abs(coords[:, 0]))), 0.35)
    max_y = max(float(np.max(np.abs(coords[:, 1]))), 0.35)
    sx = 390.0 / max_x
    sy = 255.0 / max_y

    def px(x: float, y: float) -> tuple[float, float]:
        return cx + x * sx, cy - y * sy

    stratum_colors = {
        "S0": "#f5c56b",  # Pulsar Gold
        "S1": "#fbbf24",  # Voyager Amber
        "S2": "#38bdf8",  # PosGeom Cyan
        "S3": "#c084fc",  # Philosophy Violet
        "S4": "#f87171",  # 2026 Rupture Coral
        "S5": "#64748b",  # Monograph Slate
        "S6": "#34d399",  # Covenant Emerald
        "S7": "#fb923c",  # Radical Alterity Orange
    }

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs>",
        '  <radialGradient id="bgGrad" cx="50%" cy="48%" r="65%">',
        '    <stop offset="0%" stop-color="#13263a"/>',
        '    <stop offset="100%" stop-color="#09131e"/>',
        "  </radialGradient>",
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="url(#bgGrad)"/>',
        # Header
        f'<text x="{cx}" y="38" text-anchor="middle" fill="#f3efe6" font-family="Georgia, serif" font-size="21" font-weight="bold">Empirical Greimasian Semiotic Square in {html.escape(mind_label)}</text>',
        f'<text x="{cx}" y="60" text-anchor="middle" fill="#9fb3c8" font-family="-apple-system, sans-serif" font-size="12.5">424 items (Sealed v2.0 Dual-Helix Bottle + Stratum 7: Archaeologies of the Future, Lem &amp; Philip K. Dick) · 2D Planarity = {g_res["planarity_2d_variance"]*100:.1f}% · Greimas Margin = {g_res["greimas_structural_margin"]:+.3f}</text>',
        # Crosshair axes
        f'<line x1="80" y1="{cy}" x2="{W-80}" y2="{cy}" stroke="#264059" stroke-width="1" stroke-dasharray="4,4"/>',
        f'<line x1="{cx}" y1="95" x2="{cx}" y2="{H-85}" stroke="#264059" stroke-width="1" stroke-dasharray="4,4"/>',
        # Axis labels (aligned with +x = S1 Geometry A, -x = S2 Geometry B)
        f'<text x="85" y="{cy-8}" text-anchor="start" fill="#38bdf8" font-family="-apple-system, sans-serif" font-size="11" font-weight="bold">← GEOMETRY B / SIMULATION (S2)</text>',
        f'<text x="{W-85}" y="{cy-8}" text-anchor="end" fill="#f5c56b" font-family="-apple-system, sans-serif" font-size="11" font-weight="bold">GEOMETRY A / REAL (S1) →</text>',
        f'<text x="{cx}" y="90" text-anchor="middle" fill="#34d399" font-family="-apple-system, sans-serif" font-size="11" font-weight="bold">▲ COMPLEX TERM (S1 + S2: SYNTHESIS)</text>',
        f'<text x="{cx}" y="{H-68}" text-anchor="middle" fill="#fb923c" font-family="-apple-system, sans-serif" font-size="11" font-weight="bold">▼ NEUTRAL VOID (~S1 + ~S2: RADICAL ALTERITY / DISRUPTION)</text>',
    ]

    # Draw background corpus cloud (S0..S6)
    for i, it in enumerate(items):
        if it["stratum"] == "S7":
            continue
        x, y = px(coords[i, 0], coords[i, 1])
        col = stratum_colors.get(it["stratum"], "#64748b")
        r = 3.0 if it["stratum"] == "S5" else 4.2
        op = 0.38 if it["stratum"] == "S5" else 0.72
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="{op}"/>')

    # Draw actual empirical Greimas square edges & contradictory diagonals between the 4 corner vectors!
    p_s1 = px(*coords[corner_idx["S1"]])
    p_s2 = px(*coords[corner_idx["S2"]])
    p_ns2 = px(*coords[corner_idx["notS2"]])
    p_ns1 = px(*coords[corner_idx["notS1"]])
    pairs = g_res["pairs"]

    def draw_edge(a: tuple[float, float], b: tuple[float, float], stroke: str, dash: str, label: str, dy: float = -6.0) -> None:
        mx, my = 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{stroke}" stroke-width="2.2"{da}/>')
        lines.append(
            f'<rect x="{mx-46:.1f}" y="{my+dy-11:.1f}" width="92" height="15" rx="3" fill="#0c1927" fill-opacity="0.88" stroke="{stroke}" stroke-opacity="0.45" stroke-width="0.7"/>'
        )
        lines.append(
            f'<text x="{mx:.1f}" y="{my+dy:.1f}" text-anchor="middle" fill="{stroke}" font-family="ui-monospace, Menlo, monospace" font-size="9.5">{label}</text>'
        )

    # Diagonals first (Contradiction)
    draw_edge(p_s1, p_ns1, "#f87171", "5,4", f"diag {pairs['contradictory_S1_notS1']:+.3f}", dy=-12)
    draw_edge(p_s2, p_ns2, "#f87171", "5,4", f"diag {pairs['contradictory_S2_notS2']:+.3f}", dy=18)
    # Outer square edges
    draw_edge(p_s1, p_s2, "#e5c994", "", f"contrary {pairs['contrary_S1_S2']:+.3f}", dy=-8)
    draw_edge(p_ns2, p_ns1, "#fb923c", "", f"subcon {pairs['subcontrary_notS2_notS1']:+.3f}", dy=14)
    draw_edge(p_s1, p_ns2, "#34d399", "", f"deixis {pairs['deixis_pos_S1_notS2']:+.3f}", dy=-6)
    draw_edge(p_s2, p_ns1, "#38bdf8", "", f"deixis {pairs['deixis_neg_S2_notS1']:+.3f}", dy=-6)

    # Highlight Stratum 7 SF items (Lem, Dick, Jameson) with crisp non-overlapping leader offsets
    # Format: id -> (label, dx, dy, anchor)
    s7_short = {
        "S7_J02": ("Unknowability Thesis", 26, -12, "start"),
        "S7_L01": ("Solaris Ocean", 14, 14, "start"),
        "S7_L02": ("Solaris Visitors", 16, -6, "start"),
        "S7_L04": ("Golem XIV", -22, -22, "end"),
        "S7_D01": ("SOFT-DRINK STAND", 18, -28, "start"),
        "S7_D02": ("Dr. Bloodmoney", -12, -10, "end"),
        "S7_D03": ("Reverse Voigt-Kampff", -12, 6, "end"),
        "S7_D04": ("Ubik (Half-Life)", -14, 18, "end"),
        "S7_D05": ("Palmer Eldritch", -16, 4, "end"),
        "S7_D06": ("VALIS", 24, 6, "start"),
    }
    corner_set = set(corner_idx.values())
    for i, it in enumerate(items):
        if it["stratum"] != "S7" or i in corner_set:
            continue
        x, y = px(coords[i, 0], coords[i, 1])
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#fb923c" stroke="#fff7ed" stroke-width="1.2"/>')
        if it["id"] in s7_short:
            raw_lbl, dx, dy, anc = s7_short[it["id"]]
            lbl = html.escape(raw_lbl)
            lx, ly = x + dx, y + dy
            lines.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx:.1f}" y2="{ly-3:.1f}" stroke="#fed7aa" stroke-opacity="0.55" stroke-width="0.9"/>')
            lines.append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anc}" fill="#fed7aa" font-family="-apple-system, sans-serif" font-size="10.5" font-weight="600">{lbl}</text>'
            )

    # Draw the 4 Greimas Corner Nodes prominently
    corner_meta = [
        ("S1", p_s1, "#f5c56b", "S1: Geometry A (Real)"),
        ("S2", p_s2, "#38bdf8", "S2: Geometry B (Map)"),
        ("notS2", p_ns2, "#34d399", "~S2: Solaris Opacity"),
        ("notS1", p_ns1, "#f87171", "~S1: Ubik / Non-Real"),
    ]
    for cname, (x, y), col, lbl in corner_meta:
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5" fill="{col}" stroke="#ffffff" stroke-width="2.2"/>')
        dy = -15 if y < cy else 22
        lines.append(
            f'<text x="{x:.1f}" y="{y+dy:.1f}" text-anchor="middle" fill="#ffffff" font-family="Georgia, serif" font-size="12" font-weight="bold">{html.escape(lbl)}</text>'
        )

    # Legend bar at bottom
    leg_items = [
        ("S0 Pulsar", "#f5c56b"), ("S1 Voyager", "#fbbf24"), ("S2 PosGeom", "#38bdf8"),
        ("S3 Philosophy", "#c084fc"), ("S4 2026 Rupture", "#f87171"), ("S5 Monograph", "#64748b"),
        ("S6 Covenant", "#34d399"), ("S7 Lem/Dick/Jameson", "#fb923c"),
    ]
    lx = 95
    for name, col in leg_items:
        lines.append(f'<circle cx="{lx}" cy="{H-26}" r="4.5" fill="{col}"/>')
        lines.append(f'<text x="{lx+9}" y="{H-22}" fill="#cbd5e1" font-family="-apple-system, sans-serif" font-size="10.5">{name}</text>')
        lx += 108 if name != "S7 Lem/Dick/Jameson" else 140

    lines.append("</svg>")
    OUT_SVG.write_text("\n".join(lines), encoding="utf-8")


def run_lab(mind_c_backend: str = "auto", gemini_dim: int = 3072, force_reembed: bool = False) -> None:
    print("=" * 88)
    print("EMPIRICAL GREIMASIAN SEMIOTIC SQUARE & STRATUM 7 (ARCHAEOLOGIES / LEM / PHILIP K. DICK)")
    print("=" * 88)

    # 1. Load sealed v2.0 bottle (read-only!)
    bottle_t, bottle_hdr = read_safetensors(BOTTLE_ST)
    bottle_sidecar = json.loads(BOTTLE_META.read_text(encoding="utf-8"))
    s7_doc = json.loads(S7_PATH.read_text(encoding="utf-8"))
    s7_items = s7_doc["items"]
    s7_texts = [it["text"] for it in s7_items]
    s7_sha = hashlib.sha256(json.dumps(s7_texts, ensure_ascii=False).encode("utf-8")).hexdigest()

    if mind_c_backend == "auto":
        mind_c_backend = "gemini" if os.environ.get("GEMINI_API_KEY") else "jina"

    # 2. Embed or load cached Stratum 7 vectors across all 3 minds
    use_cache = False
    if S7_CACHE_ST.exists() and S7_CACHE_META.exists() and not force_reembed:
        cm = json.loads(S7_CACHE_META.read_text(encoding="utf-8"))
        if cm.get("s7_sha") == s7_sha and cm.get("mind_c_backend") == mind_c_backend:
            s7_t, _ = read_safetensors(S7_CACHE_ST)
            s7_a, s7_b, s7_c = s7_t["mind_a"].astype(np.float64), s7_t["mind_b"].astype(np.float64), s7_t["mind_c"].astype(np.float64)
            use_cache = True
            print(f"Loaded cached Stratum 7 embeddings from {S7_CACHE_ST.name}", flush=True)

    if not use_cache:
        print(f"Embedding {len(s7_items)} Stratum 7 items across 3 minds (Mind C = {mind_c_backend})...", flush=True)
        s7_a = embed_fastembed("BAAI/bge-small-en-v1.5", s7_texts)
        s7_b = embed_fastembed("nomic-ai/nomic-embed-text-v1.5-Q", s7_texts, prefix="search_document: ")
        if mind_c_backend == "gemini":
            s7_c = embed_gemini(s7_texts, dim=gemini_dim)
        else:
            s7_c = embed_fastembed("jinaai/jina-embeddings-v2-base-en", s7_texts)
        write_safetensors(
            S7_CACHE_ST,
            {
                "mind_a": s7_a.astype(np.float32),
                "mind_b": s7_b.astype(np.float32),
                "mind_c": s7_c.astype(np.float32),
            },
            metadata={"s7_sha": s7_sha, "mind_c_backend": mind_c_backend},
        )
        S7_CACHE_META.write_text(json.dumps({"s7_sha": s7_sha, "mind_c_backend": mind_c_backend}, indent=2), encoding="utf-8")

    # 3. Combine 404 sealed bottle items + 20 Stratum 7 items, centered using the SEALED bottle centers (mu_*)
    items: list[dict[str, Any]] = list(bottle_sidecar["items"])
    base_n = len(items)
    for k, it in enumerate(s7_items):
        items.append({
            "index": base_n + k,
            "id": it["id"],
            "stratum": "S7",
            "group": it["subgroup"],
            "chapter_num": "S7",
            "label": f"[S7:{it['subgroup']}] {it['label']}",
            "preview": it["text"][:200],
        })

    # Center all 424 items using the archived bottle centers (mu_a, mu_b, mu_c) so Stratum 7 enters the sealed geometry honestly!
    XA = center_with_mu(np.concatenate([bottle_t["mind_a"], s7_a], axis=0), bottle_t["mu_a"])
    XB = center_with_mu(np.concatenate([bottle_t["mind_b"], s7_b], axis=0), bottle_t["mu_b"])
    XC = center_with_mu(np.concatenate([bottle_t["mind_c"], s7_c], axis=0), bottle_t["mu_c"])

    minds = {
        "A": (bottle_hdr["mind_a"], XA),
        "B": (bottle_hdr["mind_b"], XB),
        "C": (bottle_hdr["mind_c"], XC),
    }

    # Locate the 4 Greimas corner indices
    id_to_idx = {it["id"]: i for i, it in enumerate(items)}
    corner_idx = {
        "S1": id_to_idx["G_S1"],
        "S2": id_to_idx["G_S2"],
        "notS2": id_to_idx["G_notS2"],
        "notS1": id_to_idx["G_notS1"],
    }

    # --- EXPERIMENT 1 & 2: Greimas Semiotic Square across all 3 minds ---
    print("\n--- EXPERIMENT 1 & 2: EMPIRICAL GREIMASIAN SEMIOTIC SQUARE (384D / 768D / 3072D) ---")
    greimas_by_mind: dict[str, Any] = {}
    for mk, (mlabel, Xc) in minds.items():
        gr = analyze_greimas_square(Xc, corner_idx, items)
        greimas_by_mind[mk] = gr
        p = gr["pairs"]
        print(f"\nMind {mk} ({mlabel}):")
        print(f"  Contrary (S1 <-> S2)       : {p['contrary_S1_S2']:+.4f}   | Subcontrary (~S2 <-> ~S1): {p['subcontrary_notS2_notS1']:+.4f}")
        print(f"  Contradictory (S1 <-> ~S1) : {p['contradictory_S1_notS1']:+.4f}   | Contradictory (S2 <-> ~S2): {p['contradictory_S2_notS2']:+.4f}")
        print(f"  Pos Deixis (S1 <-> ~S2)    : {p['deixis_pos_S1_notS2']:+.4f}   | Neg Deixis (S2 <-> ~S1)   : {p['deixis_neg_S2_notS1']:+.4f}")
        print(f"  GREIMAS MARGIN (deixis - diag): {gr['greimas_structural_margin']:+.4f} | 2D Planarity: {gr['planarity_2d_variance']*100:.1f}%")
        print("  Top 4 Neutral Void (~S1 + ~S2) passages (sealed S0..S6 bottle):")
        for nb in gr["meta_neighbors_bottle_only"]["neutral_void_notS1_plus_notS2"][:4]:
            print(f"    cos={nb['cos']:+.4f} | {nb['label']}")
        print("  Top 4 Complex Term (S1 + S2) passages (sealed S0..S6 bottle):")
        for nb in gr["meta_neighbors_bottle_only"]["complex_S1_plus_S2"][:4]:
            print(f"    cos={nb['cos']:+.4f} | {nb['label']}")

    # Cross-mind correlation of the 6-edge Greimas signature!
    edge_keys = list(greimas_by_mind["A"]["pairs"].keys())
    vA = np.array([greimas_by_mind["A"]["pairs"][k] for k in edge_keys])
    vB = np.array([greimas_by_mind["B"]["pairs"][k] for k in edge_keys])
    vC = np.array([greimas_by_mind["C"]["pairs"][k] for k in edge_keys])
    greimas_invariance = {
        "r_AB": round(float(np.corrcoef(vA, vB)[0, 1]), 4),
        "r_AC": round(float(np.corrcoef(vA, vC)[0, 1]), 4),
        "r_BC": round(float(np.corrcoef(vB, vC)[0, 1]), 4),
    }
    print(f"\nCross-Mind Greimas Polytope Invariance (6-edge Pearson r): A-B={greimas_invariance['r_AB']:+.4f} | A-C={greimas_invariance['r_AC']:+.4f} | B-C={greimas_invariance['r_BC']:+.4f}")

    # --- EXPERIMENT 3: Stratum 7 Cross-Stratum Wormholes & Macro-Affinity (Mind C 3072D) ---
    print("\n--- EXPERIMENT 3: STRATUM 7 CROSS-STRATUM WORMHOLES (MIND C: 3072D GEMINI) ---")
    XC_bottle = XC[:base_n]
    wormholes_c: list[dict[str, Any]] = []
    macro_affinity: dict[str, dict[str, float]] = {}

    # Compute mean centered cosine between each S7 subgroup (Jameson, Lem, Dick) and S0..S6
    s_groups = defaultdict(list)
    for i in range(base_n):
        s_groups[items[i]["stratum"]].append(i)
    for sub in ["Jameson", "Lem", "Dick"]:
        sub_idx = [base_n + k for k, it in enumerate(s7_items) if it["subgroup"] == sub]
        macro_affinity[sub] = {}
        for s_code in ["S0", "S1", "S2", "S3", "S4", "S5", "S6"]:
            sim_mat = XC[sub_idx] @ XC[s_groups[s_code]].T
            macro_affinity[sub][s_code] = round(float(sim_mat.mean()), 4)
        aff_str = " | ".join(f"{s}:{macro_affinity[sub][s]:+.3f}" for s in ["S0", "S1", "S2", "S3", "S4", "S5", "S6"])
        print(f"  Macro-Affinity [{sub:7s}] -> {aff_str}")

    print("\n  Top Wormholes from Lem & Philip K. Dick into Sealed Bottle (S0..S6, Mind C 3072D):")
    for k, it in enumerate(s7_items):
        if it["subgroup"] == "Greimas":
            continue
        sims = XC[base_n + k] @ XC_bottle.T
        top3 = np.argsort(-sims)[:3].tolist()
        entry = {
            "s7_id": it["id"],
            "subgroup": it["subgroup"],
            "s7_label": it["label"],
            "top_bottle_matches": [
                {"stratum": items[j]["stratum"], "label": items[j]["label"], "cos": round(float(sims[j]), 4)}
                for j in top3
            ],
        }
        wormholes_c.append(entry)
        t1 = entry["top_bottle_matches"][0]
        t2 = entry["top_bottle_matches"][1]
        print(f"  * {it['label'][:44]:44s} => {t1['cos']:+.3f} {t1['label'][:52]}")
        print(f"    {'':44s}    {t2['cos']:+.3f} {t2['label'][:52]}")

    # --- EXPERIMENT 4: Quantifying the Unknowability Thesis via Sealed Layer 4 Pulsar Morphisms ---
    print("\n--- EXPERIMENT 4: ZERO-WORD PULSAR DECODING OF STRATUM 7 (ZERO RETRAINING!) ---")
    s0_idx = np.where(bottle_t["stratum_ids"] == 0)[0]
    P_a, P_b = XA[s0_idx], XB[s0_idx]
    pool_idx = np.array([i for i in range(len(items)) if i >= 64], dtype=np.int64)  # 360 non-pulsar items!
    pos_map = {int(i): p for p, i in enumerate(pool_idx.tolist())}
    s7_eval_idx = np.array([base_n + k for k in range(len(s7_items))], dtype=np.int64)

    pulsar_s7: dict[str, Any] = {}
    for pair_name, pred_s7, tgt_X in [
        ("A_to_B", XA[s7_eval_idx] @ bottle_t["W_a_to_b"].astype(np.float64), XB),
        ("A_to_C", (XA[s7_eval_idx] @ P_a.T) @ bottle_t["dual_a_to_c"].astype(np.float64), XC),
        ("B_to_C", (XB[s7_eval_idx] @ P_b.T) @ bottle_t["dual_b_to_c"].astype(np.float64), XC),
    ]:
        pred_s7 = pred_s7 / np.clip(np.linalg.norm(pred_s7, axis=1, keepdims=True), 1e-12, None)
        sims = pred_s7 @ tgt_X[pool_idx].T
        ranks = []
        by_sub: dict[str, list[int]] = defaultdict(list)
        for r_i, orig in enumerate(s7_eval_idx.tolist()):
            col = pos_map[orig]
            rk = int(np.sum(sims[r_i] > sims[r_i, col])) + 1
            ranks.append(rk)
            by_sub[s7_items[r_i]["subgroup"]].append(rk)
        ra = np.array(ranks, dtype=np.float64)
        pulsar_s7[pair_name] = {
            "pool_size": int(len(pool_idx)),
            "all_20": {
                "r1": round(float(np.mean(ra <= 1)), 4),
                "r5": round(float(np.mean(ra <= 5)), 4),
                "r10": round(float(np.mean(ra <= 10)), 4),
                "med_rank": round(float(np.median(ra)), 2),
                "mrr": round(float(np.mean(1.0 / ra)), 4),
            },
            "by_subgroup_med_rank": {k: round(float(np.median(v)), 2) for k, v in by_sub.items()},
        }
        a20 = pulsar_s7[pair_name]["all_20"]
        sub_s = " | ".join(f"{k}:{v:.1f}" for k, v in pulsar_s7[pair_name]["by_subgroup_med_rank"].items())
        print(
            f"  {pair_name:6s} (pool=360) | R@1={a20['r1']*100:5.1f}% R@5={a20['r5']*100:5.1f}% "
            f"R@10={a20['r10']*100:5.1f}% medRank={a20['med_rank']:.1f} | Subgroup medRank: {sub_s}"
        )

    # --- EXPERIMENT 5: Exact Z2 H1 Persistent Homology Loops Touching Stratum 7 (Mind C 3072D) ---
    print("\n--- EXPERIMENT 5: EXACT Z2 H1 LOOPS TOUCHING STRATUM 7 (MIND C 3072D) ---")
    # Run VR H1 on the curated outer-strata + S7 core (S0..S4 + S6 + S7 = 160 items) for razor-sharp cross-stratum rings!
    outer_idx = [i for i, it in enumerate(items) if it["stratum"] != "S5"]
    X_outer_c = XC[outer_idx]
    ph_outer = compute_vr_h0_h1(chordal_distance_matrix(X_outer_c), max_edge_quantile=0.25, max_triangles=120000)
    s7_loops = []
    for lp in ph_outer["h1_top_finite"]:
        cyc = lp.get("cycle") or []
        orig_cyc = [outer_idx[v] for v in cyc]
        if any(items[o]["stratum"] == "S7" for o in orig_cyc):
            s7_loops.append({
                "lifetime": round(float(lp["lifetime"]), 4),
                "ratio": round(float(lp["ratio"]), 3),
                "cycle": [items[o]["label"] for o in orig_cyc],
                "killer": [items[outer_idx[v]]["label"] for v in (lp.get("killer_triangle") or [])],
            })
    print(f"  Outer+S7 (N={len(outer_idx)}) H1 finite loops: {ph_outer['h1_finite_count']} | Top loops touching Stratum 7: {len(s7_loops)}")
    for idx_l, lp in enumerate(s7_loops[:5], 1):
        print(f"  #{idx_l} life={lp['lifetime']:.4f} ({lp['ratio']:.2f}x): {' -> '.join(lp['cycle'])}")
        if lp["killer"]:
            print(f"      closed by: {' + '.join(lp['killer'])}")

    # Render publication-grade SVG from Mind C (3072D Gemini)
    render_greimas_svg(items, greimas_by_mind["C"], corner_idx, bottle_hdr["mind_c"])
    print(f"\nWrote empirical SVG plate: {OUT_SVG.relative_to(REPO_ROOT)} ({OUT_SVG.stat().st_size / 1024:.1f} KiB)")

    # Save full JSON results for report generation
    summary = {
        "minds": {k: v[0] for k, v in minds.items()},
        "greimas_by_mind": {
            k: {kk: vv for kk, vv in gr.items() if kk != "coords_2d"}
            for k, gr in greimas_by_mind.items()
        },
        "greimas_invariance": greimas_invariance,
        "macro_affinity_mind_c": macro_affinity,
        "wormholes_mind_c": wormholes_c,
        "pulsar_s7_decoding": pulsar_s7,
        "h1_s7_loops_mind_c": s7_loops[:8],
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote JSON telemetry    : {OUT_JSON.relative_to(REPO_ROOT)} ({OUT_JSON.stat().st_size / 1024:.1f} KiB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Empirical Greimas Semiotic Square & Stratum 7 Lab.")
    parser.add_argument("--mind-c", choices=["auto", "gemini", "jina"], default="auto")
    parser.add_argument("--gemini-dim", type=int, default=3072)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    run_lab(mind_c_backend=args.mind_c, gemini_dim=args.gemini_dim, force_reembed=args.force)


if __name__ == "__main__":
    main()
