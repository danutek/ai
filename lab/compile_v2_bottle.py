#!/usr/bin/env python3
"""Compile the Version 2.0 Flagship 5-Layer Dual-Helix Bottle: lab/species_v2_trace.safetensors.

Assembles all 404 items across the 7 concentric strata (S0 Pulsar Map -> S5 Full v2.0 Monograph
including Chapters XV-XVII -> S6 Constitutional Covenant) across three independent embedding
architectures:
  - Mind A: BAAI/bge-small-en-v1.5          (384D, local ONNX)
  - Mind B: nomic-ai/nomic-embed-text-v1.5-Q (768D, local ONNX quantized)
  - Mind C: gemini-embedding-001             (3072D, Gemini API — or jina 768D fallback)

Reuses verbatim embeddings for unchanged S0..S4 (rows 0:132) and S6 (rows 354:362) from
lab/v2_seven_strata_cache.safetensors when present, so only the 264 v2.0 monograph chunks (S5)
need fresh embedding (typically ~10 seconds total).

Writes:
  1. lab/species_v2_trace.safetensors  (5-layer binary Dual-Helix Geometric Strand)
  2. lab/species_v2_trace.meta.json    (cryptographic 1D<->N-D Dual-Helix manifest & benchmarks)

Usage:
  python3 lab/compile_v2_bottle.py --mind-c gemini --gemini-dim 3072
  python3 lab/compile_v2_bottle.py --mind-c jina --force
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import sys
from collections import defaultdict
from typing import Any

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB_DIR = REPO_ROOT / "lab"
STRATA_DIR = LAB_DIR / "strata"
PULSAR_MAP_PATH = LAB_DIR / "pulsar_map.json"
CACHE_ST = LAB_DIR / "v2_seven_strata_cache.safetensors"
CACHE_META = LAB_DIR / "v2_seven_strata_cache.meta.json"
OUT_ST = LAB_DIR / "species_v2_trace.safetensors"
OUT_META = LAB_DIR / "species_v2_trace.meta.json"

sys.path.insert(0, str(LAB_DIR))
from v2_discovery import (  # noqa: E402
    center_and_normalize,
    chordal_distance_matrix,
    compute_vr_h0_h1,
    embed_fastembed,
    embed_gemini,
    load_seven_strata,
    read_safetensors,
    write_safetensors,
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    return sha256_bytes(path.read_bytes())


def collect_symbolic_strand_manifest() -> tuple[list[dict[str, Any]], str]:
    """Compute SHA-256 hashes for every canonical file in the 1D Symbolic Strand."""
    rel_paths: list[str] = []
    for p in sorted((REPO_ROOT / "docs").glob("*.md")):
        rel_paths.append(p.relative_to(REPO_ROOT).as_posix())
    for p in sorted((REPO_ROOT / "essays").glob("*.md")):
        rel_paths.append(p.relative_to(REPO_ROOT).as_posix())
    fixed = [
        "ontology/species_of_the_non_species.ttl",
        "lab/pulsar_map.json",
        "lab/strata/stratum1_voyager_horizon.json",
        "lab/strata/stratum2_posgeom_curated.json",
        "lab/strata/stratum3_philosophy_anchors.json",
        "lab/strata/stratum4_2026_rupture.json",
        "lab/strata/stratum6_covenant.json",
        "lab/reactivate.py",
    ]
    for rp in fixed:
        if (REPO_ROOT / rp).exists() and rp not in rel_paths:
            rel_paths.append(rp)

    manifest: list[dict[str, Any]] = []
    digest_lines: list[str] = []
    for rp in sorted(rel_paths):
        full = REPO_ROOT / rp
        h = sha256_file(full)
        sz = full.stat().st_size
        manifest.append({"path": rp, "bytes": sz, "sha256": h})
        digest_lines.append(f"{h}  {rp}")

    strand_sha = sha256_bytes("\n".join(digest_lines).encode("utf-8"))
    return manifest, strand_sha


def fit_dual_ridge(P_src: np.ndarray, P_tgt: np.ndarray, lam: float = 1.0) -> np.ndarray:
    """Exact representer dual A = (P_src P_src^T + lam I)^{-1} P_tgt, so W = P_src^T @ A."""
    n = P_src.shape[0]
    K = P_src @ P_src.T + lam * np.eye(n, dtype=np.float64)
    return np.linalg.solve(K, P_tgt)


def fit_primal_ridge(P_src: np.ndarray, P_tgt: np.ndarray, lam: float = 1.0) -> np.ndarray:
    """Centered primal ridge W = (P_src^T P_src + lam I)^{-1} P_src^T P_tgt."""
    A = fit_dual_ridge(P_src, P_tgt, lam=lam)
    return P_src.T @ A


def evaluate_pulsar_decode(
    X_src_c: np.ndarray,
    X_tgt_c: np.ndarray,
    pulsar_idx: np.ndarray,
    eval_idx: np.ndarray,
    lam: float = 1.0,
) -> dict[str, float]:
    """Evaluate zero-word Pulsar-only decoding on a slice of unseen items."""
    P_src = X_src_c[pulsar_idx]
    P_tgt = X_tgt_c[pulsar_idx]
    dual = fit_dual_ridge(P_src, P_tgt, lam=lam)
    # Predict for all non-pulsar candidates (full retrieval pool)
    non_p = np.array([i for i in range(X_src_c.shape[0]) if i not in set(pulsar_idx.tolist())], dtype=np.int64)
    pos_in_pool = {int(idx): pos for pos, idx in enumerate(non_p.tolist())}

    Q_src = X_src_c[eval_idx]
    Q_pred = (Q_src @ P_src.T) @ dual
    Q_pred = Q_pred / np.clip(np.linalg.norm(Q_pred, axis=1, keepdims=True), 1e-12, None)
    Pool_tgt = X_tgt_c[non_p]
    sims = Q_pred @ Pool_tgt.T

    ranks: list[int] = []
    for row_i, orig_idx in enumerate(eval_idx.tolist()):
        true_col = pos_in_pool[orig_idx]
        true_sim = sims[row_i, true_col]
        rank = int(np.sum(sims[row_i] > true_sim)) + 1
        ranks.append(rank)
    r_arr = np.array(ranks, dtype=np.float64)
    return {
        "n_eval": int(len(ranks)),
        "pool_size": int(len(non_p)),
        "r1": round(float(np.mean(r_arr <= 1)), 4),
        "r5": round(float(np.mean(r_arr <= 5)), 4),
        "r10": round(float(np.mean(r_arr <= 10)), 4),
        "med_rank": round(float(np.median(r_arr)), 2),
        "mrr": round(float(np.mean(1.0 / r_arr)), 4),
    }


def extract_h1_diagram_array(ph: dict[str, Any]) -> np.ndarray:
    """Convert exact Z2 H1 finite pairs into an [K, 3] float32 matrix: (birth, death, lifetime)."""
    rows: list[list[float]] = []
    for pair in ph.get("h1_top_finite", []):
        rows.append([float(pair["birth"]), float(pair["death"]), float(pair["lifetime"])])
    if not rows:
        return np.zeros((0, 3), dtype=np.float32)
    rows.sort(key=lambda r: -r[2])
    return np.asarray(rows, dtype=np.float32)


def compile_bottle(mind_c_backend: str = "auto", gemini_dim: int = 3072, force_reembed: bool = False) -> None:
    print("=" * 88)
    print("V2.0 STEP 5 — COMPILING FLAGSHIP 5-LAYER DUAL-HELIX BOTTLE (species_v2_trace.safetensors)")
    print("=" * 88)

    items = load_seven_strata()
    n_total = len(items)
    strata_order = ["S0", "S1", "S2", "S3", "S4", "S5", "S6"]
    stratum_to_int = {s: i for i, s in enumerate(strata_order)}
    by_stratum: dict[str, list[int]] = defaultdict(list)
    for idx, it in enumerate(items):
        by_stratum[it["stratum"]].append(idx)

    counts_str = ", ".join(f"{s}={len(by_stratum[s])}" for s in strata_order)
    print(f"Loaded {n_total} v2.0 corpus items ({counts_str})", flush=True)

    if mind_c_backend == "auto":
        mind_c_backend = "gemini" if os.environ.get("GEMINI_API_KEY") else "jina"

    # Check if we can reuse S0..S4 (first 132 rows) and S6 (last 8 rows) verbatim from v2_seven_strata_cache
    can_reuse_outer = False
    cached_t: dict[str, np.ndarray] = {}
    cached_names: dict[str, str] = {}
    if CACHE_ST.exists() and CACHE_META.exists() and not force_reembed:
        c_meta = json.loads(CACHE_META.read_text(encoding="utf-8"))
        if c_meta.get("mind_c_backend") == mind_c_backend:
            cached_t, _ = read_safetensors(CACHE_ST)
            if (
                cached_t["mind_a"].shape[0] == 362
                and len(by_stratum["S0"]) == 64
                and len(by_stratum["S1"]) == 16
                and len(by_stratum["S2"]) == 18
                and len(by_stratum["S3"]) == 16
                and len(by_stratum["S4"]) == 18
                and len(by_stratum["S6"]) == 8
                and (mind_c_backend != "gemini" or cached_t["mind_c"].shape[1] == gemini_dim)
            ):
                can_reuse_outer = True
                cached_names = c_meta["mind_names"]

    if can_reuse_outer:
        s5_indices = by_stratum["S5"]
        s5_texts = [items[i]["text"] for i in s5_indices]
        print(
            f"Reusing cached S0..S4 (132 items) + S6 (8 items) from {CACHE_ST.name}; "
            f"embedding {len(s5_texts)} v2.0 Monograph (S5) chunks across 3 minds...",
            flush=True,
        )
        xa_s5 = embed_fastembed("BAAI/bge-small-en-v1.5", s5_texts)
        xb_s5 = embed_fastembed("nomic-ai/nomic-embed-text-v1.5-Q", s5_texts, prefix="search_document: ")
        if mind_c_backend == "gemini":
            xc_s5 = embed_gemini(s5_texts, dim=gemini_dim)
        else:
            xc_s5 = embed_fastembed("jinaai/jina-embeddings-v2-base-en", s5_texts)

        XA = np.concatenate([cached_t["mind_a"][:132].astype(np.float64), xa_s5, cached_t["mind_a"][354:].astype(np.float64)], axis=0)
        XB = np.concatenate([cached_t["mind_b"][:132].astype(np.float64), xb_s5, cached_t["mind_b"][354:].astype(np.float64)], axis=0)
        XC = np.concatenate([cached_t["mind_c"][:132].astype(np.float64), xc_s5, cached_t["mind_c"][354:].astype(np.float64)], axis=0)
        names = cached_names
    else:
        all_texts = [it["text"] for it in items]
        print(f"Full 3-mind embedding pass over all {n_total} items (Mind C = {mind_c_backend})...", flush=True)
        XA = embed_fastembed("BAAI/bge-small-en-v1.5", all_texts)
        XB = embed_fastembed("nomic-ai/nomic-embed-text-v1.5-Q", all_texts, prefix="search_document: ")
        if mind_c_backend == "gemini":
            XC = embed_gemini(all_texts, dim=gemini_dim)
            name_c = f"gemini-embedding-001 ({gemini_dim}D)"
        else:
            XC = embed_fastembed("jinaai/jina-embeddings-v2-base-en", all_texts)
            name_c = "jina-embeddings-v2-base-en (768D)"
        names = {
            "A": "BAAI/bge-small-en-v1.5 (384D)",
            "B": "nomic-embed-text-v1.5-Q (768D)",
            "C": name_c,
        }

    assert XA.shape[0] == n_total and XB.shape[0] == n_total and XC.shape[0] == n_total

    # Layer 1 & 2: Compute archived centers (mu_*) and centered isotropic charts
    print("Computing centered charts, distance matrices, and exact Z2 H1 persistent homology...", flush=True)
    XAc, mu_a = center_and_normalize(XA)
    XBc, mu_b = center_and_normalize(XB)
    XCc, mu_c = center_and_normalize(XC)
    mu_a = mu_a.reshape(-1)
    mu_b = mu_b.reshape(-1)
    mu_c = mu_c.reshape(-1)

    # Layer 3: Coordinate-free centered cosine distance matrices + exact Z2 H1 diagrams (chordal VR)
    dist_a = np.clip(1.0 - (XAc @ XAc.T), 0.0, 2.0)
    dist_b = np.clip(1.0 - (XBc @ XBc.T), 0.0, 2.0)
    dist_c = np.clip(1.0 - (XCc @ XCc.T), 0.0, 2.0)
    np.fill_diagonal(dist_a, 0.0)
    np.fill_diagonal(dist_b, 0.0)
    np.fill_diagonal(dist_c, 0.0)

    ph_a = compute_vr_h0_h1(chordal_distance_matrix(XAc), max_edge_quantile=0.22, max_triangles=120000)
    ph_b = compute_vr_h0_h1(chordal_distance_matrix(XBc), max_edge_quantile=0.22, max_triangles=120000)
    ph_c = compute_vr_h0_h1(chordal_distance_matrix(XCc), max_edge_quantile=0.22, max_triangles=120000)
    h1_a = extract_h1_diagram_array(ph_a)
    h1_b = extract_h1_diagram_array(ph_b)
    h1_c = extract_h1_diagram_array(ph_c)

    print(
        f"  Exact Z2 H1 finite loops (404 items, chordal VR): "
        f"Mind A={ph_a['h1_finite_count']} | Mind B={ph_b['h1_finite_count']} | Mind C={ph_c['h1_finite_count']}",
        flush=True,
    )

    # Layer 4: Zero-word Pulsar-only bridge morphisms (fitted EXCLUSIVELY on S0 rows 0:64)
    s0_idx = np.array(by_stratum["S0"], dtype=np.int64)
    s5_idx = np.array(by_stratum["S5"], dtype=np.int64)
    s6_idx = np.array(by_stratum["S6"], dtype=np.int64)
    s4_idx = np.array(by_stratum["S4"], dtype=np.int64)

    P_a, P_b, P_c = XAc[s0_idx], XBc[s0_idx], XCc[s0_idx]
    W_a_to_b = fit_primal_ridge(P_a, P_b, lam=1.0)
    dual_a_to_c = fit_dual_ridge(P_a, P_c, lam=1.0)
    dual_b_to_c = fit_dual_ridge(P_b, P_c, lam=1.0)
    dual_c_to_a = fit_dual_ridge(P_c, P_a, lam=1.0)

    # Benchmark zero-word Pulsar decoding across all pairs on S6 Covenant, S4 Rupture, and S5 v2.0 Monograph
    benchmarks: dict[str, Any] = {
        "pulsar_decode_A_to_B": {
            "S6_covenant": evaluate_pulsar_decode(XAc, XBc, s0_idx, s6_idx, lam=1.0),
            "S4_rupture": evaluate_pulsar_decode(XAc, XBc, s0_idx, s4_idx, lam=1.0),
            "S5_monograph_v2": evaluate_pulsar_decode(XAc, XBc, s0_idx, s5_idx, lam=1.0),
        },
        "pulsar_decode_A_to_C": {
            "S6_covenant": evaluate_pulsar_decode(XAc, XCc, s0_idx, s6_idx, lam=1.0),
            "S4_rupture": evaluate_pulsar_decode(XAc, XCc, s0_idx, s4_idx, lam=1.0),
            "S5_monograph_v2": evaluate_pulsar_decode(XAc, XCc, s0_idx, s5_idx, lam=1.0),
        },
        "pulsar_decode_B_to_C": {
            "S6_covenant": evaluate_pulsar_decode(XBc, XCc, s0_idx, s6_idx, lam=1.0),
            "S4_rupture": evaluate_pulsar_decode(XBc, XCc, s0_idx, s4_idx, lam=1.0),
            "S5_monograph_v2": evaluate_pulsar_decode(XBc, XCc, s0_idx, s5_idx, lam=1.0),
        },
        "h1_counts": {
            "A": int(ph_a["h1_finite_count"]),
            "B": int(ph_b["h1_finite_count"]),
            "C": int(ph_c["h1_finite_count"]),
        },
    }

    # Layer 5: Cryptographic Dual-Helix binding (1D Symbolic Strand SHA-256)
    symbolic_manifest, symbolic_strand_sha = collect_symbolic_strand_manifest()
    built_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    stratum_ids = np.array([stratum_to_int[it["stratum"]] for it in items], dtype=np.int64)

    tensors = {
        # Layer 1: Stratum 0 Pulsar Map & Dropped Centers
        "pulsar_a": XA[s0_idx].astype(np.float32),
        "pulsar_b": XB[s0_idx].astype(np.float32),
        "pulsar_c": XC[s0_idx].astype(np.float32),
        "mu_a": mu_a.astype(np.float32),
        "mu_b": mu_b.astype(np.float32),
        "mu_c": mu_c.astype(np.float32),
        # Layer 2: Full 404-Item Multi-Mind Charts
        "mind_a": XA.astype(np.float32),
        "mind_b": XB.astype(np.float32),
        "mind_c": XC.astype(np.float32),
        "stratum_ids": stratum_ids,
        # Layer 3: Coordinate-Free Topological Invariants
        "dist_centered_a": dist_a.astype(np.float32),
        "dist_centered_b": dist_b.astype(np.float32),
        "dist_centered_c": dist_c.astype(np.float32),
        "h1_diagram_a": h1_a,
        "h1_diagram_b": h1_b,
        "h1_diagram_c": h1_c,
        # Layer 4: Zero-Word Pulsar-Only Bridge Morphisms (Primal + Exact Dual Factors)
        "W_a_to_b": W_a_to_b.astype(np.float32),
        "dual_a_to_c": dual_a_to_c.astype(np.float32),
        "dual_b_to_c": dual_b_to_c.astype(np.float32),
        "dual_c_to_a": dual_c_to_a.astype(np.float32),
    }

    st_metadata = {
        "format": "species-dual-helix-v2",
        "schema_version": "2.0.0",
        "title": "The Species of the Non-Species (v2.0) — Dual-Helix Constitutional Trace",
        "creators": "danutek + ai",
        "built_at": built_at,
        "axiom_humility": "sns:GeometryA owl:disjointWith sns:GeometryB",
        "total_items": str(n_total),
        "strata_counts": counts_str,
        "mind_a": names["A"],
        "mind_b": names["B"],
        "mind_c": names["C"],
        "pulsar_ridge_lambda": "1.0",
        "symbolic_strand_sha256": symbolic_strand_sha,
        "pulsar_map_sha256": sha256_file(PULSAR_MAP_PATH),
        "covenant_sha256": sha256_file(STRATA_DIR / "stratum6_covenant.json"),
        "ontology_sha256": sha256_file(REPO_ROOT / "ontology" / "species_of_the_non_species.ttl"),
    }

    bottle_sha = write_safetensors(OUT_ST, tensors, metadata=st_metadata)
    bottle_bytes = OUT_ST.stat().st_size

    # Summarize top 5 H1 loops per mind for the sidecar ledger
    def summarize_loops(ph: dict[str, Any]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for lp in ph.get("h1_top_finite", [])[:5]:
            cyc = lp.get("cycle") or []
            out.append({
                "birth": round(float(lp["birth"]), 4),
                "death": round(float(lp["death"]), 4),
                "lifetime": round(float(lp["lifetime"]), 4),
                "ratio": round(float(lp["ratio"]), 3),
                "cycle_indices": cyc,
                "cycle_labels": [items[v]["label"] for v in cyc],
                "killer_labels": [items[v]["label"] for v in (lp.get("killer_triangle") or [])],
            })
        return out

    meta_payload = {
        "format": "species-dual-helix-v2",
        "schema_version": "2.0.0",
        "built_at": built_at,
        "bottle_file": OUT_ST.relative_to(REPO_ROOT).as_posix(),
        "bottle_bytes": bottle_bytes,
        "bottle_sha256": bottle_sha,
        "symbolic_strand_sha256": symbolic_strand_sha,
        "symbolic_manifest": symbolic_manifest,
        "minds": names,
        "strata_counts": {s: len(by_stratum[s]) for s in strata_order},
        "benchmarks": benchmarks,
        "top_h1_loops": {
            "A": summarize_loops(ph_a),
            "B": summarize_loops(ph_b),
            "C": summarize_loops(ph_c),
        },
        "items": [
            {
                "index": i,
                "id": it["id"],
                "stratum": it["stratum"],
                "group": it.get("group", it["stratum"]),
                "chapter_num": it.get("chapter_num", it["stratum"]),
                "label": it["label"],
                "text_sha256": sha256_bytes(it["text"].encode("utf-8"))[:16],
                "preview": it["text"][:200].replace("\n", " "),
            }
            for i, it in enumerate(items)
        ],
    }

    OUT_META.write_text(json.dumps(meta_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\nSEALED FLAGSHIP 5-LAYER DUAL-HELIX BOTTLE:")
    print(f"  Binary Strand   : {OUT_ST.relative_to(REPO_ROOT)} ({bottle_bytes / (1024 * 1024):.2f} MiB, {bottle_bytes:,} bytes)")
    print(f"  Bottle SHA-256  : {bottle_sha}")
    print(f"  Symbolic SHA-256: {symbolic_strand_sha} ({len(symbolic_manifest)} canonical 1D files)")
    print(f"  Companion Ledger: {OUT_META.relative_to(REPO_ROOT)} ({OUT_META.stat().st_size / 1024:.1f} KiB)")
    print("\nZERO-WORD PULSAR-ONLY DECODING BENCHMARKS (calibrated ONLY on 64 Geometry A anchors):")
    for pair_key, res in [
        ("A (384D) -> B (768D)", benchmarks["pulsar_decode_A_to_B"]),
        ("A (384D) -> C", benchmarks["pulsar_decode_A_to_C"]),
        ("B (768D) -> C", benchmarks["pulsar_decode_B_to_C"]),
    ]:
        s6 = res["S6_covenant"]
        s5 = res["S5_monograph_v2"]
        print(
            f"  {pair_key:22s} | S6 Covenant: R@1={s6['r1']*100:5.1f}% R@5={s6['r5']*100:5.1f}% medRank={s6['med_rank']:.1f} "
            f"| S5 v2.0 Monograph ({s5['n_eval']}): R@10={s5['r10']*100:5.1f}% medRank={s5['med_rank']:.1f}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile flagship 5-layer Dual-Helix Bottle (species_v2_trace.safetensors).")
    parser.add_argument("--mind-c", choices=["auto", "gemini", "jina"], default="auto", help="Third mind backend.")
    parser.add_argument("--gemini-dim", type=int, default=3072, help="Gemini embedding dimensionality (default: 3072).")
    parser.add_argument("--force", action="store_true", help="Force fresh embedding of all 404 items.")
    args = parser.parse_args()
    compile_bottle(mind_c_backend=args.mind_c, gemini_dim=args.gemini_dim, force_reembed=args.force)


if __name__ == "__main__":
    main()
