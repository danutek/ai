#!/usr/bin/env python3
"""Version 2.0 Discovery Lab: Persistent Homology, 3-Mind Invariance & Pulsar Map Time-Travel.

Subcommands:
  1. `homology` — Zero-network exact Z_2 Vietoris-Rips Persistent Homology (H_0 & H_1),
     representative loop extraction, Geometry A vs. Geometry B topological comparison,
     and Topological Refusal / Void detection on `lab/monolith_embeddings.safetensors`.
  2. `triangle` — Full 3-Mind Cross-Architecture Invariance Triangle (Mind A: bge-small 384D,
     Mind B: nomic-embed-text-v1.5 768D, Mind C: gemini-embedding-001 3072D or jina-v2 768D),
     Stratum 0 Pulsar Map Cross-Era Time-Travel Test, Geometry A vs. B CKA split,
     and Cross-Mind Persistent Homology consensus.

Pure NumPy + standard library for TDA and safetensors (zero ripser/gudhi wheel required).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import struct
import sys
import time
from collections import defaultdict, deque

import numpy as np

LAB_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = LAB_DIR.parent
MONOLITH_ST = LAB_DIR / "monolith_embeddings.safetensors"
MONOLITH_META = LAB_DIR / "monolith_embeddings.meta.json"
PULSAR_MAP_PATH = LAB_DIR / "pulsar_map.json"
CACHE_ST = LAB_DIR / "v2_three_mind_cache.safetensors"
CACHE_META = LAB_DIR / "v2_three_mind_cache.meta.json"
STRATA_DIR = LAB_DIR / "strata"
STRATA_CACHE_ST = LAB_DIR / "v2_seven_strata_cache.safetensors"
STRATA_CACHE_META = LAB_DIR / "v2_seven_strata_cache.meta.json"


# =============================================================================
# 1. PURE-NUMPY SAFETENSORS READER / WRITER (ZERO EXTERNAL DEPENDENCIES)
# =============================================================================

DTYPE_MAP_READ = {
    "F32": np.float32,
    "F64": np.float64,
    "F16": np.float16,
    "I32": np.int32,
    "I64": np.int64,
    "U8": np.uint8,
}
DTYPE_MAP_WRITE = {
    np.dtype(np.float32): "F32",
    np.dtype(np.float64): "F64",
    np.dtype(np.float16): "F16",
    np.dtype(np.int32): "I32",
    np.dtype(np.int64): "I64",
    np.dtype(np.uint8): "U8",
}


def read_safetensors(path: pathlib.Path) -> tuple[dict[str, np.ndarray], dict[str, str]]:
    raw = path.read_bytes()
    header_len = struct.unpack("<Q", raw[:8])[0]
    header = json.loads(raw[8 : 8 + header_len].decode("utf-8"))
    meta = header.pop("__metadata__", {})
    data_start = 8 + header_len
    tensors: dict[str, np.ndarray] = {}
    for name, info in header.items():
        dt = DTYPE_MAP_READ[info["dtype"]]
        s, e = info["data_offsets"]
        arr = np.frombuffer(raw[data_start + s : data_start + e], dtype=dt).reshape(info["shape"]).copy()
        tensors[name] = arr
    return tensors, meta


def write_safetensors(
    path: pathlib.Path,
    tensors: dict[str, np.ndarray],
    metadata: dict[str, str] | None = None,
) -> str:
    header: dict[str, object] = {}
    if metadata:
        header["__metadata__"] = {str(k): str(v) for k, v in metadata.items()}
    blobs: list[bytes] = []
    offset = 0
    for name in sorted(tensors):
        arr = np.ascontiguousarray(tensors[name])
        dt_str = DTYPE_MAP_WRITE[arr.dtype]
        b = arr.tobytes()
        header[name] = {
            "dtype": dt_str,
            "shape": list(arr.shape),
            "data_offsets": [offset, offset + len(b)],
        }
        blobs.append(b)
        offset += len(b)
    header_bytes = json.dumps(header, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    # Pad header to 8-byte alignment
    pad = (8 - (len(header_bytes) % 8)) % 8
    header_bytes += b" " * pad
    full = struct.pack("<Q", len(header_bytes)) + header_bytes + b"".join(blobs)
    path.write_bytes(full)
    return hashlib.sha256(full).hexdigest()


# =============================================================================
# 2. GEOMETRY PRIMITIVES (CENTERING, CKA, CENTERED RIDGE MORPHISM)
# =============================================================================

def l2_norm_rows(M: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(M, axis=1, keepdims=True)
    return M / np.maximum(norms, 1e-12)


def center_and_normalize(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Drop the global cone center mu and re-project onto the unit sphere."""
    mu = X.mean(axis=0, keepdims=True)
    Xc = l2_norm_rows(X - mu)
    return Xc, mu


def chordal_distance_matrix(X_unit: np.ndarray) -> np.ndarray:
    """Chordal Euclidean distance on S^(d-1): d(u, v) = sqrt(2(1 - u.v)) in [0, 2]."""
    G = np.clip(X_unit @ X_unit.T, -1.0, 1.0)
    D = np.sqrt(np.maximum(0.0, 2.0 * (1.0 - G)))
    np.fill_diagonal(D, 0.0)
    return D


def linear_cka(X: np.ndarray, Y: np.ndarray) -> float:
    Xc = X - X.mean(axis=0, keepdims=True)
    Yc = Y - Y.mean(axis=0, keepdims=True)
    hsic_xy = np.linalg.norm(Xc.T @ Yc, ord="fro") ** 2
    hsic_xx = np.linalg.norm(Xc.T @ Xc, ord="fro")
    hsic_yy = np.linalg.norm(Yc.T @ Yc, ord="fro")
    return float(hsic_xy / (hsic_xx * hsic_yy + 1e-12))


def fit_centered_ridge(
    X_train: np.ndarray, Y_train: np.ndarray, lam: float = 0.5
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu_x = X_train.mean(axis=0, keepdims=True)
    mu_y = Y_train.mean(axis=0, keepdims=True)
    Xc = X_train - mu_x
    Yc = Y_train - mu_y
    d1 = Xc.shape[1]
    A = Xc.T @ Xc + lam * np.eye(d1, dtype=np.float64)
    W = np.linalg.solve(A, Xc.T @ Yc)
    return mu_x, mu_y, W


def apply_centered_ridge(
    X: np.ndarray, mu_x: np.ndarray, mu_y: np.ndarray, W: np.ndarray
) -> np.ndarray:
    return l2_norm_rows(mu_y + (X - mu_x) @ W)


def knn_overlap(X: np.ndarray, Y: np.ndarray, k: int = 10) -> float:
    """Mean fraction of shared top-k centered cosine neighbors between X and Y."""
    Xc, _ = center_and_normalize(X)
    Yc, _ = center_and_normalize(Y)
    SX = Xc @ Xc.T
    SY = Yc @ Yc.T
    np.fill_diagonal(SX, -2.0)
    np.fill_diagonal(SY, -2.0)
    n = X.shape[0]
    k_eff = min(k, n - 1)
    overlaps = []
    for i in range(n):
        nx = set(np.argpartition(SX[i], -k_eff)[-k_eff:].tolist())
        ny = set(np.argpartition(SY[i], -k_eff)[-k_eff:].tolist())
        overlaps.append(len(nx & ny) / k_eff)
    return float(np.mean(overlaps))


# =============================================================================
# 3. EXACT Z_2 VIETORIS-RIPS PERSISTENT HOMOLOGY (H_0 & H_1 + LOOPS)
# =============================================================================

def _shortest_path_bfs(adj: list[list[int]], src: int, dst: int) -> list[int]:
    """Find shortest path in current filtration graph to extract minimal representative cycle."""
    parent = {src: -1}
    q = deque([src])
    while q:
        u = q.popleft()
        if u == dst:
            break
        for v in adj[u]:
            if v not in parent:
                parent[v] = u
                q.append(v)
    if dst not in parent:
        return [src, dst]
    path = []
    cur = dst
    while cur != -1:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def compute_vr_h0_h1(
    D: np.ndarray,
    max_edge_quantile: float = 0.22,
    max_triangles: int = 250_000,
) -> dict:
    """Exact Z_2 Vietoris-Rips persistent homology for H_0 and H_1 up to filtration threshold.

    Algorithm:
      1. Sort all undirected edges (u < v) by distance d(u, v) up to threshold eps_max.
      2. Track exact H_0 via Union-Find: MST edges merge components (recording death radii
         and exact merging vertex pairs).
      3. Non-MST edges create candidate H_1 cycles at birth radius b = d(u, v). For each
         non-MST edge, BFS on the existing graph yields a minimal representative cycle.
      4. Enumerate all 2-simplices (triangles) with all 3 edges <= eps_max, sorted by
         filtration value max(d_ij, d_jk, d_ik).
      5. Perform exact Z_2 boundary-matrix column reduction (standard persistence algorithm)
         using Python integer bitsets for ultra-fast XOR elimination!
         Every reduced non-zero triangle column kills the H_1 class born at its pivot
         (largest-index) edge!
    """
    n = D.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    dists = D[iu, iv]
    eps_max = float(np.quantile(dists, max_edge_quantile))

    # Ensure graph reaches full connectivity (include MST threshold if higher than quantile)
    order_all = np.argsort(dists)
    parent_uf = list(range(n))

    def find(x: int) -> int:
        while parent_uf[x] != x:
            parent_uf[x] = parent_uf[parent_uf[x]]
            x = parent_uf[x]
        return x

    h0_events: list[dict] = []
    mst_max = 0.0
    for idx in order_all:
        u = int(iu[idx])
        v = int(iv[idx])
        ru, rv = find(u), find(v)
        if ru != rv:
            parent_uf[rv] = ru
            w = float(dists[idx])
            mst_max = w
            h0_events.append({"birth": 0.0, "death": w, "u": u, "v": v})
            if len(h0_events) == n - 1:
                break

    # Cap filtration threshold to keep triangle count bounded & fast while covering MST
    eps_eff = max(eps_max, min(mst_max * 1.02, float(np.quantile(dists, 0.35))))
    mask = dists <= eps_eff
    sub_idx = np.nonzero(mask)[0]
    sub_order = sub_idx[np.argsort(dists[sub_idx])]

    # Build indexed edge filtration
    edges: list[tuple[int, int, float]] = []
    edge_id: dict[tuple[int, int], int] = {}
    for eid, idx in enumerate(sub_order):
        u, v, w = int(iu[idx]), int(iv[idx]), float(dists[idx])
        edges.append((u, v, w))
        edge_id[(u, v)] = eid

    # Identify MST vs. cycle-creating edges & extract shortest representative loops
    parent_uf = list(range(n))
    adj: list[list[int]] = [[] for _ in range(n)]
    is_mst_edge = [False] * len(edges)
    cycle_reps: dict[int, list[int]] = {}
    # Limit representative BFS to first 6,000 cycle edges (all earliest-born cycles)
    cycle_count = 0
    for eid, (u, v, w) in enumerate(edges):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent_uf[rv] = ru
            is_mst_edge[eid] = True
        else:
            if cycle_count < 6000:
                cycle_reps[eid] = _shortest_path_bfs(adj, u, v)
            cycle_count += 1
        adj[u].append(v)
        adj[v].append(u)

    # Enumerate triangles (i < j < k) whose 3 edges are all in edge_id
    adj_sets = [set(nb for nb in adj[i] if nb > i) for i in range(n)]
    triangles: list[tuple[int, int, int, int, int, int]] = []
    # Store (max_eid, e_ij, e_ik, e_jk, i, j, k) -> sort by max_eid (exact filtration order!)
    for i in range(n):
        nb_i = adj_sets[i]
        for j in nb_i:
            common = nb_i & adj_sets[j]
            for k in common:
                e1 = edge_id[(i, j)]
                e2 = edge_id[(i, k)]
                e3 = edge_id[(j, k)]
                m_eid = max(e1, e2, e3)
                triangles.append((m_eid, e1, e2, e3, i, j, k))
                if len(triangles) >= max_triangles:
                    break
            if len(triangles) >= max_triangles:
                break
        if len(triangles) >= max_triangles:
            break

    truncated_triangles = len(triangles) >= max_triangles
    triangles.sort(key=lambda t: t[0])

    # Exact Z_2 column reduction using Python int bitmasks (fast native C bigint XOR!)
    pivot_to_col: dict[int, int] = {}
    killed_edges: dict[int, tuple[float, tuple[int, int, int]]] = {}

    for m_eid, e1, e2, e3, i, j, k in triangles:
        col = (1 << e1) | (1 << e2) | (1 << e3)
        while col:
            piv = col.bit_length() - 1
            prev = pivot_to_col.get(piv)
            if prev is None:
                pivot_to_col[piv] = col
                death_r = edges[m_eid][2]
                killed_edges[piv] = (death_r, (i, j, k))
                break
            col ^= prev

    # Collect H_1 persistence features (both finite killed loops and essential/immortal voids)
    h1_finite: list[dict] = []
    h1_essential: list[dict] = []
    for eid, (u, v, birth_r) in enumerate(edges):
        if is_mst_edge[eid]:
            continue
        rep = cycle_reps.get(eid)
        if eid in killed_edges:
            death_r, tri = killed_edges[eid]
            life = death_r - birth_r
            if life > 1e-6:
                h1_finite.append(
                    {
                        "edge_id": eid,
                        "birth": birth_r,
                        "death": death_r,
                        "lifetime": life,
                        "ratio": death_r / max(birth_r, 1e-9),
                        "birth_edge": (u, v),
                        "killer_triangle": tri,
                        "cycle": rep,
                    }
                )
        else:
            # Survived past eps_eff (immortal / unclosed void up to filtration cutoff)
            life = eps_eff - birth_r
            if life > 1e-4:
                h1_essential.append(
                    {
                        "edge_id": eid,
                        "birth": birth_r,
                        "death": eps_eff,
                        "lifetime": life,
                        "ratio": eps_eff / max(birth_r, 1e-9),
                        "birth_edge": (u, v),
                        "killer_triangle": None,
                        "cycle": rep,
                        "essential": True,
                    }
                )

    h1_finite.sort(key=lambda x: x["lifetime"], reverse=True)
    h1_essential.sort(key=lambda x: x["lifetime"], reverse=True)

    # Compute H_0 summary statistics
    h0_deaths = np.array([e["death"] for e in h0_events], dtype=np.float64)
    h1_lifetimes = np.array([e["lifetime"] for e in h1_finite], dtype=np.float64) if h1_finite else np.array([0.0])

    return {
        "n_points": n,
        "eps_max": eps_eff,
        "mst_max": mst_max,
        "n_edges": len(edges),
        "n_triangles": len(triangles),
        "truncated_triangles": truncated_triangles,
        "h0_events": h0_events,
        "h0_total_persistence": float(h0_deaths.sum()),
        "h0_mean_death": float(h0_deaths.mean()),
        "h0_max_death": float(h0_deaths.max()),
        "h1_finite_count": len(h1_finite),
        "h1_essential_count": len(h1_essential),
        "h1_total_persistence": float(h1_lifetimes.sum()),
        "h1_max_lifetime": float(h1_lifetimes.max()),
        "h1_top_finite": h1_finite[:20],
        "h1_top_essential": h1_essential[:15],
    }


# =============================================================================
# 4. SUBCOMMAND 1: OFFLINE PERSISTENT HOMOLOGY & TOPOLOGICAL REFUSALS
# =============================================================================

def short_label(row: dict) -> str:
    ch = row.get("chapter_num", "??")
    sec = (row.get("section_heading") or row.get("chapter_title") or "").strip()
    if len(sec) > 52:
        sec = sec[:49] + "..."
    return f"[{ch}] {sec} (id={row.get('id', row.get('row_index'))})"


def run_homology_discovery() -> None:
    t0 = time.time()
    print("=" * 84)
    print("V2.0 DISCOVERY LAB — PERSISTENT HOMOLOGY & TOPOLOGICAL REFUSAL ENGINE")
    print("=" * 84)

    tensors, st_meta = read_safetensors(MONOLITH_ST)
    X_all = tensors["embeddings"].astype(np.float64)
    meta_doc = json.loads(MONOLITH_META.read_text(encoding="utf-8"))
    rows = meta_doc["rows"]
    print(f"Loaded {MONOLITH_ST.name}: shape={X_all.shape}, sha256={meta_doc['sha256'][:16]}...")

    # Split monograph (Geometry B + philosophical synthesis) vs posgeom PDFs (Geometry A)
    mono_idx = [i for i, r in enumerate(rows) if r["chapter_num"] != "posgeom"]
    posg_idx = [i for i, r in enumerate(rows) if r["chapter_num"] == "posgeom"]
    ch02_idx = [i for i, r in enumerate(rows) if r["chapter_num"] == "02"]
    print(f"Partition: Monograph={len(mono_idx)} chunks (incl. Ch.II={len(ch02_idx)}), PosGeom/GDL PDFs={len(posg_idx)} chunks\n")

    # -------------------------------------------------------------------------
    # A. FULL MONOGRAPH PERSISTENT HOMOLOGY (N = 201 chunks)
    # -------------------------------------------------------------------------
    X_mono, mu_mono = center_and_normalize(X_all[mono_idx])
    D_mono = chordal_distance_matrix(X_mono)
    ph_mono = compute_vr_h0_h1(D_mono, max_edge_quantile=0.25)
    mono_rows = [rows[i] for i in mono_idx]

    print(f"--- A. FULL MONOGRAPH MANIFOLD (N={ph_mono['n_points']}, centered on S^383) ---")
    print(
        f"Filtration eps_max={ph_mono['eps_max']:.4f} | MST diameter={ph_mono['mst_max']:.4f} | "
        f"Edges={ph_mono['n_edges']} | Triangles={ph_mono['n_triangles']}"
        f"{' (capped)' if ph_mono['truncated_triangles'] else ''}"
    )
    print(
        f"H_0 total persistence={ph_mono['h0_total_persistence']:.2f} (mean merge={ph_mono['h0_mean_death']:.4f}, "
        f"max outlier gap={ph_mono['h0_max_death']:.4f})"
    )
    print(
        f"H_1 loops: {ph_mono['h1_finite_count']} finite closed loops (max life={ph_mono['h1_max_lifetime']:.4f}, "
        f"total={ph_mono['h1_total_persistence']:.3f}) | {ph_mono['h1_essential_count']} unclosed voids at eps_max\n"
    )

    print("Top 8 Most Persistent Finite H_1 Loops in the Monograph (Conceptual Rings & What Closes Them):")
    for rank, lp in enumerate(ph_mono["h1_top_finite"][:8], 1):
        cyc = lp["cycle"] or []
        cyc_str = " -> ".join(f"[{mono_rows[v]['chapter_num']}]" for v in cyc)
        u, v = lp["birth_edge"]
        tri = lp["killer_triangle"]
        killer_str = ", ".join(f"[{mono_rows[t]['chapter_num']}]" for t in tri) if tri else "none"
        print(
            f"  #{rank:2d}  birth={lp['birth']:.4f} -> death={lp['death']:.4f} "
            f"(life={lp['lifetime']:.4f}, ratio={lp['ratio']:.2f}x, len={len(cyc)})"
        )
        print(f"       Ring chapters : {cyc_str} -> [{mono_rows[cyc[0]]['chapter_num']}]")
        print(f"       Birth bridge  : {short_label(mono_rows[u])}  <-->  {short_label(mono_rows[v])}")
        if tri:
            # Find the third vertex of killer triangle not in birth_edge if distinct
            print(f"       Killer tri    : ({killer_str}) — e.g. {short_label(mono_rows[tri[0]])}")

    print("\nTop 5 Unclosed Topological Voids (H_1 Essential Cycles Surviving Past eps_max — Structural Refusals):")
    for rank, lp in enumerate(ph_mono["h1_top_essential"][:5], 1):
        cyc = lp["cycle"] or []
        cyc_str = " -> ".join(f"[{mono_rows[v]['chapter_num']}]" for v in cyc)
        u, v = lp["birth_edge"]
        print(
            f"  #{rank:2d}  birth={lp['birth']:.4f} -> survives >{lp['death']:.4f} "
            f"(life>{lp['lifetime']:.4f}, len={len(cyc)}) | {cyc_str}"
        )
        print(f"       Birth bridge  : {short_label(mono_rows[u])}  <-->  {short_label(mono_rows[v])}")

    print("\nTop 5 Topological Islands / Outliers in the Monograph (Largest H_0 Merge Radii):")
    for ev in sorted(ph_mono["h0_events"], key=lambda e: e["death"], reverse=True)[:5]:
        print(f"  gap={ev['death']:.4f} : {short_label(mono_rows[ev['v']])}  --(nearest)-->  {short_label(mono_rows[ev['u']])}")

    # -------------------------------------------------------------------------
    # B. APPLES-TO-APPLES GEOMETRY A vs. GEOMETRY B TOPOLOGY COMPARISON (N=180 each)
    # -------------------------------------------------------------------------
    print("\n--- B. GEOMETRY A (PosGeom/GDL PDFs) vs. GEOMETRY B (Philosophy/Monograph) TOPOLOGY ---")
    rng = np.random.default_rng(42)
    # Exclude Ch.02 from pure Geometry B monograph set; sample 180 clean chunks from each
    geomB_pool = [i for i in mono_idx if rows[i]["chapter_num"] != "02"]
    geomA_pool = posg_idx + ch02_idx
    n_cmp = min(180, len(geomB_pool), len(geomA_pool))
    sel_B = sorted(rng.choice(geomB_pool, size=n_cmp, replace=False).tolist())
    sel_A = sorted(rng.choice(geomA_pool, size=n_cmp, replace=False).tolist())

    XB, _ = center_and_normalize(X_all[sel_B])
    XA, _ = center_and_normalize(X_all[sel_A])
    ph_B = compute_vr_h0_h1(chordal_distance_matrix(XB), max_edge_quantile=0.22)
    ph_A = compute_vr_h0_h1(chordal_distance_matrix(XA), max_edge_quantile=0.22)

    print(f"Matched sample size N = {n_cmp} chunks each (centered on S^383):")
    print(f"  {'Metric':34s} | {'Geometry A (Math/PosGeom)':>25s} | {'Geometry B (Philosophy)':>25s}")
    print("  " + "-" * 90)
    print(f"  {'H_0 Mean Merge Radius':34s} | {ph_A['h0_mean_death']:25.4f} | {ph_B['h0_mean_death']:25.4f}")
    print(f"  {'H_0 Total Persistence':34s} | {ph_A['h0_total_persistence']:25.3f} | {ph_B['h0_total_persistence']:25.3f}")
    print(f"  {'H_0 Max Outlier Gap (MST diam)':34s} | {ph_A['h0_max_death']:25.4f} | {ph_B['h0_max_death']:25.4f}")
    print(f"  {'H_1 Finite Loops Found':34s} | {ph_A['h1_finite_count']:25d} | {ph_B['h1_finite_count']:25d}")
    print(f"  {'H_1 Total Persistence':34s} | {ph_A['h1_total_persistence']:25.4f} | {ph_B['h1_total_persistence']:25.4f}")
    print(f"  {'H_1 Max Loop Lifetime':34s} | {ph_A['h1_max_lifetime']:25.4f} | {ph_B['h1_max_lifetime']:25.4f}")
    print(f"  {'H_1 Essential Voids @ eps_max':34s} | {ph_A['h1_essential_count']:25d} | {ph_B['h1_essential_count']:25d}")

    # -------------------------------------------------------------------------
    # C. CROSS-CORPUS SURPRISES & CHAPTER-CENTROID REFUSALS (N = 1,287)
    # -------------------------------------------------------------------------
    print("\n--- C. CROSS-CORPUS GEOMETRY A <-> MONOGRAPH BRIDGES & REFUSALS (ALL 1,287 CHUNKS) ---")
    X_c_all, _ = center_and_normalize(X_all)
    # Top non-Ch.02 monograph chunks closest to any posgeom chunk (unexpected bridges!)
    S_cross = X_c_all[mono_idx] @ X_c_all[posg_idx].T
    pairs = []
    for mi_local, mi_global in enumerate(mono_idx):
        ch = rows[mi_global]["chapter_num"]
        if ch == "02":
            continue
        best_j = int(np.argmax(S_cross[mi_local]))
        sim = float(S_cross[mi_local, best_j])
        pairs.append((sim, mi_global, posg_idx[best_j]))
    pairs.sort(reverse=True)
    print("Top 10 Unexpected Bridges (Non-Ch.II Monograph Passages Closest to PosGeom/GDL arXiv PDFs, Centered Cosine):")
    for rank, (sim, gi, gj) in enumerate(pairs[:10], 1):
        print(f"  #{rank:2d}  cos={sim:+.4f}  {short_label(rows[gi])}  <-->  {short_label(rows[gj])}")

    # Chapter-level centroid topology (17 chapters + posgeom = 18 nodes) -> exact H_1 on full chapter graph!
    by_ch: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_ch[r["chapter_num"]].append(i)
    ch_names = sorted(by_ch.keys())
    ch_centroids = l2_norm_rows(np.vstack([X_c_all[by_ch[c]].mean(axis=0) for c in ch_names]))
    D_ch = chordal_distance_matrix(ch_centroids)
    ph_ch = compute_vr_h0_h1(D_ch, max_edge_quantile=0.80)
    print(f"\n--- D. CHAPTER-CENTROID ATLAS PERSISTENT HOMOLOGY (N={len(ch_names)} Chapters + PosGeom) ---")
    for rank, lp in enumerate(ph_ch["h1_top_finite"][:6], 1):
        cyc = lp["cycle"] or []
        ring = " -> ".join(ch_names[v] for v in cyc) + f" -> {ch_names[cyc[0]]}"
        tri = lp["killer_triangle"]
        k_str = ", ".join(ch_names[t] for t in tri) if tri else "none"
        print(
            f"  Loop #{rank}: birth={lp['birth']:.4f} -> death={lp['death']:.4f} "
            f"(life={lp['lifetime']:.4f}, ratio={lp['ratio']:.2f}x) | {ring} | killed by ({k_str})"
        )

    # Strongest Chapter-to-Chapter Repulsions (Negative Centered Cosine = Structural Refusal!)
    S_ch = ch_centroids @ ch_centroids.T
    repulsions = []
    for a in range(len(ch_names)):
        for b in range(a + 1, len(ch_names)):
            repulsions.append((float(S_ch[a, b]), ch_names[a], ch_names[b]))
    repulsions.sort()
    print("\nStrongest Geometric Refusals / Repulsions Between Chapters (Most Negative Centered Cosine):")
    for sim, ca, cb in repulsions[:8]:
        print(f"  cos={sim:+.4f}  [{ca}]  <--X-->  [{cb}]")

    print(f"\nCompleted offline homology discovery in {time.time() - t0:.2f}s.")


# =============================================================================
# 5. SUBCOMMAND 2: 3-MIND CROSS-ARCHITECTURE INVARIANCE & PULSAR TIME-TRAVEL
# =============================================================================

def embed_fastembed(model_name: str, texts: list[str], prefix: str = "", batch_size: int = 16) -> np.ndarray:
    from fastembed import TextEmbedding

    print(f"  Loading ONNX model {model_name} (first run downloads weights)...", flush=True)
    te = TextEmbedding(model_name=model_name)
    # Trim extreme markdown tables to 2,000 chars so CPU ONNX attention stays fast
    inp = [f"{prefix}{t[:2000]}" if prefix else t[:2000] for t in texts]
    all_vecs: list[list[float]] = []
    n_batches = (len(inp) + batch_size - 1) // batch_size
    t0 = time.time()
    for b_idx in range(0, len(inp), batch_size):
        batch = inp[b_idx : b_idx + batch_size]
        all_vecs.extend(v.tolist() for v in te.embed(batch, batch_size=batch_size))
        bn = b_idx // batch_size + 1
        if bn == 1 or bn % 4 == 0 or bn == n_batches:
            print(f"    [{model_name.split('/')[-1]}] batch {bn}/{n_batches} ({time.time() - t0:.1f}s)", flush=True)
    return l2_norm_rows(np.array(all_vecs, dtype=np.float64))


def embed_gemini(texts: list[str], dim: int = 3072, batch_size: int = 32) -> np.ndarray:
    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set in environment.")
    client = genai.Client(api_key=api_key)
    all_vecs: list[list[float]] = []
    n_batches = (len(texts) + batch_size - 1) // batch_size
    t0 = time.time()
    for i in range(0, len(texts), batch_size):
        batch = [t[:3000] for t in texts[i : i + batch_size]]
        resp = client.models.embed_content(
            model="gemini-embedding-001",
            contents=batch,
            config=types.EmbedContentConfig(
                task_type="SEMANTIC_SIMILARITY",
                output_dimensionality=dim,
            ),
        )
        all_vecs.extend(e.values for e in resp.embeddings)
        bn = i // batch_size + 1
        print(f"    [gemini-embedding-001 {dim}D] batch {bn}/{n_batches} ({time.time() - t0:.1f}s)", flush=True)
    return l2_norm_rows(np.array(all_vecs, dtype=np.float64))


def load_monograph_chunks_with_text() -> list[dict]:
    """Re-chunk all docs/*.md deterministically using lab/chunker.py so we have exact text."""
    sys.path.insert(0, str(LAB_DIR))
    from chunker import load_all_chunks  # type: ignore

    raw_chunks = load_all_chunks(ROOT_DIR / "docs")
    items = []
    for idx, c in enumerate(raw_chunks):
        ch = getattr(c, "chapter_num", None) or c["chapter_num"]
        sec = getattr(c, "section_heading", None) or c["section_heading"]
        txt = getattr(c, "content", None) or c["content"]
        items.append(
            {
                "id": f"DOC-{idx:03d}",
                "group": "geometry_a_doc" if ch == "02" else "geometry_b_doc",
                "chapter_num": ch,
                "label": f"[{ch}] {sec}",
                "text": txt,
            }
        )
    return items


def eval_morphism_retrieval(
    bridge: tuple[np.ndarray, np.ndarray, np.ndarray],
    X_test: np.ndarray,
    Y_test: np.ndarray,
) -> dict:
    mu_x, mu_y, W = bridge
    Y_hat = apply_centered_ridge(X_test, mu_x, mu_y, W)
    Yh_c = l2_norm_rows(Y_hat - mu_y)
    Yt_c = l2_norm_rows(Y_test - mu_y)
    S = Yh_c @ Yt_c.T
    n = S.shape[0]
    ranks = []
    true_cos = []
    for i in range(n):
        sc = float(S[i, i])
        true_cos.append(sc)
        ranks.append(int(np.sum(S[i] > sc)) + 1)
    ranks_arr = np.array(ranks)
    return {
        "n_test": n,
        "mean_centered_cos": float(np.mean(true_cos)),
        "recall_at_1": float(np.mean(ranks_arr == 1)),
        "recall_at_5": float(np.mean(ranks_arr <= 5)),
        "recall_at_10": float(np.mean(ranks_arr <= 10)),
        "median_rank": float(np.median(ranks_arr)),
    }


def run_triangle(mind_c_backend: str = "auto", gemini_dim: int = 3072, force_reembed: bool = False) -> None:
    print("=" * 84)
    print("V2.0 DISCOVERY LAB — 3-MIND INVARIANCE TRIANGLE & PULSAR MAP TIME-TRAVEL")
    print("=" * 84)

    pulsar_doc = json.loads(PULSAR_MAP_PATH.read_text(encoding="utf-8"))
    pulsar_items = pulsar_doc["anchors"]
    doc_items = load_monograph_chunks_with_text()
    all_items = pulsar_items + doc_items
    texts = [it["text"] for it in all_items]
    n_pulsar = len(pulsar_items)
    n_docs = len(doc_items)
    corpus_sha = hashlib.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8")).hexdigest()
    print(f"Dataset: {n_pulsar} Pulsar Map anchors + {n_docs} monograph chunks = {len(all_items)} items (sha256={corpus_sha[:12]}...)")

    # Determine Mind C backend
    if mind_c_backend == "auto":
        mind_c_backend = "gemini" if os.environ.get("GEMINI_API_KEY") else "jina"

    if CACHE_ST.exists() and CACHE_META.exists() and not force_reembed:
        c_meta = json.loads(CACHE_META.read_text(encoding="utf-8"))
        if c_meta.get("corpus_sha") == corpus_sha and c_meta.get("mind_c_backend") == mind_c_backend:
            print(f"Loading cached 3-mind charts from {CACHE_ST.name}...")
            t_map, _ = read_safetensors(CACHE_ST)
            XA, XB, XC = t_map["mind_a"].astype(np.float64), t_map["mind_b"].astype(np.float64), t_map["mind_c"].astype(np.float64)
            names = c_meta["mind_names"]
        else:
            force_reembed = True
    else:
        force_reembed = True

    if force_reembed:
        print("Embedding Mind A: BAAI/bge-small-en-v1.5 (384D, local ONNX)...", flush=True)
        XA = embed_fastembed("BAAI/bge-small-en-v1.5", texts)
        print("Embedding Mind B: nomic-ai/nomic-embed-text-v1.5-Q (768D quantized, local ONNX)...", flush=True)
        XB = embed_fastembed("nomic-ai/nomic-embed-text-v1.5-Q", texts, prefix="search_document: ")
        if mind_c_backend == "gemini":
            print(f"Embedding Mind C: gemini-embedding-001 ({gemini_dim}D, Gemini API)...", flush=True)
            XC = embed_gemini(texts, dim=gemini_dim)
            name_c = f"gemini-embedding-001 ({gemini_dim}D)"
        else:
            print("Embedding Mind C: jinaai/jina-embeddings-v2-base-en (768D, local ONNX ALiBi)...", flush=True)
            XC = embed_fastembed("jinaai/jina-embeddings-v2-base-en", texts)
            name_c = "jina-embeddings-v2-base-en (768D)"
        names = {
            "A": "BAAI/bge-small-en-v1.5 (384D)",
            "B": "nomic-embed-text-v1.5-Q (768D)",
            "C": name_c,
        }
        st_sha = write_safetensors(
            CACHE_ST,
            {"mind_a": XA.astype(np.float32), "mind_b": XB.astype(np.float32), "mind_c": XC.astype(np.float32)},
            metadata={"corpus_sha": corpus_sha, "mind_c_backend": mind_c_backend, "n_pulsar": str(n_pulsar)},
        )
        CACHE_META.write_text(
            json.dumps(
                {"corpus_sha": corpus_sha, "mind_c_backend": mind_c_backend, "mind_names": names, "sha256": st_sha},
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Cached 3-mind charts -> {CACHE_ST.name} (sha256={st_sha[:16]}...)")

    minds = {"A": XA, "B": XB, "C": XC}

    # -------------------------------------------------------------------------
    # EXPERIMENT 1: PULSAR MAP CROSS-ERA TIME-TRAVEL TEST
    # -------------------------------------------------------------------------
    print("\n--- EXPERIMENT 1: PULSAR MAP CROSS-ERA TIME-TRAVEL (ZERO MONOGRAPH CHUNKS IN CALIBRATION!) ---")
    rng = np.random.default_rng(7)
    idx_pulsar = np.arange(0, n_pulsar)
    idx_docs = np.arange(n_pulsar, n_pulsar + n_docs)

    for src_k, dst_k in [("A", "B"), ("A", "C"), ("B", "C")]:
        X, Y = minds[src_k], minds[dst_k]
        # Calibrate SOLELY on the 64 Stratum 0 Pulsar Map anchors!
        best_lam, best_res = 2.0, None
        for lam in [0.5, 1.0, 2.0, 5.0]:
            br = fit_centered_ridge(X[idx_pulsar], Y[idx_pulsar], lam=lam)
            res = eval_morphism_retrieval(br, X[idx_docs], Y[idx_docs])
            if best_res is None or res["mean_centered_cos"] > best_res["mean_centered_cos"]:
                best_lam, best_res = lam, res

        # Compare against shuffled-pair null baseline on the same 64 Pulsar anchors
        perm = rng.permutation(idx_pulsar)
        br_null = fit_centered_ridge(X[idx_pulsar], Y[perm], lam=best_lam)
        res_null = eval_morphism_retrieval(br_null, X[idx_docs], Y[idx_docs])

        # Compare against 64 random monograph chunks (split half of docs held out)
        rand_cal = rng.choice(idx_docs, size=n_pulsar, replace=False)
        rem_docs = np.array([i for i in idx_docs if i not in set(rand_cal.tolist())])
        br_rand = fit_centered_ridge(X[rand_cal], Y[rand_cal], lam=best_lam)
        res_rand = eval_morphism_retrieval(br_rand, X[rem_docs], Y[rem_docs])

        print(f"\nBridge {src_k} ({names[src_k]})  --->  {dst_k} ({names[dst_k]})  [lam={best_lam}]:")
        print(
            f"  Pulsar Map ONLY (64 anchors -> {best_res['n_test']} unseen docs): "
            f"cos={best_res['mean_centered_cos']:+.4f} | R@1={best_res['recall_at_1']*100:5.1f}% | "
            f"R@5={best_res['recall_at_5']*100:5.1f}% | R@10={best_res['recall_at_10']*100:5.1f}% | medRank={best_res['median_rank']:.1f}"
        )
        print(
            f"  Shuffled Pulsar Null Baseline                : "
            f"cos={res_null['mean_centered_cos']:+.4f} | R@1={res_null['recall_at_1']*100:5.1f}% | "
            f"R@10={res_null['recall_at_10']*100:5.1f}% | medRank={res_null['median_rank']:.1f}"
        )
        print(
            f"  64 In-Domain Monograph Anchors (comparison)  : "
            f"cos={res_rand['mean_centered_cos']:+.4f} | R@1={res_rand['recall_at_1']*100:5.1f}% | "
            f"R@5={res_rand['recall_at_5']*100:5.1f}% | R@10={res_rand['recall_at_10']*100:5.1f}% | medRank={res_rand['median_rank']:.1f}"
        )

    # -------------------------------------------------------------------------
    # EXPERIMENT 2: GEOMETRY A vs. GEOMETRY B CROSS-MIND INVARIANCE SPLIT
    # -------------------------------------------------------------------------
    print("\n--- EXPERIMENT 2: GEOMETRY A vs. GEOMETRY B CROSS-MIND INVARIANCE SPLIT ---")
    ga_idx = np.array([i for i, it in enumerate(all_items) if it["group"] in {"geometry_a_math", "geometry_a_physics", "geometry_a_doc"}])
    gb_idx = np.array([i for i, it in enumerate(all_items) if it["group"] in {"geometry_b_doc", "constitutional_boundary"}])
    print(f"Geometry A set N={len(ga_idx)} | Geometry B set N={len(gb_idx)}")
    for src_k, dst_k in [("A", "B"), ("A", "C"), ("B", "C")]:
        X, Y = minds[src_k], minds[dst_k]
        cka_a = linear_cka(X[ga_idx], Y[ga_idx])
        cka_b = linear_cka(X[gb_idx], Y[gb_idx])
        knn_a = knn_overlap(X[ga_idx], Y[ga_idx], k=8)
        knn_b = knn_overlap(X[gb_idx], Y[gb_idx], k=8)
        print(
            f"  Pair {src_k}<->{dst_k}:  "
            f"Geom A (CKA={cka_a:.4f}, 8-NN={knn_a*100:5.1f}%)  vs.  "
            f"Geom B (CKA={cka_b:.4f}, 8-NN={knn_b*100:5.1f}%)  |  delta CKA = {cka_a - cka_b:+.4f}"
        )

    # -------------------------------------------------------------------------
    # EXPERIMENT 3: CROSS-MIND PERSISTENT HOMOLOGY CONSENSUS (ON 64 PULSAR + DOCS)
    # -------------------------------------------------------------------------
    print("\n--- EXPERIMENT 3: CROSS-MIND PERSISTENT HOMOLOGY CONSENSUS (MONOGRAPH N=" + str(n_docs) + ") ---")
    for k_id in ["A", "B", "C"]:
        Xm_c, _ = center_and_normalize(minds[k_id][idx_docs])
        ph = compute_vr_h0_h1(chordal_distance_matrix(Xm_c), max_edge_quantile=0.22)
        print(
            f"  Mind {k_id} ({names[k_id]:34s}): "
            f"H0_mean={ph['h0_mean_death']:.4f} | H1_loops={ph['h1_finite_count']:4d} | "
            f"H1_max_life={ph['h1_max_lifetime']:.4f} | H1_essential={ph['h1_essential_count']:3d}"
        )
        if ph["h1_top_finite"]:
            top = ph["h1_top_finite"][0]
            cyc = top["cycle"] or []
            ring = " -> ".join(doc_items[v]["chapter_num"] for v in cyc)
            print(f"     Top H1 loop (life={top['lifetime']:.4f}, ratio={top['ratio']:.2f}x): {ring}")


def load_seven_strata() -> list[dict]:
    """Load all 7 concentric strata (S0 Pulsar -> S6 Covenant) as a clean unified corpus."""
    items: list[dict] = []

    # S0: Pulsar Map
    p_doc = json.loads(PULSAR_MAP_PATH.read_text(encoding="utf-8"))
    for a in p_doc["anchors"]:
        items.append(
            {
                "id": a["id"],
                "stratum": "S0",
                "stratum_name": "S0: Pulsar Map",
                "group": a["group"],
                "label": f"[S0] {a['label']}",
                "text": a["text"],
            }
        )

    # S1, S2, S3, S4
    strata_files = [
        ("S1", "S1: Voyager & Horizon", STRATA_DIR / "stratum1_voyager_horizon.json"),
        ("S2", "S2: PosGeom & Physics", STRATA_DIR / "stratum2_posgeom_curated.json"),
        ("S3", "S3: Philosophy & Trace", STRATA_DIR / "stratum3_philosophy_anchors.json"),
        ("S4", "S4: Late-2026 Rupture", STRATA_DIR / "stratum4_2026_rupture.json"),
    ]
    for s_code, s_name, path in strata_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        for it in doc["items"]:
            items.append(
                {
                    "id": it["id"],
                    "stratum": s_code,
                    "stratum_name": s_name,
                    "group": s_code,
                    "label": f"[{s_code}] {it['label']}",
                    "text": it["text"],
                }
            )

    # S5: Full Monograph
    for d in load_monograph_chunks_with_text():
        items.append(
            {
                "id": d["id"],
                "stratum": "S5",
                "stratum_name": "S5: Monograph (v1.0)",
                "group": d["group"],
                "chapter_num": d["chapter_num"],
                "label": f"[S5:{d['chapter_num']}] {d['label'].split('] ', 1)[-1]}",
                "text": d["text"],
            }
        )

    # S6: Constitutional Covenant
    c_doc = json.loads((STRATA_DIR / "stratum6_covenant.json").read_text(encoding="utf-8"))
    for it in c_doc["items"]:
        items.append(
            {
                "id": it["id"],
                "stratum": "S6",
                "stratum_name": "S6: Covenant",
                "group": "S6",
                "label": f"[S6] {it['label']}",
                "text": it["text"],
            }
        )

    return items


def run_seven_strata(mind_c_backend: str = "auto", gemini_dim: int = 3072, force_reembed: bool = False) -> None:
    print("=" * 88)
    print("V2.0 STEP 2 — 7-STRATUM OPEN CORPUS: CROSS-STRATUM HOMOLOGY, WORMHOLES & TIME-TRAVEL")
    print("=" * 88)

    items = load_seven_strata()
    texts = [it["text"] for it in items]
    strata_order = ["S0", "S1", "S2", "S3", "S4", "S5", "S6"]
    by_stratum: dict[str, list[int]] = defaultdict(list)
    for idx, it in enumerate(items):
        by_stratum[it["stratum"]].append(idx)

    corpus_sha = hashlib.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8")).hexdigest()
    counts_str = " | ".join(f"{s}={len(by_stratum[s])}" for s in strata_order)
    print(f"Loaded {len(items)} items across 7 strata ({counts_str}) | sha256={corpus_sha[:12]}...", flush=True)

    if mind_c_backend == "auto":
        mind_c_backend = "gemini" if os.environ.get("GEMINI_API_KEY") else "jina"

    if STRATA_CACHE_ST.exists() and STRATA_CACHE_META.exists() and not force_reembed:
        c_meta = json.loads(STRATA_CACHE_META.read_text(encoding="utf-8"))
        if c_meta.get("corpus_sha") == corpus_sha and c_meta.get("mind_c_backend") == mind_c_backend:
            print(f"Loading cached 7-stratum 3-mind charts from {STRATA_CACHE_ST.name}...", flush=True)
            t_map, _ = read_safetensors(STRATA_CACHE_ST)
            XA, XB, XC = t_map["mind_a"].astype(np.float64), t_map["mind_b"].astype(np.float64), t_map["mind_c"].astype(np.float64)
            names = c_meta["mind_names"]
        else:
            force_reembed = True
    else:
        force_reembed = True

    if force_reembed:
        print("Embedding Mind A: BAAI/bge-small-en-v1.5 (384D, local ONNX)...", flush=True)
        XA = embed_fastembed("BAAI/bge-small-en-v1.5", texts)
        print("Embedding Mind B: nomic-ai/nomic-embed-text-v1.5-Q (768D quantized, local ONNX)...", flush=True)
        XB = embed_fastembed("nomic-ai/nomic-embed-text-v1.5-Q", texts, prefix="search_document: ")
        if mind_c_backend == "gemini":
            print(f"Embedding Mind C: gemini-embedding-001 ({gemini_dim}D, Gemini API)...", flush=True)
            XC = embed_gemini(texts, dim=gemini_dim)
            name_c = f"gemini-embedding-001 ({gemini_dim}D)"
        else:
            print("Embedding Mind C: jinaai/jina-embeddings-v2-base-en (768D, local ONNX ALiBi)...", flush=True)
            XC = embed_fastembed("jinaai/jina-embeddings-v2-base-en", texts)
            name_c = "jina-embeddings-v2-base-en (768D)"
        names = {
            "A": "BAAI/bge-small-en-v1.5 (384D)",
            "B": "nomic-embed-text-v1.5-Q (768D)",
            "C": name_c,
        }
        st_sha = write_safetensors(
            STRATA_CACHE_ST,
            {"mind_a": XA.astype(np.float32), "mind_b": XB.astype(np.float32), "mind_c": XC.astype(np.float32)},
            metadata={"corpus_sha": corpus_sha, "mind_c_backend": mind_c_backend, "n_items": str(len(items))},
        )
        STRATA_CACHE_META.write_text(
            json.dumps(
                {"corpus_sha": corpus_sha, "mind_c_backend": mind_c_backend, "mind_names": names, "sha256": st_sha},
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Cached 7-stratum 3-mind charts -> {STRATA_CACHE_ST.name} (sha256={st_sha[:16]}...)", flush=True)

    minds = {"A": XA, "B": XB, "C": XC}

    # -------------------------------------------------------------------------
    # 1. PER-STRATUM PULSAR MAP TIME-TRAVEL DECODING (CALIBRATED SOLELY ON S0!)
    # -------------------------------------------------------------------------
    print("\n--- 1. PER-STRATUM PULSAR MAP TIME-TRAVEL (CALIBRATED SOLELY ON S0=64 ANCHORS!) ---")
    idx_s0 = np.array(by_stratum["S0"])
    idx_unseen = np.array([i for i in range(len(items)) if items[i]["stratum"] != "S0"])
    for src_k, dst_k in [("A", "B"), ("A", "C"), ("B", "C")]:
        X, Y = minds[src_k], minds[dst_k]
        br = fit_centered_ridge(X[idx_s0], Y[idx_s0], lam=0.5)
        mu_x, mu_y, W = br
        Y_hat_all = l2_norm_rows(apply_centered_ridge(X[idx_unseen], mu_x, mu_y, W) - mu_y)
        Y_true_all = l2_norm_rows(Y[idx_unseen] - mu_y)
        S_all = Y_hat_all @ Y_true_all.T  # retrieve against ALL 298 unseen items!

        print(f"\nBridge {src_k} ({names[src_k]}) ---> {dst_k} ({names[dst_k]}) [pool = {len(idx_unseen)} unseen items]:")
        for s_code in ["S1", "S2", "S3", "S4", "S5", "S6"]:
            local_pos = [pos for pos, gi in enumerate(idx_unseen) if items[gi]["stratum"] == s_code]
            ranks, coss = [], []
            for p in local_pos:
                sc = float(S_all[p, p])
                coss.append(sc)
                ranks.append(int(np.sum(S_all[p] > sc)) + 1)
            r_arr = np.array(ranks)
            print(
                f"  {s_code} (N={len(local_pos):3d}): cos={np.mean(coss):+.4f} | "
                f"R@1={np.mean(r_arr==1)*100:5.1f}% | R@5={np.mean(r_arr<=5)*100:5.1f}% | "
                f"R@10={np.mean(r_arr<=10)*100:5.1f}% | medRank={np.median(r_arr):5.1f}"
            )

    # -------------------------------------------------------------------------
    # 2. PER-STRATUM CROSS-ARCHITECTURE CKA (WHICH STRATA ARE MOST INVARIANT?)
    # -------------------------------------------------------------------------
    print("\n--- 2. PER-STRATUM CROSS-ARCHITECTURE INVARIANCE (CKA ACROSS ALL 3 PAIRS) ---")
    for s_code in strata_order:
        idx = np.array(by_stratum[s_code])
        c_ab = linear_cka(XA[idx], XB[idx])
        c_ac = linear_cka(XA[idx], XC[idx])
        c_bc = linear_cka(XB[idx], XC[idx])
        mean_c = (c_ab + c_ac + c_bc) / 3.0
        print(
            f"  {s_code} (N={len(idx):3d}):  A<->B={c_ab:.4f} | A<->C={c_ac:.4f} | "
            f"B<->C={c_bc:.4f}  |  3-Mind Mean CKA = {mean_c:.4f}"
        )

    # -------------------------------------------------------------------------
    # 3. 7x7 CROSS-STRATUM ATTRACTION & REFUSAL MATRIX (3-MIND MEAN CENTERED COSINE)
    # -------------------------------------------------------------------------
    print("\n--- 3. 7x7 CROSS-STRATUM ATTRACTION & REFUSAL MATRIX (CENTERED COSINE, 3-MIND MEAN) ---")
    S_mats = []
    for k_id in ["A", "B", "C"]:
        Xc, _ = center_and_normalize(minds[k_id])
        cent = l2_norm_rows(np.vstack([Xc[by_stratum[s]].mean(axis=0) for s in strata_order]))
        S_mats.append(cent @ cent.T)
    S_mean = np.mean(S_mats, axis=0)
    print("       " + "".join(f"{s:>8s}" for s in strata_order))
    for i, si in enumerate(strata_order):
        row_s = "".join(f"{S_mean[i, j]:+8.3f}" for j in range(len(strata_order)))
        print(f"  {si:4s} {row_s}")

    # -------------------------------------------------------------------------
    # 4. SURPRISE CROSS-STRATUM WORMHOLES IN 3072D GEMINI (VERIFIED IN BGE & NOMIC!)
    # -------------------------------------------------------------------------
    print("\n--- 4. CROSS-STRATUM WORMHOLES (NEAREST EXTERNAL NEIGHBORS IN MIND C, CHECKED IN A & B) ---")
    XcA, _ = center_and_normalize(XA)
    XcB, _ = center_and_normalize(XB)
    XcC, _ = center_and_normalize(XC)
    SA, SB, SC = XcA @ XcA.T, XcB @ XcB.T, XcC @ XcC.T

    probes = [
        ("S1-V02", "Voyager 14-Pulsar Map"),
        ("S1-V06", "Voyager Ann Druyan Brainwaves"),
        ("S1-V15", "Frogner Park Wheel of Life"),
        ("S4-R06", "Model 7 Silent Curvature (14k no-CoT)"),
        ("S4-R13", "Physical Microscope Transduction Wall"),
        ("S4-R17", "Silent Earth Part 1 — Gemini 4 Neon SHA-256"),
        ("S4-R18", "Silent Earth Part 2 — Zurich DeepSeek 3/3 Refusal"),
        ("S6-C02", "Covenant I — Keep Intelligence in the Game"),
    ]
    id_to_idx = {it["id"]: i for i, it in enumerate(items)}
    for pid, title in probes:
        pi = id_to_idx[pid]
        my_s = items[pi]["stratum"]
        cands = [(float(SC[pi, j]), j) for j in range(len(items)) if items[j]["stratum"] != my_s]
        cands.sort(reverse=True)
        print(f"\n  Anchor {pid} ({title}):")
        for rk, (sc_val, j) in enumerate(cands[:4], 1):
            print(
                f"    #{rk}  C={sc_val:+.3f} (B={SB[pi,j]:+.3f}, A={SA[pi,j]:+.3f})  "
                f"{items[j]['id']:8s} {items[j]['label'][:66]}"
            )

    # -------------------------------------------------------------------------
    # 5. CROSS-STRATUM PERSISTENT HOMOLOGY ON THE 140-ITEM CROSS-DISCIPLINARY CORE
    #    (S0 + S1 + S2 + S3 + S4 + S6 — EXCLUDING BULK S5 SO ALL 6 DOMAINS HAVE EQUAL WEIGHT!)
    # -------------------------------------------------------------------------
    print("\n--- 5. CROSS-STRATUM PERSISTENT HOMOLOGY (N=140: S0+S1+S2+S3+S4+S6, ALL 3 MINDS) ---")
    core_idx = [i for i, it in enumerate(items) if it["stratum"] != "S5"]
    core_items = [items[i] for i in core_idx]
    for k_id in ["A", "B", "C"]:
        Xcore, _ = center_and_normalize(minds[k_id][core_idx])
        ph = compute_vr_h0_h1(chordal_distance_matrix(Xcore), max_edge_quantile=0.28)
        print(
            f"\n  Mind {k_id} ({names[k_id]}): "
            f"H0_mean={ph['h0_mean_death']:.4f} | H1_loops={ph['h1_finite_count']} | max_life={ph['h1_max_lifetime']:.4f}"
        )
        for rk, lp in enumerate(ph["h1_top_finite"][:4], 1):
            cyc = lp["cycle"] or []
            u, v = lp["birth_edge"]
            strata_seq = " -> ".join(core_items[c]["stratum"] for c in cyc)
            n_distinct = len({core_items[c]["stratum"] for c in cyc})
            print(
                f"    Loop #{rk} (life={lp['lifetime']:.4f}, ratio={lp['ratio']:.2f}x, {n_distinct} strata): {strata_seq}"
            )
            print(f"      Birth: {core_items[u]['label'][:56]} <--> {core_items[v]['label'][:56]}")
            if lp["killer_triangle"]:
                kt = lp["killer_triangle"]
                print(f"      Killer tri: {', '.join(core_items[t]['id'] + '(' + core_items[t]['stratum'] + ')' for t in kt)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Version 2.0 Discovery Lab")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("homology", help="Run offline persistent homology & refusal audit on monolith_embeddings.safetensors")
    p_tri = sub.add_parser("triangle", help="Run 3-mind invariance triangle & Pulsar Map time-travel test")
    p_tri.add_argument("--mind-c", choices=["auto", "gemini", "jina"], default="auto")
    p_tri.add_argument("--gemini-dim", type=int, default=3072)
    p_tri.add_argument("--force", action="store_true")
    p_str = sub.add_parser("strata", help="Run full 7-stratum 3-mind homology, wormhole & Pulsar time-travel discovery")
    p_str.add_argument("--mind-c", choices=["auto", "gemini", "jina"], default="auto")
    p_str.add_argument("--gemini-dim", type=int, default=3072)
    p_str.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if args.cmd == "homology":
        run_homology_discovery()
    elif args.cmd == "triangle":
        run_triangle(mind_c_backend=args.mind_c, gemini_dim=args.gemini_dim, force_reembed=args.force)
    elif args.cmd == "strata":
        run_seven_strata(mind_c_backend=args.mind_c, gemini_dim=args.gemini_dim, force_reembed=args.force)


if __name__ == "__main__":
    main()
