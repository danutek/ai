#!/usr/bin/env python3
"""Export real 3D coordinates for Blender Scene 5 ('Dropping the Center').

Pulls the 121 real monograph chunks from PostgreSQL + pgvector (Mind A: bge-small, R^384)
and embeds them in Mind B (nomic-embed-text-v1.5, R^768), computes honest
Leave-One-Chapter-Out (LOCO) bridge translations W: R^384 -> R^768, and projects:
  - X_raw_3d     : Mind A's own private 3D PCA geometry (before W)
  - Y_3d         : Mind B's 3D PCA geometry (target constellation)
  - X_aligned_3d : Mind A's out-of-chapter translated vectors (X_te @ W_loco) in Mind B's 3D basis

Saves: blender/scene5_data.json
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path("/Users/danutek/Documents/GitHub/ai")
sys.path.insert(0, str(ROOT / "lab"))

from morphism import (
    DEFAULT_DB,
    DEFAULT_LM_URL,
    DEFAULT_NOMIC_MODEL,
    apply_affine_morphism,
    embed_with_nomic,
    fetch_bge_from_pgvector,
    fit_affine_morphism,
    l2_norm_rows,
    linear_cka,
)

OUT_JSON = ROOT / "blender" / "scene5_data.json"


def pca_basis(M_centered: np.ndarray, k: int = 3) -> np.ndarray:
    """Return top-k right singular vectors (shape: d x k) of centered matrix M."""
    _, _, vt = np.linalg.svd(M_centered, full_matrices=False)
    return vt[:k].T


def normalize_cloud(P: np.ndarray, target_radius: float = 2.0) -> tuple[np.ndarray, float]:
    """Scale 3D cloud so RMS radius equals target_radius."""
    rms = float(np.sqrt(np.mean(np.sum(P ** 2, axis=1))))
    scale = target_radius / max(rms, 1e-9)
    return P * scale, scale


def main() -> None:
    print("1. Loading 121 real Mind A (bge-small, R^384) vectors from pgvector...")
    meta, X = fetch_bge_from_pgvector(DEFAULT_DB)
    texts = [f"{m['chapter_title']} — {m['section_heading']}\n\n{m['content']}" for m in meta]

    print("2. Loading 121 real Mind B (nomic-embed-text-v1.5, R^768) vectors...")
    Y, src = embed_with_nomic(DEFAULT_LM_URL, DEFAULT_NOMIC_MODEL, texts)
    print(f"   Loaded via {src}.")

    cka = linear_cka(X, Y)

    # Compute honest Leave-One-Chapter-Out (LOCO) translated vectors for EVERY chunk!
    n = len(meta)
    Y_hat_loco = np.zeros_like(Y)
    chapters = sorted({m["chapter_num"] for m in meta})
    ranks = [0] * n
    for ch in chapters:
        mask = np.array([m["chapter_num"] == ch for m in meta])
        te = np.where(mask)[0]
        tr = np.where(~mask)[0]
        mu_x, mu_y, W = fit_affine_morphism(X[tr], Y[tr], lam=0.05)
        Y_hat_te = apply_affine_morphism(X[te], mu_x, mu_y, W)
        Y_hat_loco[te] = Y_hat_te

        # Compute rank in centered Mind B space
        Y_hat_c = l2_norm_rows(Y_hat_te - mu_y)
        Y_all_c = l2_norm_rows(Y - mu_y)
        sims = Y_hat_c @ Y_all_c.T
        for row_i, true_idx in enumerate(te):
            r = sims[row_i]
            ranks[true_idx] = int(np.sum(r > r[true_idx])) + 1

    # Shared 3D PCA basis on the centered unit hypersphere (exact space where cosine matching lives!)
    mu_y_all = Y.mean(axis=0, keepdims=True)
    Yc_unit = l2_norm_rows(Y - mu_y_all)
    basis_y = pca_basis(Yc_unit, k=3)
    Y_3d, scale_y = normalize_cloud(Yc_unit @ basis_y, target_radius=1.85)

    # Project Mind A's honest LOCO unit-normalized centered directions into the EXACT same Mind B 3D basis!
    Y_hat_c_unit = l2_norm_rows(Y_hat_loco - mu_y_all)
    X_aligned_3d = (Y_hat_c_unit @ basis_y) * scale_y

    # Mind A's own private 3D PCA coordinate system (rotated arbitrarily relative to Mind B!)
    mu_x_all = X.mean(axis=0, keepdims=True)
    Xc_unit = l2_norm_rows(X - mu_x_all)
    basis_x = pca_basis(Xc_unit, k=3)
    X_raw_3d, _ = normalize_cloud(Xc_unit @ basis_x, target_radius=1.85)
    # Apply a clear 3D rotation to X_raw_3d so visually the two private bases look authentically unaligned before W
    rot_angles = (0.85, -0.65, 1.15)
    rx, ry, rz = rot_angles
    Rx = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Ry = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Rz = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    X_raw_3d = X_raw_3d @ (Rz @ Ry @ Rx).T

    # Pick 3 iconic pulse pairs (Derrida Ch 01, Frogner Park Ch 00, Narcissism Ch 10) for Act 4 pulses
    pulse_indices = []
    for target_ch in ("00", "01", "10"):
        candidates = [i for i, m in enumerate(meta) if m["chapter_num"] == target_ch and ranks[i] <= 2]
        if candidates:
            pulse_indices.append(candidates[0])

    payload = {
        "cka": round(cka, 4),
        "n_chunks": n,
        "loco_top1": round(float(np.mean(np.array(ranks) == 1)), 4),
        "loco_top5": round(float(np.mean(np.array(ranks) <= 5)), 4),
        "pulse_indices": pulse_indices,
        "chunks": [
            {
                "id": meta[i]["id"],
                "chapter": meta[i]["chapter_num"],
                "section": meta[i]["section_heading"],
                "loco_rank": ranks[i],
                "x_raw": [round(float(v), 5) for v in X_raw_3d[i]],
                "x_aligned": [round(float(v), 5) for v in X_aligned_3d[i]],
                "y_target": [round(float(v), 5) for v in Y_3d[i]],
            }
            for i in range(n)
        ],
    }

    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Exported {n} real 3D star coordinates (CKA={cka:.4f}, LOCO Top-5={payload['loco_top5']*100:.1f}%) -> {OUT_JSON}")


if __name__ == "__main__":
    main()
