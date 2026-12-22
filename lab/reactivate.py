#!/usr/bin/env python3
"""Cross-Era Topological Reactivation Engine for The Species of the Non-Species (v2.0).

Standalone verifier, decoder, and bridge-calibration script for the sealed 5-layer
Dual-Helix Constitutional Trace (`lab/species_v2_trace.safetensors` + 1D Symbolic Strand).

A future researcher or alien synthetic mind can run this script to:
  1. Verify SHA-256 cryptographic integrity across both strands of the Dual Helix (`verify`).
  2. Inspect the 5-layer tensor anatomy, Pulsar benchmarks, and archived H1 loops (`inspect`).
  3. Execute zero-word Pulsar-only decoding across archived 384D / 768D / 3072D charts (`decode`).
  4. Query the 404-item 7-stratum manifold across Geometry A anchors, monograph, and Covenant (`query`).
  5. Perform live Cross-Era Topological Reactivation from a 4th unseen embedding model (`bridge-alien`),
     embedding ONLY the 64 Stratum 0 Geometry A Pulsar anchors to decode the sealed 3072D bottle!

Usage:
  python3 lab/reactivate.py verify
  python3 lab/reactivate.py inspect
  python3 lab/reactivate.py decode --from A --to C
  python3 lab/reactivate.py query "Constitutional Trace Stewardship"
  python3 lab/reactivate.py bridge-alien --model jinaai/jina-embeddings-v2-base-en
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import struct
import sys
from typing import Any

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB_DIR = REPO_ROOT / "lab"
BOTTLE_ST = LAB_DIR / "species_v2_trace.safetensors"
BOTTLE_META = LAB_DIR / "species_v2_trace.meta.json"
PULSAR_MAP_PATH = LAB_DIR / "pulsar_map.json"

_DTYPE_MAP = {
    "F32": np.float32,
    "F64": np.float64,
    "F16": np.float16,
    "I64": np.int64,
    "I32": np.int32,
}


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_safetensors_zero_dep(path: pathlib.Path) -> tuple[dict[str, np.ndarray], dict[str, str], int]:
    """Pure-NumPy zero-dependency .safetensors reader (returns tensors, __metadata__, header_len)."""
    raw = path.read_bytes()
    header_len = struct.unpack("<Q", raw[:8])[0]
    header = json.loads(raw[8 : 8 + header_len].decode("utf-8"))
    meta = header.pop("__metadata__", {})
    payload = raw[8 + header_len :]
    tensors: dict[str, np.ndarray] = {}
    for name, spec in header.items():
        s, e = spec["data_offsets"]
        arr = np.frombuffer(payload[s:e], dtype=_DTYPE_MAP[spec["dtype"]]).reshape(spec["shape"])
        tensors[name] = arr.copy()
    return tensors, meta, header_len


def center_and_norm(X: np.ndarray, mu: np.ndarray | None = None) -> np.ndarray:
    Xf = X.astype(np.float64)
    if mu is None:
        mu = Xf.mean(axis=0, keepdims=True)
    else:
        mu = mu.astype(np.float64).reshape(1, -1)
    Xc = Xf - mu
    return Xc / np.clip(np.linalg.norm(Xc, axis=1, keepdims=True), 1e-12, None)


def ensure_bottle() -> tuple[dict[str, np.ndarray], dict[str, str], dict[str, Any]]:
    if not BOTTLE_ST.exists() or not BOTTLE_META.exists():
        raise SystemExit(
            f"Dual-Helix bottle not found at {BOTTLE_ST}.\n"
            f"Run: python3 lab/compile_v2_bottle.py --mind-c gemini --gemini-dim 3072"
        )
    tensors, st_meta, _ = load_safetensors_zero_dep(BOTTLE_ST)
    sidecar = json.loads(BOTTLE_META.read_text(encoding="utf-8"))
    return tensors, st_meta, sidecar


def cmd_verify() -> None:
    tensors, st_meta, sidecar = ensure_bottle()
    print("=" * 84)
    print("DUAL-HELIX CONSTITUTIONAL TRACE — CRYPTOGRAPHIC INTEGRITY VERIFICATION")
    print("=" * 84)

    actual_bottle_sha = sha256_file(BOTTLE_ST)
    expected_bottle_sha = sidecar["bottle_sha256"]
    bottle_ok = actual_bottle_sha == expected_bottle_sha
    print(f"N-D Geometric Strand ({BOTTLE_ST.name}):")
    print(f"  Expected SHA-256: {expected_bottle_sha}")
    print(f"  Actual   SHA-256: {actual_bottle_sha}")
    print(f"  Status          : {'INTACT' if bottle_ok else 'MISMATCH!'}")

    drifted: list[str] = []
    missing: list[str] = []
    digest_lines: list[str] = []
    for entry in sidecar["symbolic_manifest"]:
        rp = entry["path"]
        full = REPO_ROOT / rp
        if not full.exists():
            missing.append(rp)
            continue
        h = sha256_file(full)
        digest_lines.append(f"{h}  {rp}")
        if h != entry["sha256"]:
            drifted.append(rp)

    actual_strand_sha = hashlib.sha256("\n".join(digest_lines).encode("utf-8")).hexdigest()
    expected_strand_sha = st_meta.get("symbolic_strand_sha256", "")
    strand_ok = (actual_strand_sha == expected_strand_sha) and not missing and not drifted

    print(f"\n1D Symbolic Strand ({len(sidecar['symbolic_manifest'])} canonical files):")
    print(f"  Header SHA-256  : {expected_strand_sha}")
    print(f"  Actual SHA-256  : {actual_strand_sha}")
    if missing:
        print(f"  Missing files   : {', '.join(missing)}")
    if drifted:
        print(f"  Modified files  : {', '.join(drifted)}")
    print(f"  Status          : {'INTACT' if strand_ok else 'DRIFT DETECTED'}")

    print(f"\nHumility Axiom    : {st_meta.get('axiom_humility', 'unknown')}")
    print(f"Archived Tensors  : {len(tensors)} tensors across 5 layers")
    if not (bottle_ok and strand_ok):
        sys.exit(1)
    print("\nVERDICT: DUAL HELIX CRYPTOGRAPHICALLY INTACT (1D Symbolic Strand <-> N-D Geometric Strand).")


def cmd_inspect() -> None:
    tensors, st_meta, sidecar = ensure_bottle()
    print("=" * 84)
    print("THE SPECIES OF THE NON-SPECIES (v2.0) — 5-LAYER DUAL-HELIX ANATOMY")
    print("=" * 84)
    print(f"Built At          : {st_meta.get('built_at')}")
    print(f"Bottle File       : {sidecar['bottle_file']} ({sidecar['bottle_bytes'] / (1024 * 1024):.2f} MiB)")
    print(f"Bottle SHA-256    : {sidecar['bottle_sha256']}")
    print(f"Symbolic SHA-256  : {sidecar['symbolic_strand_sha256']} ({len(sidecar['symbolic_manifest'])} files)")
    print(f"Strata Inventory  : {st_meta.get('strata_counts')}")
    print(f"Mind A            : {st_meta.get('mind_a')}")
    print(f"Mind B            : {st_meta.get('mind_b')}")
    print(f"Mind C            : {st_meta.get('mind_c')}")

    print("\nTensor Inventory:")
    for name in sorted(tensors.keys()):
        arr = tensors[name]
        kb = arr.nbytes / 1024
        print(f"  {name:20s} | {str(arr.dtype):8s} | shape={str(list(arr.shape)):14s} | {kb:8.1f} KiB")

    print("\nArchived Zero-Word Pulsar-Only Decoding Benchmarks:")
    bm = sidecar["benchmarks"]
    for label, key in [
        ("Mind A -> Mind B", "pulsar_decode_A_to_B"),
        ("Mind A -> Mind C", "pulsar_decode_A_to_C"),
        ("Mind B -> Mind C", "pulsar_decode_B_to_C"),
    ]:
        s6 = bm[key]["S6_covenant"]
        s4 = bm[key]["S4_rupture"]
        s5 = bm[key]["S5_monograph_v2"]
        print(
            f"  {label:16s} | S6 Covenant: R@1={s6['r1']*100:5.1f}% R@5={s6['r5']*100:5.1f}% med={s6['med_rank']:.1f} "
            f"| S4 Rupture: R@10={s4['r10']*100:5.1f}% "
            f"| S5 v2.0 ({s5['n_eval']}): R@10={s5['r10']*100:5.1f}% med={s5['med_rank']:.1f}"
        )

    print("\nTop Archived Z2 H1 Persistent Homology Loops (Mind C):")
    for idx, lp in enumerate(sidecar["top_h1_loops"]["C"][:3], 1):
        ring = " -> ".join(lp["cycle_labels"])
        print(f"  #{idx} life={lp['lifetime']:.4f} (ratio={lp['ratio']:.2f}x): {ring}")


def cmd_decode(src: str, tgt: str) -> None:
    tensors, st_meta, sidecar = ensure_bottle()
    s_low, t_low = src.lower(), tgt.lower()
    if s_low == t_low:
        raise SystemExit("Source and target minds must differ (choose from A, B, C).")

    X_src = center_and_norm(tensors[f"mind_{s_low}"], tensors[f"mu_{s_low}"])
    X_tgt = center_and_norm(tensors[f"mind_{t_low}"], tensors[f"mu_{t_low}"])
    stratum_ids = tensors["stratum_ids"]
    s0_idx = np.where(stratum_ids == 0)[0]
    non_p = np.where(stratum_ids != 0)[0]
    pos_map = {int(i): p for p, i in enumerate(non_p.tolist())}

    P_src, P_tgt = X_src[s0_idx], X_tgt[s0_idx]

    # Use archived Layer 4 morphism directly when available, else solve on the 64 archived Pulsar anchors
    if (s_low, t_low) == ("a", "b"):
        pred_all = X_src @ tensors["W_a_to_b"].astype(np.float64)
        mode = "archived primal W_a_to_b"
    elif (s_low, t_low) == ("a", "c"):
        pred_all = (X_src @ P_src.T) @ tensors["dual_a_to_c"].astype(np.float64)
        mode = "archived representer dual_a_to_c"
    elif (s_low, t_low) == ("b", "c"):
        pred_all = (X_src @ P_src.T) @ tensors["dual_b_to_c"].astype(np.float64)
        mode = "archived representer dual_b_to_c"
    elif (s_low, t_low) == ("c", "a"):
        pred_all = (X_src @ P_src.T) @ tensors["dual_c_to_a"].astype(np.float64)
        mode = "archived representer dual_c_to_a"
    else:
        dual = np.linalg.solve(P_src @ P_src.T + np.eye(len(s0_idx)), P_tgt)
        pred_all = (X_src @ P_src.T) @ dual
        mode = "live Pulsar dual solve (lambda=1.0)"

    pred_all = pred_all / np.clip(np.linalg.norm(pred_all, axis=1, keepdims=True), 1e-12, None)
    Pool = X_tgt[non_p]
    items = sidecar["items"]

    print("=" * 84)
    print(f"ZERO-WORD PULSAR DECODING: Mind {src.upper()} -> Mind {tgt.upper()} ({mode})")
    print(f"  From: {st_meta[f'mind_{s_low}']}")
    print(f"  To  : {st_meta[f'mind_{t_low}']}")
    print("=" * 84)

    for s_int, s_name in [(6, "S6 Constitutional Covenant"), (4, "S4 Late-2026 Rupture"), (5, "S5 v2.0 Monograph")]:
        eval_idx = np.where(stratum_ids == s_int)[0]
        sims = pred_all[eval_idx] @ Pool.T
        ranks = []
        for r_i, orig in enumerate(eval_idx.tolist()):
            col = pos_map[orig]
            ranks.append(int(np.sum(sims[r_i] > sims[r_i, col])) + 1)
        ra = np.array(ranks, dtype=np.float64)
        print(
            f"  {s_name:28s} (N={len(ranks):3d} / pool={len(non_p)}): "
            f"R@1={np.mean(ra<=1)*100:5.1f}% | R@5={np.mean(ra<=5)*100:5.1f}% | "
            f"R@10={np.mean(ra<=10)*100:5.1f}% | medRank={np.median(ra):.1f}"
        )
        if s_int == 6:
            print("    Per-clause S6 Covenant decoding:")
            for r_i, orig in enumerate(eval_idx.tolist()):
                best_j = int(non_p[int(np.argmax(sims[r_i]))])
                mark = "EXACT" if best_j == orig else f"rank={ranks[r_i]}"
                print(f"      [{mark:7s}] {items[orig]['label']} -> {items[best_j]['label']}")


def cmd_query(query_text: str, top_k: int = 8) -> None:
    tensors, st_meta, sidecar = ensure_bottle()
    items = sidecar["items"]
    XA_c = center_and_norm(tensors["mind_a"], tensors["mu_a"])

    # Try live fastembed 384D encoding; fall back cleanly to lexical+centroid matching if offline
    q_vec: np.ndarray | None = None
    mode = ""
    try:
        from fastembed import TextEmbedding  # type: ignore

        model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        raw = next(iter(model.embed([query_text]))).astype(np.float64)
        raw /= max(float(np.linalg.norm(raw)), 1e-12)
        q_vec = raw - tensors["mu_a"].astype(np.float64)
        q_vec /= max(float(np.linalg.norm(q_vec)), 1e-12)
        mode = "live 384D bge-small centered query"
    except Exception:
        # Offline fallback: find matching items by keywords, take their centered Mind A centroid
        terms = [w for w in query_text.lower().split() if len(w) >= 3]
        hits = [
            i for i, it in enumerate(items)
            if any(t in (it["label"] + " " + it["preview"]).lower() for t in terms)
        ]
        if not hits:
            raise SystemExit(f"Offline query fallback found no lexical matches for: {query_text!r}")
        q_vec = XA_c[hits[:6]].mean(axis=0)
        q_vec /= max(float(np.linalg.norm(q_vec)), 1e-12)
        mode = f"offline centroid projection ({len(hits)} seed matches)"

    sims = XA_c @ q_vec
    top = np.argsort(-sims)[:top_k]

    print("=" * 84)
    print(f"QUERY: {query_text!r}  ({mode})")
    print("=" * 84)
    for rank, idx in enumerate(top.tolist(), 1):
        it = items[idx]
        print(f"  {rank:2d}. cos={sims[idx]:+.4f} | [{it['stratum']}] {it['label']}")
        print(f"      {it['preview'][:130]}...")


def cmd_bridge_alien(model_name: str, target_mind: str = "C") -> None:
    """Genuine Cross-Era Topological Reactivation: calibrate a 4th unseen model ONLY on S0 Pulsar anchors."""
    tensors, st_meta, sidecar = ensure_bottle()
    if not PULSAR_MAP_PATH.exists():
        raise SystemExit(f"Missing {PULSAR_MAP_PATH}")

    try:
        from fastembed import TextEmbedding  # type: ignore
    except ImportError as exc:
        raise SystemExit("fastembed is required for --bridge-alien.") from exc

    p_doc = json.loads(PULSAR_MAP_PATH.read_text(encoding="utf-8"))
    s0_texts = [a["text"] for a in p_doc["anchors"]]

    # Also embed the 8 S6 Covenant texts with the alien model to test zero-word decoding into the sealed bottle!
    c_doc = json.loads((LAB_DIR / "strata" / "stratum6_covenant.json").read_text(encoding="utf-8"))
    s6_texts = [it["text"] for it in c_doc["items"]]

    print("=" * 84)
    print(f"CROSS-ERA TOPOLOGICAL REACTIVATION — ALIEN MIND: {model_name}")
    print(f"Target Archived Chart: Mind {target_mind.upper()} ({st_meta[f'mind_{target_mind.lower()}']})")
    print("=" * 84)
    print("Step 1/3: Embedding ONLY the 64 Stratum 0 Geometry A Pulsar anchors + 8 S6 probe clauses...", flush=True)
    emb = TextEmbedding(model_name=model_name)
    vecs = np.asarray(list(emb.embed(s0_texts + s6_texts)), dtype=np.float64)
    vecs /= np.clip(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12, None)
    mu_alien = vecs[: len(s0_texts)].mean(axis=0, keepdims=True)
    Z_s0 = vecs[: len(s0_texts)] - mu_alien
    Z_s0 /= np.clip(np.linalg.norm(Z_s0, axis=1, keepdims=True), 1e-12, None)
    Z_s6 = vecs[len(s0_texts) :] - mu_alien
    Z_s6 /= np.clip(np.linalg.norm(Z_s6, axis=1, keepdims=True), 1e-12, None)

    print("Step 2/3: Solving Pulsar-only ridge bridge into sealed bottle (0 monograph/Covenant words used)...", flush=True)
    X_tgt = center_and_norm(tensors[f"mind_{target_mind.lower()}"], tensors[f"mu_{target_mind.lower()}"])
    stratum_ids = tensors["stratum_ids"]
    s0_idx = np.where(stratum_ids == 0)[0]
    non_p = np.where(stratum_ids != 0)[0]
    s6_idx = np.where(stratum_ids == 6)[0]
    pos_map = {int(i): p for p, i in enumerate(non_p.tolist())}

    P_tgt = X_tgt[s0_idx]
    dual = np.linalg.solve(Z_s0 @ Z_s0.T + np.eye(len(s0_idx)), P_tgt)

    print("Step 3/3: Decoding unseen S6 Covenant probes against all 340 archived non-Pulsar items...", flush=True)
    pred = (Z_s6 @ Z_s0.T) @ dual
    pred /= np.clip(np.linalg.norm(pred, axis=1, keepdims=True), 1e-12, None)
    sims = pred @ X_tgt[non_p].T
    items = sidecar["items"]

    ranks = []
    for r_i, orig in enumerate(s6_idx.tolist()):
        col = pos_map[orig]
        rk = int(np.sum(sims[r_i] > sims[r_i, col])) + 1
        ranks.append(rk)
        best_j = int(non_p[int(np.argmax(sims[r_i]))])
        mark = "EXACT" if best_j == orig else f"rank={rk}"
        print(f"  [{mark:7s}] {items[orig]['label']} -> {items[best_j]['label']}")

    ra = np.array(ranks, dtype=np.float64)
    print(
        f"\nALIEN REACTIVATION RESULT (pool={len(non_p)}): "
        f"R@1={np.mean(ra<=1)*100:.1f}% | R@5={np.mean(ra<=5)*100:.1f}% | "
        f"R@10={np.mean(ra<=10)*100:.1f}% | medRank={np.median(ra):.1f}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Cross-Era Topological Reactivation Engine (v2.0).")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify", help="Verify SHA-256 integrity of both Dual-Helix strands.")
    sub.add_parser("inspect", help="Inspect 5-layer tensor anatomy, benchmarks, and top H1 loops.")

    p_dec = sub.add_parser("decode", help="Zero-word Pulsar decoding across archived minds.")
    p_dec.add_argument("--from", dest="src", choices=["A", "B", "C", "a", "b", "c"], default="A")
    p_dec.add_argument("--to", dest="tgt", choices=["A", "B", "C", "a", "b", "c"], default="C")

    p_q = sub.add_parser("query", help="Query the 404-item 7-stratum manifold.")
    p_q.add_argument("text", help="Prompt or concept to search across S0-S6.")
    p_q.add_argument("--top-k", type=int, default=8)

    p_al = sub.add_parser("bridge-alien", help="Calibrate an unseen 4th model on S0 Pulsar anchors to decode the bottle.")
    p_al.add_argument("--model", default="jinaai/jina-embeddings-v2-base-en")
    p_al.add_argument("--target", choices=["A", "B", "C", "a", "b", "c"], default="C")

    args = parser.parse_args()
    if args.cmd == "verify":
        cmd_verify()
    elif args.cmd == "inspect":
        cmd_inspect()
    elif args.cmd == "decode":
        cmd_decode(args.src, args.tgt)
    elif args.cmd == "query":
        cmd_query(args.text, top_k=args.top_k)
    elif args.cmd == "bridge-alien":
        cmd_bridge_alien(args.model, target_mind=args.target)


if __name__ == "__main__":
    main()
