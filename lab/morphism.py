#!/usr/bin/env python3
"""Breaking the Hourglass: Learning a Direct Linear Morphism W: R^384 -> R^768
between two independently trained neural embedding manifolds:
  - Mind A: BAAI/bge-small-en-v1.5 (33M params, R^384, stored in pgvector)
  - Mind B: text-embedding-nomic-embed-text-v1.5 (137M params, R^768, via LM Studio)

Tests whether a raw vector from Mind A can be translated directly into Mind B's
private coordinate space via matrix multiplication (y_hat = x W) with ZERO English
tokens passed across the bridge.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import sys

import httpx
import numpy as np

LAB_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from embeddings import LocalEmbedder

DEFAULT_DB = os.environ.get("DATABASE_URL", "postgresql://localhost:5432/danutek")
DEFAULT_LM_URL = os.environ.get("LM_STUDIO_URL", "http://localhost:1234/v1")
DEFAULT_NOMIC_MODEL = "text-embedding-nomic-embed-text-v1.5"


def l2_norm_rows(M: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(M, axis=1, keepdims=True)
    return M / np.maximum(norms, 1e-12)


def fetch_bge_from_pgvector(db_url: str) -> tuple[list[dict], np.ndarray]:
    import psycopg

    with psycopg.connect(db_url, autocommit=True) as conn:
        rows = conn.execute(
            """
            SELECT id, chapter_num, chapter_title, section_heading, content, embedding::text
            FROM public.chunks
            ORDER BY id ASC;
            """
        ).fetchall()
    if not rows:
        raise SystemExit("No chunks found in public.chunks. Run `python3 lab/ingest.py` first.")

    meta = []
    vecs = []
    for cid, ch, title, sec, content, emb_raw in rows:
        meta.append(
            {
                "id": cid,
                "chapter_num": ch,
                "chapter_title": title,
                "section_heading": sec,
                "content": content,
            }
        )
        vecs.append([float(x) for x in emb_raw.strip("[]").split(",")])
    return meta, l2_norm_rows(np.array(vecs, dtype=np.float64))


def embed_with_nomic(base_url: str, model: str, texts: list[str], batch_size: int = 32) -> tuple[np.ndarray, str]:
    prefixed = [f"search_document: {t}" for t in texts]
    # Try LM Studio first; automatically fall back to local fastembed Nomic v1.5 if LM Studio is closed
    try:
        all_vecs = []
        with httpx.Client(timeout=180.0) as client:
            for i in range(0, len(prefixed), batch_size):
                batch = prefixed[i : i + batch_size]
                resp = client.post(
                    f"{base_url.rstrip('/')}/embeddings",
                    json={"model": model, "input": batch},
                )
                resp.raise_for_status()
                data = resp.json()["data"]
                data.sort(key=lambda item: item["index"])
                all_vecs.extend(item["embedding"] for item in data)
        return l2_norm_rows(np.array(all_vecs, dtype=np.float64)), f"LM Studio ({model})"
    except (httpx.ConnectError, httpx.TimeoutException):
        from fastembed import TextEmbedding  # type: ignore

        fe_model = "nomic-ai/nomic-embed-text-v1.5"
        print(f"   LM Studio not reachable at {base_url}; falling back to local fastembed ({fe_model})...")
        te = TextEmbedding(model_name=fe_model)
        vecs = [v.tolist() for v in te.embed(prefixed, batch_size=16)]
        return l2_norm_rows(np.array(vecs, dtype=np.float64)), f"fastembed ({fe_model})"


def linear_cka(X: np.ndarray, Y: np.ndarray) -> float:
    """Centered Kernel Alignment (Kornblith et al. 2019) measuring geometric homology."""
    Xc = X - X.mean(axis=0, keepdims=True)
    Yc = Y - Y.mean(axis=0, keepdims=True)
    hsic_xy = np.linalg.norm(Xc.T @ Yc, ord="fro") ** 2
    hsic_xx = np.linalg.norm(Xc.T @ Xc, ord="fro")
    hsic_yy = np.linalg.norm(Yc.T @ Yc, ord="fro")
    return float(hsic_xy / (hsic_xx * hsic_yy + 1e-12))


def fit_affine_morphism(
    X_train: np.ndarray, Y_train: np.ndarray, lam: float = 0.05
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Centered Affine Ridge Morphism: y_hat = mu_Y + (x - mu_X) @ W.

    Centering removes the shared narrow-cone anisotropy of the corpus so W learns
    the fine-grained relative geometry rather than collapsing toward the corpus mean.
    """
    mu_x = X_train.mean(axis=0, keepdims=True)
    mu_y = Y_train.mean(axis=0, keepdims=True)
    Xc = X_train - mu_x
    Yc = Y_train - mu_y
    d1 = Xc.shape[1]
    A = Xc.T @ Xc + lam * np.eye(d1, dtype=np.float64)
    B = Xc.T @ Yc
    W = np.linalg.solve(A, B)
    return mu_x, mu_y, W


def apply_affine_morphism(
    X: np.ndarray, mu_x: np.ndarray, mu_y: np.ndarray, W: np.ndarray
) -> np.ndarray:
    return l2_norm_rows(mu_y + (X - mu_x) @ W)


def evaluate_bridge(
    bridge: tuple[np.ndarray, np.ndarray, np.ndarray],
    X_test: np.ndarray,
    Y_all: np.ndarray,
    test_indices: np.ndarray,
) -> dict:
    mu_x, mu_y, W = bridge
    Y_hat = apply_affine_morphism(X_test, mu_x, mu_y, W)
    # Center both manifolds when scoring fine-grained retrieval inside the tight monograph cone
    Y_hat_c = l2_norm_rows(Y_hat - mu_y)
    Y_all_c = l2_norm_rows(Y_all - mu_y)
    sims = Y_hat_c @ Y_all_c.T

    ranks = []
    true_sims = []
    random_sims = []
    for row_i, true_idx in enumerate(test_indices):
        row = sims[row_i]
        true_sim = float(row[true_idx])
        rank = int(np.sum(row > true_sim)) + 1
        ranks.append(rank)
        true_sims.append(true_sim)
        mask = np.ones(len(row), dtype=bool)
        mask[true_idx] = False
        random_sims.append(float(np.mean(row[mask])))

    ranks_arr = np.array(ranks)
    return {
        "n_test": len(ranks),
        "n_candidates": Y_all.shape[0],
        "top1": float(np.mean(ranks_arr == 1)),
        "top3": float(np.mean(ranks_arr <= 3)),
        "top5": float(np.mean(ranks_arr <= 5)),
        "top10": float(np.mean(ranks_arr <= 10)),
        "mrr": float(np.mean(1.0 / ranks_arr)),
        "median_rank": float(np.median(ranks_arr)),
        "mean_rank": float(np.mean(ranks_arr)),
        "mean_true_sim": float(np.mean(true_sims)),
        "mean_other_sim": float(np.mean(random_sims)),
        "ranks": ranks,
        "true_sims": true_sims,
    }


def evaluate_shuffled_null(
    X: np.ndarray,
    Y: np.ndarray,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    lam: float = 0.05,
    n_trials: int = 25,
    seed: int = 123,
) -> dict:
    """Permutation null baseline: shuffle training pairs (X_train, Y_perm) and test on real held-out chunks."""
    rng = np.random.default_rng(seed)
    top1s, top5s, mrrs = [], [], []
    for _ in range(n_trials):
        perm_train = rng.permutation(train_idx)
        bridge = fit_affine_morphism(X[train_idx], Y[perm_train], lam=lam)
        res = evaluate_bridge(bridge, X[test_idx], Y, test_idx)
        top1s.append(res["top1"])
        top5s.append(res["top5"])
        mrrs.append(res["mrr"])
    return {
        "top1_mean": float(np.mean(top1s)),
        "top1_std": float(np.std(top1s)),
        "top5_mean": float(np.mean(top5s)),
        "top5_std": float(np.std(top5s)),
        "mrr_mean": float(np.mean(mrrs)),
        "mrr_std": float(np.std(mrrs)),
    }


def multi_seed_split_eval(
    X: np.ndarray, Y: np.ndarray, n_train: int = 90, lam: float = 0.05, n_seeds: int = 20
) -> dict:
    """Evaluate forward & reverse bridges across many random 90/31 splits for mean ± std error bars."""
    fwd_top1, fwd_top3, fwd_top5, fwd_mrr = [], [], [], []
    rev_top1, rev_top3, rev_top5, rev_mrr = [], [], [], []
    for s in range(n_seeds):
        rng = np.random.default_rng(1000 + s)
        perm = rng.permutation(X.shape[0])
        tr, te = perm[:n_train], perm[n_train:]
        rf = evaluate_bridge(fit_affine_morphism(X[tr], Y[tr], lam=lam), X[te], Y, te)
        rr = evaluate_bridge(fit_affine_morphism(Y[tr], X[tr], lam=lam), Y[te], X, te)
        fwd_top1.append(rf["top1"]); fwd_top3.append(rf["top3"]); fwd_top5.append(rf["top5"]); fwd_mrr.append(rf["mrr"])
        rev_top1.append(rr["top1"]); rev_top3.append(rr["top3"]); rev_top5.append(rr["top5"]); rev_mrr.append(rr["mrr"])
    return {
        "n_seeds": n_seeds,
        "fwd": {
            "top1": (float(np.mean(fwd_top1)), float(np.std(fwd_top1))),
            "top3": (float(np.mean(fwd_top3)), float(np.std(fwd_top3))),
            "top5": (float(np.mean(fwd_top5)), float(np.std(fwd_top5))),
            "mrr": (float(np.mean(fwd_mrr)), float(np.std(fwd_mrr))),
        },
        "rev": {
            "top1": (float(np.mean(rev_top1)), float(np.std(rev_top1))),
            "top3": (float(np.mean(rev_top3)), float(np.std(rev_top3))),
            "top5": (float(np.mean(rev_top5)), float(np.std(rev_top5))),
            "mrr": (float(np.mean(rev_mrr)), float(np.std(rev_mrr))),
        },
    }


def leave_one_chapter_out_cv(meta: list[dict], X: np.ndarray, Y: np.ndarray, lam: float = 0.05) -> dict:
    """Full Leave-One-Chapter-Out cross-validation across every chapter in the database."""
    chapters = sorted({m["chapter_num"] for m in meta})
    per_chapter = []
    all_ranks = []
    for ch in chapters:
        mask = np.array([m["chapter_num"] == ch for m in meta])
        te = np.where(mask)[0]
        tr = np.where(~mask)[0]
        if len(te) == 0:
            continue
        res = evaluate_bridge(fit_affine_morphism(X[tr], Y[tr], lam=lam), X[te], Y, te)
        per_chapter.append({"chapter": ch, **res})
        all_ranks.extend(res["ranks"])
    ranks_arr = np.array(all_ranks)
    return {
        "per_chapter": per_chapter,
        "macro_top1": (float(np.mean([c["top1"] for c in per_chapter])), float(np.std([c["top1"] for c in per_chapter]))),
        "macro_top3": (float(np.mean([c["top3"] for c in per_chapter])), float(np.std([c["top3"] for c in per_chapter]))),
        "macro_top5": (float(np.mean([c["top5"] for c in per_chapter])), float(np.std([c["top5"] for c in per_chapter]))),
        "macro_mrr": (float(np.mean([c["mrr"] for c in per_chapter])), float(np.std([c["mrr"] for c in per_chapter]))),
        "micro_top1": float(np.mean(ranks_arr == 1)),
        "micro_top3": float(np.mean(ranks_arr <= 3)),
        "micro_top5": float(np.mean(ranks_arr <= 5)),
        "micro_mrr": float(np.mean(1.0 / ranks_arr)),
        "micro_median_rank": float(np.median(ranks_arr)),
        "n_total": len(all_ranks),
    }


def render_morphism_svg(
    S_a: np.ndarray,
    S_b: np.ndarray,
    pearson_r: float,
    cka: float,
    res_split: dict,
    res_ooc: dict,
    ooc_chapter: str,
    out_path: pathlib.Path,
) -> None:
    W, H = 1220, 560

    # Sample pairwise similarities (upper triangle) for scatter plot
    iu = np.triu_indices(S_a.shape[0], k=1)
    xa = S_a[iu]
    yb = S_b[iu]
    rng = np.random.default_rng(42)
    idx = rng.choice(len(xa), size=min(1400, len(xa)), replace=False)
    xa_s, yb_s = xa[idx], yb[idx]

    # Left panel: scatter plot of pairwise geometry homology (S_A vs S_B)
    lx0, ly0, lw, lh = 75, 110, 490, 360
    min_a, max_a = float(xa.min()), float(xa.max())
    min_b, max_b = float(yb.min()), float(yb.max())

    dots = []
    for a_v, b_v in zip(xa_s, yb_s):
        px = lx0 + (a_v - min_a) / (max_a - min_a + 1e-9) * lw
        py = ly0 + lh - (b_v - min_b) / (max_b - min_b + 1e-9) * lh
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.2" fill="#38bdf8" fill-opacity="0.34"/>')

    # Linear regression fit line
    slope, intercept = np.polyfit(xa, yb, 1)
    y_fit_0 = slope * min_a + intercept
    y_fit_1 = slope * max_a + intercept
    fx0, fy0 = lx0, ly0 + lh - (y_fit_0 - min_b) / (max_b - min_b + 1e-9) * lh
    fx1, fy1 = lx0 + lw, ly0 + lh - (y_fit_1 - min_b) / (max_b - min_b + 1e-9) * lh

    # Right panel: Zero-word translation accuracy bars (Random vs Held-Out Split vs Held-Out Unseen Chapter)
    rx0, ry0, rw, rh = 655, 110, 515, 360
    metrics = [
        ("Top-1 Exact Match\n(1 of 121)", 1.0 / 121.0, res_split["top1"], res_ooc["top1"]),
        ("Top-3 Match", 3.0 / 121.0, res_split["top3"], res_ooc["top3"]),
        ("Top-5 Match", 5.0 / 121.0, res_split["top5"], res_ooc["top5"]),
        ("Top-10 Match", 10.0 / 121.0, res_split["top10"], res_ooc["top10"]),
    ]

    bars = []
    group_w = rw / len(metrics)
    bar_w = 28
    for g_i, (label, v_rand, v_split, v_ooc) in enumerate(metrics):
        gx = rx0 + g_i * group_w + 22
        for b_i, (val, col) in enumerate([(v_rand, "#475569"), (v_split, "#34d399"), (v_ooc, "#fbbf24")]):
            bh = val * (rh - 55)
            bx = gx + b_i * (bar_w + 5)
            by = ry0 + rh - 35 - bh
            bars.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{max(2.0, bh):.1f}" rx="4" fill="{col}" fill-opacity="0.88"/>')
            bars.append(
                f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="{col}" font-size="10.5" font-weight="600">{val * 100:.0f}%</text>'
            )
        lbl_lines = label.split("\n")
        for li, line in enumerate(lbl_lines):
            bars.append(
                f'<text x="{gx + 46:.1f}" y="{ry0 + rh - 14 + li * 13:.1f}" text-anchor="middle" fill="#c9d1d9" font-size="11">{line}</text>'
            )

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;">
  <rect width="{W}" height="{H}" fill="#0d1117"/>
  <rect x="20" y="20" width="{W - 40}" height="{H - 40}" rx="14" fill="#161b22" stroke="#30363d"/>

  <text x="48" y="54" fill="#f0f6fc" font-size="21" font-weight="700">Breaking the Hourglass: Direct Morphism W: R³⁸⁴ → R⁷⁶⁸ Between Two Independent Minds</text>
  <text x="48" y="76" fill="#8b949e" font-size="12.5">Mind A: BAAI/bge-small-en-v1.5 (33M, 384d)  ↔  Mind B: nomic-embed-text-v1.5 (137M, 768d) · Zero English tokens passed across W</text>

  <!-- Left panel: Pairwise geometry homology -->
  <rect x="{lx0 - 15}" y="{ly0 - 12}" width="{lw + 30}" height="{lh + 46}" rx="10" fill="#0d1117" stroke="#21262d"/>
  <text x="{lx0}" y="{ly0 + 10}" fill="#f0f6fc" font-size="13.5" font-weight="700">1. Shared Mountain Range (7,260 Passage Pairs)</text>
  <text x="{lx0}" y="{ly0 + 27}" fill="#7dd3fc" font-size="11.5">Pairwise cosine correlation r = {pearson_r:.3f}  ·  Linear CKA = {cka:.3f}</text>
  {''.join(dots)}
  <line x1="{fx0:.1f}" y1="{fy0:.1f}" x2="{fx1:.1f}" y2="{fy1:.1f}" stroke="#fb7185" stroke-width="2.2" stroke-dasharray="6,4"/>
  <text x="{lx0 + lw / 2:.1f}" y="{ly0 + lh + 24}" text-anchor="middle" fill="#8b949e" font-size="11">Pairwise Cosine Similarity in Mind A (bge-small, R³⁸⁴)</text>
  <text x="{lx0 - 30}" y="{ly0 + lh / 2:.1f}" text-anchor="middle" fill="#8b949e" font-size="11" transform="rotate(-90 {lx0 - 30} {ly0 + lh / 2:.1f})">Mind B (nomic, R⁷⁶⁸)</text>

  <!-- Right panel: Zero-word bridge accuracy -->
  <rect x="{rx0 - 15}" y="{ry0 - 12}" width="{rw + 30}" height="{lh + 46}" rx="10" fill="#0d1117" stroke="#21262d"/>
  <text x="{rx0}" y="{ry0 + 10}" fill="#f0f6fc" font-size="13.5" font-weight="700">2. Zero-Word Translation Retrieval Accuracy (Out of 121 Chunks)</text>
  <g transform="translate({rx0}, {ry0 + 28})">
    <rect x="0" y="-9" width="11" height="11" rx="2" fill="#475569"/>
    <text x="16" y="0" fill="#8b949e" font-size="11">Random chance</text>
    <rect x="118" y="-9" width="11" height="11" rx="2" fill="#34d399"/>
    <text x="134" y="0" fill="#34d399" font-size="11">20-Seed 90/31 Split (MRR={res_split['mrr']:.2f})</text>
    <rect x="330" y="-9" width="11" height="11" rx="2" fill="#fbbf24"/>
    <text x="346" y="0" fill="#fbbf24" font-size="11">LOCO All Chapters (MRR={res_ooc['mrr']:.2f})</text>
  </g>
  {''.join(bars)}

  <text x="{W / 2:.1f}" y="{H - 30}" text-anchor="middle" fill="#8b949e" font-size="12" font-style="italic">
    Two separately trained neural geometries map the same underlying reality—allowing direct vector-to-vector communication across a single linear matrix W.
  </text>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote bridge visualization -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Break the hourglass via direct linear morphism W: R^384 -> R^768.")
    parser.add_argument("--db", default=DEFAULT_DB)
    parser.add_argument("--url", default=DEFAULT_LM_URL)
    parser.add_argument("--nomic-model", default=DEFAULT_NOMIC_MODEL)
    parser.add_argument("--lam", type=float, default=0.05, help="Ridge regularization lambda on centered geometry (default: 0.05)")
    parser.add_argument("--holdout-chapter", default="10", help="Entire chapter held out for out-of-chapter generalization test")
    parser.add_argument("--svg-out", default=str(LAB_DIR / "morphism_bridge.svg"))
    args = parser.parse_args()

    print("1. Loading Mind A (bge-small-en-v1.5, R^384) from pgvector...")
    meta, X = fetch_bge_from_pgvector(args.db)
    texts = [f"{m['chapter_title']} — {m['section_heading']}\n\n{m['content']}" for m in meta]
    print(f"   Loaded {X.shape[0]} vectors of shape {X.shape}.")

    print(f"2. Embedding the same {len(texts)} chunks in Mind B ({args.nomic_model}, R^768)...")
    Y, nomic_source = embed_with_nomic(args.url, args.nomic_model, texts)
    print(f"   Received {Y.shape[0]} vectors of shape {Y.shape} via {nomic_source}.")

    # --- TEST 1: Geometric Homology BEFORE any learned bridge ---
    S_a = X @ X.T
    S_b = Y @ Y.T
    iu = np.triu_indices(X.shape[0], k=1)
    pearson_r = float(np.corrcoef(S_a[iu], S_b[iu])[0, 1])
    cka = linear_cka(X, Y)

    print("\n" + "=" * 82)
    print("TEST 1: REPRESENTATIONAL HOMOLOGY (BEFORE ANY BRIDGE IS LEARNED)")
    print("=" * 82)
    print(f"  Pairwise cosine similarity correlation across {len(iu[0]):,} pairs:  r   = {pearson_r:.4f}")
    print(f"  Linear Centered Kernel Alignment (CKA):                               CKA = {cka:.4f}")

    # --- TEST 2A: Multi-Seed Random Splits + Shuffled-Pairing Null Baseline ---
    rng = np.random.default_rng(42)
    perm = rng.permutation(len(meta))
    train_idx = perm[:90]
    test_idx = perm[90:]

    bridge_fwd = fit_affine_morphism(X[train_idx], Y[train_idx], lam=args.lam)
    res_split = evaluate_bridge(bridge_fwd, X[test_idx], Y, test_idx)

    ms = multi_seed_split_eval(X, Y, n_train=90, lam=args.lam, n_seeds=20)
    null_res = evaluate_shuffled_null(X, Y, train_idx, test_idx, lam=args.lam, n_trials=25)

    print("\n" + "=" * 82)
    print(f"TEST 2A: ZERO-WORD TEST-TIME TRANSLATION — 20 RANDOM 90/31 SPLITS (lambda={args.lam})")
    print("Note: n_train=90 < d=384 (underdetermined regime; Ridge regularization carries major weight)")
    print("=" * 82)
    f = ms["fwd"]
    r = ms["rev"]
    print(f"  Forward  W: bge (R^384) -> nomic (R^768) [20 seeds, out of {len(meta)} candidates; random Top-1 = {100/len(meta):.1f}%]")
    print(f"    Top-1: {f['top1'][0]*100:5.1f}% ± {f['top1'][1]*100:4.1f}%  |  Top-3: {f['top3'][0]*100:5.1f}% ± {f['top3'][1]*100:4.1f}%  |  Top-5: {f['top5'][0]*100:5.1f}% ± {f['top5'][1]*100:4.1f}%  |  MRR: {f['mrr'][0]:.3f} ± {f['mrr'][1]:.3f}")
    print(f"  Reverse W': nomic (R^768) -> bge (R^384) [20 seeds]")
    print(f"    Top-1: {r['top1'][0]*100:5.1f}% ± {r['top1'][1]*100:4.1f}%  |  Top-3: {r['top3'][0]*100:5.1f}% ± {r['top3'][1]*100:4.1f}%  |  Top-5: {r['top5'][0]*100:5.1f}% ± {r['top5'][1]*100:4.1f}%  |  MRR: {r['mrr'][0]:.3f} ± {r['mrr'][1]:.3f}")
    print(f"  Shuffled-Pairing Null Baseline (25 trials, real test chunks, permuted Rosetta pairs):")
    print(f"    Top-1: {null_res['top1_mean']*100:5.1f}% ± {null_res['top1_std']*100:4.1f}%  |  Top-5: {null_res['top5_mean']*100:5.1f}% ± {null_res['top5_std']*100:4.1f}%  |  MRR: {null_res['mrr_mean']:.3f} ± {null_res['mrr_std']:.3f}")

    # --- TEST 2B: Full Leave-One-Chapter-Out Cross-Validation (ALL Chapters!) ---
    loco = leave_one_chapter_out_cv(meta, X, Y, lam=args.lam)
    ooc_entry = next((c for c in loco["per_chapter"] if c["chapter"] == args.holdout_chapter), loco["per_chapter"][0])

    print("\n" + "=" * 82)
    print(f"TEST 2B: FULL LEAVE-ONE-CHAPTER-OUT CROSS-VALIDATION ({len(loco['per_chapter'])} CHAPTERS, {loco['n_total']} CHUNKS)")
    print("=" * 82)
    print(f"  Micro-average across all {loco['n_total']} held-out chunks:")
    print(f"    Top-1: {loco['micro_top1']*100:5.1f}%  |  Top-3: {loco['micro_top3']*100:5.1f}%  |  Top-5: {loco['micro_top5']*100:5.1f}%  |  MRR: {loco['micro_mrr']:.3f}  |  Median Rank: {loco['micro_median_rank']:.1f}")
    print(f"  Macro-average across {len(loco['per_chapter'])} chapters (mean ± std):")
    print(f"    Top-1: {loco['macro_top1'][0]*100:5.1f}% ± {loco['macro_top1'][1]*100:4.1f}%  |  Top-3: {loco['macro_top3'][0]*100:5.1f}% ± {loco['macro_top3'][1]*100:4.1f}%  |  Top-5: {loco['macro_top5'][0]*100:5.1f}% ± {loco['macro_top5'][1]*100:4.1f}%  |  MRR: {loco['macro_mrr'][0]:.3f} ± {loco['macro_mrr'][1]:.3f}")
    print("\n  Per-chapter held-out breakdown:")
    for c in loco["per_chapter"]:
        print(f"    Ch {c['chapter']:>8} (n={c['n_test']:2d}): Top-1={c['top1']*100:5.1f}%  Top-3={c['top3']*100:5.1f}%  Top-5={c['top5']*100:5.1f}%  MRR={c['mrr']:.3f}  MedRank={c['median_rank']:.1f}")

    # Pass LOCO micro-summary into SVG right panel alongside 20-seed split average
    res_split_avg = {
        "top1": f["top1"][0],
        "top3": f["top3"][0],
        "top5": f["top5"][0],
        "top10": res_split["top10"],
        "mrr": f["mrr"][0],
    }
    res_loco_avg = {
        "top1": loco["micro_top1"],
        "top3": loco["micro_top3"],
        "top5": loco["micro_top5"],
        "top10": float(np.mean([r <= 10 for c in loco["per_chapter"] for r in c["ranks"]])),
        "mrr": loco["micro_mrr"],
    }

    # --- TEST 3: Zero-Word Cross-Mind Search! ---
    mu_x_f, mu_y_f, W_full = fit_affine_morphism(X, Y, lam=args.lam)
    Y_centered = l2_norm_rows(Y - mu_y_f)
    bge_embedder = LocalEmbedder(backend="fastembed")

    queries = [
        "mistaking the map for the cosmos",
        "granite dust and bruised hands of Norwegian stonemasons",
        "thin hyperplane walls of prohibition around steep basins of desire",
    ]
    print("\n" + "=" * 82)
    print("TEST 3: ZERO-WORD CROSS-MIND QUERYING (Encoded ONLY in bge R^384 -> Searched in nomic R^768)")
    print("=" * 82)
    for q in queries:
        q_a = np.array(bge_embedder.embed_query(q), dtype=np.float64)[None, :]
        q_b_hat = apply_affine_morphism(q_a, mu_x_f, mu_y_f, W_full)
        q_b_c = l2_norm_rows(q_b_hat - mu_y_f)[0]
        scores = Y_centered @ q_b_c
        top3 = np.argsort(scores)[::-1][:3]
        print(f"\n  Query (seen ONLY by Mind A): {q!r}")
        for r_i, idx_m in enumerate(top3, 1):
            print(f"    {r_i}. [Ch {meta[idx_m]['chapter_num']:>8}] centered_cos={scores[idx_m]:.4f} — {meta[idx_m]['section_heading']}")

    print()
    render_morphism_svg(S_a, S_b, pearson_r, cka, res_split_avg, res_loco_avg, "ALL (LOCO)", pathlib.Path(args.svg_out))


if __name__ == "__main__":
    main()
