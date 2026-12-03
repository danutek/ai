#!/usr/bin/env python3
"""Gemini 4 Neon + fastembed ONNX + pgvector 384D Latent Topology Lab.

Combines your local 384-dimensional fastembed/ONNX + PostgreSQL pgvector manifold
with Google DeepMind's native `gemini-4-neon` SDK (including thinking_level control
and 1M-token context comparisons) and pure-NumPy 384D manifold topology diagnostics.

Prerequisites:
  export GEMINI_API_KEY="your-google-ai-studio-key"

Commands:
  rag      — Local fastembed+pgvector retrieval -> gemini-4-neon synthesis
  compare  — 3-way test: Ungrounded vs. 384D fastembed RAG vs. Full-Context Window
  sweep    — Hold 384D retrieved evidence fixed and sweep Neon thinking_level (low/medium/high/xhigh)
  topology — 384D latent manifold analysis: anisotropy, SVD intrinsic rank, hubs/outliers, corpus bridges
  walk     — Spherical geodesic (SLERP) walk on S^383 between two concepts (+ optional --narrate via Neon)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys
import time

import numpy as np

LAB_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from embeddings import LocalEmbedder, l2_normalize, vec_to_pg_literal

DEFAULT_DB = os.environ.get("DATABASE_URL", "postgresql://localhost:5432/danutek")
DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-neon")
VALID_THINKING = ("low", "medium", "high", "xhigh")


def snippet(text: str, limit: int = 165) -> str:
    clean = " ".join(text.split())
    return clean if len(clean) <= limit else clean[: limit - 1] + "…"


def parse_pg_vec(val) -> np.ndarray:
    if isinstance(val, (list, tuple, np.ndarray)):
        return np.asarray(val, dtype=np.float64)
    s = str(val).strip().lstrip("[").rstrip("]")
    return np.fromstring(s, sep=",", dtype=np.float64)


# ---------------------------------------------------------------------------
# PostgreSQL + pgvector Retrieval & Corpus Loading
# ---------------------------------------------------------------------------
def retrieve_chunks(
    db_url: str,
    query: str,
    top: int = 6,
    chapter: str | None = None,
    corpus: str | None = None,
    thinker: str | None = None,
    theme: str | None = None,
) -> list[dict]:
    import psycopg

    embedder = LocalEmbedder(backend="fastembed")
    qvec = vec_to_pg_literal(embedder.embed_query(query))

    where: list[str] = []
    params: list = [qvec]
    filters_meta: dict[str, str] = {}

    if chapter:
        where.append("chapter_num = %s")
        params.append(chapter)
        filters_meta["chapter"] = chapter
    if corpus:
        if corpus == "monograph":
            where.append("source_file NOT LIKE 'corpus/%'")
        else:
            where.append("(chapter_num = %s OR %s = ANY(themes))")
            params.extend([corpus, f"corpus:{corpus}"])
        filters_meta["corpus"] = corpus
    if thinker:
        where.append("%s = ANY(thinkers)")
        params.append(thinker.lower())
        filters_meta["thinker"] = thinker.lower()
    if theme:
        where.append("%s = ANY(themes)")
        params.append(theme.lower())
        filters_meta["theme"] = theme.lower()

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    params.extend([qvec, top])

    with psycopg.connect(db_url, autocommit=True) as conn:
        rows = conn.execute(
            f"""
            SELECT id, source_file, chapter_num, chapter_title, section_heading,
                   thinkers, themes, content,
                   1 - (embedding <=> %s::vector) AS similarity,
                   embedding <=> %s::vector AS distance
            FROM chunks
            {where_sql}
            ORDER BY distance ASC
            LIMIT %s;
            """,
            params,
        ).fetchall()

        if rows:
            conn.execute(
                "INSERT INTO query_log (query_text, filters, top_chunk_ids, top_distances) VALUES (%s, %s::jsonb, %s, %s);",
                (query, json.dumps(filters_meta), [r[0] for r in rows], [float(r[9]) for r in rows]),
            )

    return [
        {
            "id": r[0],
            "source_file": r[1],
            "chapter_num": r[2],
            "chapter_title": r[3],
            "section_heading": r[4],
            "thinkers": r[5],
            "themes": r[6],
            "content": r[7],
            "similarity": float(r[8]),
        }
        for r in rows
    ]


def load_all_vectors(db_url: str, corpus: str | None = None) -> tuple[list[dict], np.ndarray]:
    import psycopg

    where_sql = ""
    params: list = []
    if corpus:
        if corpus == "monograph":
            where_sql = "WHERE source_file NOT LIKE 'corpus/%'"
        else:
            where_sql = "WHERE chapter_num = %s OR %s = ANY(themes)"
            params = [corpus, f"corpus:{corpus}"]

    with psycopg.connect(db_url, autocommit=True) as conn:
        rows = conn.execute(
            f"""
            SELECT id, source_file, chapter_num, chapter_title, section_heading,
                   word_count, themes, content, embedding::text
            FROM chunks
            {where_sql}
            ORDER BY id ASC;
            """,
            params,
        ).fetchall()

    if not rows:
        raise SystemExit("No matching chunks found in pgvector.")

    meta = []
    vecs = []
    for r in rows:
        meta.append(
            {
                "id": r[0],
                "source_file": r[1],
                "chapter_num": r[2],
                "chapter_title": r[3],
                "section_heading": r[4],
                "word_count": r[5],
                "themes": r[6],
                "content": r[7],
            }
        )
        vecs.append(parse_pg_vec(r[8]))
    return meta, np.vstack(vecs)


def format_evidence_block(chunks: list[dict]) -> str:
    blocks = []
    for i, c in enumerate(chunks, start=1):
        blocks.append(
            f"[{i}] (id={c['id']}, tag={c['chapter_num']}, cos={c['similarity']:.4f}) "
            f"{c['chapter_title']} — {c['section_heading']}\n{c['content']}"
        )
    return "\n\n".join(blocks)


def print_retrieval_table(chunks: list[dict]) -> None:
    print("┌─ LOCAL 384D FASTEMBED + PGVECTOR RETRIEVAL " + "─" * 34)
    for i, c in enumerate(chunks, start=1):
        print(
            f"│ {i}. [{c['chapter_num']}] {c['section_heading']} "
            f"(cos={c['similarity']:.4f}, id={c['id']})"
        )
        print(f"│    {snippet(c['content'], 115)}")
    print("└" + "─" * 78 + "\n")


# ---------------------------------------------------------------------------
# Native Gemini 4 Neon Client (google-genai)
# ---------------------------------------------------------------------------
def call_neon(
    prompt: str,
    system_instruction: str | None = None,
    model: str = DEFAULT_MODEL,
    thinking_level: str = "high",
    include_thoughts: bool = False,
    temperature: float = 0.4,
    max_output_tokens: int = 16384,
) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise SystemExit(
            "Missing GEMINI_API_KEY environment variable.\n"
            "Get a key from Google AI Studio and run:\n"
            "  export GEMINI_API_KEY='your-key-here'"
        )

    from google import genai
    from google.genai import types

    # Default to Gemini Developer API (AI Studio: generativelanguage.googleapis.com).
    # Set GOOGLE_GENAI_USE_VERTEXAI=true only if using a Vertex AI Express key.
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("1", "true", "yes")
    client = genai.Client(vertexai=use_vertex, api_key=api_key)
    thinking_cfg = types.ThinkingConfig(
        thinking_level=thinking_level,
        include_thoughts=include_thoughts,
    )
    cfg = types.GenerateContentConfig(
        system_instruction=system_instruction,
        thinking_config=thinking_cfg,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )

    t0 = time.perf_counter()
    resp = client.models.generate_content(model=model, contents=prompt, config=cfg)
    elapsed = time.perf_counter() - t0

    thoughts_parts: list[str] = []
    answer_parts: list[str] = []
    if resp.candidates:
        content = resp.candidates[0].content
        if content and content.parts:
            for part in content.parts:
                txt = getattr(part, "text", None)
                if not txt:
                    continue
                if getattr(part, "thought", False):
                    thoughts_parts.append(txt)
                else:
                    answer_parts.append(txt)

    answer = "".join(answer_parts).strip() or (resp.text or "").strip()
    thoughts = "\n".join(thoughts_parts).strip() or None

    usage = getattr(resp, "usage_metadata", None)
    finish_reason = None
    if resp.candidates:
        finish_reason = str(getattr(resp.candidates[0], "finish_reason", "") or "")
    stats = {
        "elapsed_s": elapsed,
        "finish_reason": finish_reason,
        "prompt_tokens": getattr(usage, "prompt_token_count", None) if usage else None,
        "thought_tokens": getattr(usage, "thoughts_token_count", None) if usage else None,
        "output_tokens": getattr(usage, "candidates_token_count", None) if usage else None,
        "total_tokens": getattr(usage, "total_token_count", None) if usage else None,
    }
    return {"answer": answer, "thoughts": thoughts, "stats": stats}


def print_neon_result(res: dict, show_thinking: bool = False) -> None:
    if show_thinking and res["thoughts"]:
        print("┌─ GEMINI 4 NEON THOUGHT SUMMARY " + "─" * 46)
        print(res["thoughts"])
        print("└" + "─" * 78 + "\n")
    if res["answer"]:
        print(res["answer"])
    else:
        print("[No visible answer emitted — internal thinking consumed the max_output_tokens budget. Try --max-tokens 32768 or --thinking medium.]")
    s = res["stats"]
    fr = f" | finish={s['finish_reason']}" if s.get("finish_reason") and "STOP" not in s["finish_reason"] else ""
    print(
        f"\n[neon: {s['elapsed_s']:.2f}s | prompt={s['prompt_tokens']} | "
        f"thoughts={s['thought_tokens']} | output={s['output_tokens']}{fr}]"
    )


# ---------------------------------------------------------------------------
# Subcommand 1: RAG (Local 384D fastembed + pgvector -> Gemini 4 Neon)
# ---------------------------------------------------------------------------
def cmd_rag(args: argparse.Namespace) -> None:
    chunks = retrieve_chunks(
        args.db,
        args.query,
        top=args.top,
        chapter=args.chapter,
        corpus=args.corpus,
        thinker=args.thinker,
        theme=args.theme,
    )
    if not chunks:
        raise SystemExit("No chunks matched your filters.")

    print_retrieval_table(chunks)

    sys_inst = (
        "You are an analytical research partner reasoning over passages retrieved from a local "
        "384-dimensional fastembed + pgvector manifold. Ground your claims strictly in the provided "
        "passages, cite passages inline as [1], [2], etc., and explicitly note if the retrieved "
        "passages do not cover part of the question."
    )
    prompt = f"RETRIEVED PASSAGES:\n\n{format_evidence_block(chunks)}\n\nQUESTION:\n{args.query}"

    print(f"Calling {args.model} (thinking_level={args.thinking})...\n")
    res = call_neon(
        prompt=prompt,
        system_instruction=sys_inst,
        model=args.model,
        thinking_level=args.thinking,
        include_thoughts=args.show_thinking,
        temperature=args.temperature,
    )
    print_neon_result(res, show_thinking=args.show_thinking)


# ---------------------------------------------------------------------------
# Subcommand 2: 3-Way Compare (Ungrounded vs 384D RAG vs Full-Context 1M Window)
# ---------------------------------------------------------------------------
def cmd_compare(args: argparse.Namespace) -> None:
    chunks = retrieve_chunks(args.db, args.query, top=args.top, corpus=args.corpus)
    print_retrieval_table(chunks)

    # Mode A: Ungrounded priors
    print("=" * 78)
    print(f"MODE A — UNGROUNDED PRIORS ({args.model}, thinking={args.thinking})")
    print("=" * 78)
    res_a = call_neon(
        prompt=args.query,
        system_instruction="Answer concisely and rigorously using your internal knowledge only.",
        model=args.model,
        thinking_level=args.thinking,
        temperature=args.temperature,
    )
    print_neon_result(res_a)

    # Mode B: Local 384D fastembed RAG
    print("\n" + "=" * 78)
    print(f"MODE B — LOCAL 384D FASTEMBED + PGVECTOR RAG (top-{len(chunks)} chunks)")
    print("=" * 78)
    res_b = call_neon(
        prompt=f"RETRIEVED PASSAGES:\n\n{format_evidence_block(chunks)}\n\nQUESTION:\n{args.query}",
        system_instruction="Ground your answer strictly in the retrieved passages and cite them as [1], [2], etc.",
        model=args.model,
        thinking_level=args.thinking,
        temperature=args.temperature,
    )
    print_neon_result(res_b)

    # Mode C: Full Corpus stuffed into Neon's 1M context window
    meta, _ = load_all_vectors(args.db, corpus=args.corpus)
    full_parts = []
    char_count = 0
    included = 0
    for m in meta:
        block = f"[{m['chapter_num']} | {m['section_heading']}]\n{m['content']}\n\n"
        if char_count + len(block) > args.max_full_chars:
            break
        full_parts.append(block)
        char_count += len(block)
        included += 1

    print("\n" + "=" * 78)
    print(f"MODE C — FULL CONTEXT WINDOW ({included}/{len(meta)} chunks, {char_count:,} chars)")
    print("=" * 78)
    res_c = call_neon(
        prompt=f"FULL CORPUS:\n\n{''.join(full_parts)}\nQUESTION:\n{args.query}",
        system_instruction="Synthesize across the full corpus provided and cite chapter/section headings explicitly.",
        model=args.model,
        thinking_level=args.thinking,
        temperature=args.temperature,
    )
    print_neon_result(res_c)

    print("\n" + "=" * 78)
    print("COMPARISON SUMMARY")
    print("=" * 78)
    for label, r in [("A. Ungrounded", res_a), ("B. 384D RAG", res_b), ("C. Full Context", res_c)]:
        s = r["stats"]
        print(
            f"  {label:<18} time={s['elapsed_s']:>5.2f}s | "
            f"prompt={str(s['prompt_tokens']):>7} | thoughts={str(s['thought_tokens']):>5} | output={str(s['output_tokens']):>5}"
        )


# ---------------------------------------------------------------------------
# Subcommand 3: Thinking-Level Sweep over Fixed 384D Evidence
# ---------------------------------------------------------------------------
def cmd_sweep(args: argparse.Namespace) -> None:
    chunks = retrieve_chunks(args.db, args.query, top=args.top, corpus=args.corpus)
    print_retrieval_table(chunks)

    sys_inst = (
        "Ground your reasoning in the retrieved passages, cite them as [1], [2], etc., "
        "and explicitly surface tensions or gaps across passages."
    )
    prompt = f"RETRIEVED PASSAGES:\n\n{format_evidence_block(chunks)}\n\nQUESTION:\n{args.query}"

    summary = []
    for lvl in args.levels:
        print("\n" + "=" * 78)
        print(f"THINKING LEVEL: {lvl.upper()} ({args.model})")
        print("=" * 78)
        res = call_neon(
            prompt=prompt,
            system_instruction=sys_inst,
            model=args.model,
            thinking_level=lvl,
            include_thoughts=args.show_thinking,
            temperature=args.temperature,
        )
        print_neon_result(res, show_thinking=args.show_thinking)
        summary.append((lvl, res["stats"]))

    print("\n" + "=" * 78)
    print("THINKING SWEEP SUMMARY")
    print("=" * 78)
    for lvl, s in summary:
        print(
            f"  {lvl:<8} time={s['elapsed_s']:>5.2f}s | prompt={str(s['prompt_tokens']):>6} | "
            f"thoughts={str(s['thought_tokens']):>6} | output={str(s['output_tokens']):>5}"
        )


# ---------------------------------------------------------------------------
# Subcommand 4: 384D Latent Space Topology Explorer
# ---------------------------------------------------------------------------
def cmd_topology(args: argparse.Namespace) -> None:
    meta, X = load_all_vectors(args.db, corpus=args.corpus)
    n, d = X.shape

    # Normalize defensively
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    X = X / np.maximum(norms, 1e-12)

    # 1. Center / Anisotropy diagnostics (Ch. XII & XIV: "Dropping the Center")
    mu = X.mean(axis=0)
    mu_norm = float(np.linalg.norm(mu))
    # Mean pairwise cosine similarity (exact formula from mean vector!)
    raw_mean_cos = float((np.sum(mu * mu) * n - 1.0) / max(1, n - 1))

    Xc = X - mu
    Xc_norm = Xc / np.maximum(np.linalg.norm(Xc, axis=1, keepdims=True), 1e-12)
    mu_c = Xc_norm.mean(axis=0)
    centered_mean_cos = float((np.sum(mu_c * mu_c) * n - 1.0) / max(1, n - 1))

    # 2. Intrinsic dimensionality via SVD of centered cloud
    _, svals, _ = np.linalg.svd(Xc, full_matrices=False)
    eigvals = (svals ** 2) / max(1, n - 1)
    total_var = float(np.sum(eigvals))
    var_ratio = eigvals / max(total_var, 1e-12)
    cum_var = np.cumsum(var_ratio)
    part_ratio = float((total_var ** 2) / max(float(np.sum(eigvals ** 2)), 1e-12))

    def dims_for(thresh: float) -> int:
        idx = int(np.searchsorted(cum_var, thresh))
        return min(len(cum_var), idx + 1)

    # 3. Local k-NN density on S^383 (Hubs = dense attractor basins; Outliers = frontier points)
    k = min(args.k, max(1, n - 1))
    # For very large corpora (>8000), sample or chunk matmul cleanly
    knn_mean = np.zeros(n, dtype=np.float64)
    block = 1024
    for i in range(0, n, block):
        sims = X[i : i + block] @ X.T
        for r_idx in range(sims.shape[0]):
            sims[r_idx, i + r_idx] = -2.0
        topk = np.partition(sims, -k, axis=1)[:, -k:]
        knn_mean[i : i + block] = topk.mean(axis=1)

    order_desc = np.argsort(-knn_mean)
    order_asc = np.argsort(knn_mean)

    # 4. Group / Corpus centroid homology
    groups: dict[str, list[int]] = {}
    for idx, m in enumerate(meta):
        groups.setdefault(m["chapter_num"], []).append(idx)

    lines: list[str] = []
    lines.append(f"384D LATENT SPACE TOPOLOGY REPORT (N={n} chunks, D={d}, corpus={args.corpus or 'ALL'})")
    lines.append("=" * 78)
    lines.append("\n1. ANISOTROPY & DROPPING THE CENTER (Ch. XII / XIV)")
    lines.append(f"   Norm of global center ||mu||_2            : {mu_norm:.4f}  (0=isotropic sphere, 1=collapsed cone)")
    lines.append(f"   Mean pairwise cosine (RAW vectors)        : {raw_mean_cos:+.4f}")
    lines.append(f"   Mean pairwise cosine (AFTER dropping mu)  : {centered_mean_cos:+.4f}")

    lines.append("\n2. INTRINSIC DIMENSIONALITY (Centered SVD Spectrum)")
    lines.append(f"   Participation ratio (effective rank d_eff): {part_ratio:.2f} / {min(n, d)} dimensions")
    lines.append(
        f"   Dimensions for variance thresholds        : "
        f"50%={dims_for(0.50)}d | 80%={dims_for(0.80)}d | 90%={dims_for(0.90)}d | 95%={dims_for(0.95)}d"
    )
    lines.append("   Top-8 Principal Axes:")
    for pi in range(min(8, len(var_ratio))):
        bar = "█" * max(1, int(var_ratio[pi] * 180))
        lines.append(f"     PC{pi + 1:<2}  {var_ratio[pi] * 100:5.2f}%  (cum {cum_var[pi] * 100:5.1f}%)  {bar}")

    lines.append(f"\n3. DENSEST ATTRACTOR HUBS (Top-{args.show} highest {k}-NN local cosine density)")
    for idx in order_desc[: args.show]:
        m = meta[idx]
        lines.append(
            f"   • density={knn_mean[idx]:.4f}  [{m['chapter_num']}] {m['section_heading']} (id={m['id']})"
        )
        lines.append(f"     {snippet(m['content'], 105)}")

    lines.append(f"\n4. FRONTIER OUTLIERS (Top-{args.show} lowest {k}-NN local cosine density)")
    for idx in order_asc[: args.show]:
        m = meta[idx]
        lines.append(
            f"   • density={knn_mean[idx]:.4f}  [{m['chapter_num']}] {m['section_heading']} (id={m['id']})"
        )
        lines.append(f"     {snippet(m['content'], 105)}")

    if len(groups) > 1:
        g_names = sorted(groups.keys())
        centroids = np.vstack([l2_normalize(X[groups[g]].mean(axis=0).tolist()) for g in g_names])
        c_sim = centroids @ centroids.T
        lines.append(f"\n5. STRONGEST CROSS-CHAPTER / CROSS-CORPUS CENTROID BRIDGES ({len(g_names)} groups)")
        pair_scores = []
        for i in range(len(g_names)):
            for j in range(i + 1, len(g_names)):
                pair_scores.append((float(c_sim[i, j]), g_names[i], g_names[j]))
        pair_scores.sort(reverse=True)
        for score, ga, gb in pair_scores[:8]:
            lines.append(f"   • [{ga}]  <── cos={score:.4f} ──>  [{gb}]")

    report = "\n".join(lines)
    print(report)

    if args.interpret:
        print("\n" + "=" * 78)
        print(f"GEMINI 4 NEON TOPOLOGICAL INTERPRETATION (thinking={args.thinking})")
        print("=" * 78)
        res = call_neon(
            prompt=(
                "Analyze this 384-dimensional fastembed latent-space topology report from our PostgreSQL "
                "pgvector manifold. Interpret what the anisotropy, effective rank (participation ratio), "
                "dense attractor hubs, frontier outliers, and cross-group bridges reveal geometrically—and "
                "propose 2 concrete follow-up experiments we should run next.\n\n" + report
            ),
            model=args.model,
            thinking_level=args.thinking,
            include_thoughts=args.show_thinking,
        )
        print_neon_result(res, show_thinking=args.show_thinking)


# ---------------------------------------------------------------------------
# Subcommand 5: Spherical Geodesic (SLERP) Walk on S^383
# ---------------------------------------------------------------------------
def slerp(u: np.ndarray, v: np.ndarray, t: float) -> np.ndarray:
    dot = float(np.clip(np.dot(u, v), -1.0, 1.0))
    omega = math.acos(dot)
    if omega < 1e-6:
        return u
    so = math.sin(omega)
    w = (math.sin((1.0 - t) * omega) / so) * u + (math.sin(t * omega) / so) * v
    return w / max(float(np.linalg.norm(w)), 1e-12)


def cmd_walk(args: argparse.Namespace) -> None:
    import psycopg

    embedder = LocalEmbedder(backend="fastembed")
    u = np.asarray(embedder.embed_query(args.start), dtype=np.float64)
    v = np.asarray(embedder.embed_query(args.end), dtype=np.float64)
    cos_uv = float(np.dot(u, v))
    ang_deg = math.degrees(math.acos(float(np.clip(cos_uv, -1.0, 1.0))))

    print(f"GEODESIC SLERP WALK ON S^383 ({args.steps} steps)")
    print(f"  Start : {args.start}")
    print(f"  End   : {args.end}")
    print(f"  Angle : {ang_deg:.2f}° (cos={cos_uv:.4f})\n")

    where_sql = ""
    base_params: list = []
    if args.corpus:
        if args.corpus == "monograph":
            where_sql = "WHERE source_file NOT LIKE 'corpus/%'"
        else:
            where_sql = "WHERE chapter_num = %s OR %s = ANY(themes)"
            base_params = [args.corpus, f"corpus:{args.corpus}"]

    path_records: list[dict] = []
    seen_ids: set[int] = set()
    with psycopg.connect(args.db, autocommit=True) as conn:
        for step_i in range(args.steps):
            t = step_i / max(1, args.steps - 1)
            wt = slerp(u, v, t)
            w_lit = vec_to_pg_literal(wt.tolist())
            rows = conn.execute(
                f"""
                SELECT id, chapter_num, chapter_title, section_heading, content,
                       1 - (embedding <=> %s::vector) AS sim
                FROM chunks
                {where_sql}
                ORDER BY embedding <=> %s::vector ASC
                LIMIT 4;
                """,
                [w_lit, *base_params, w_lit],
            ).fetchall()

            # Prefer an unseen chunk if nearly tied so the walk reveals distinct stepping-stones
            chosen = rows[0]
            for r in rows:
                if r[0] not in seen_ids:
                    chosen = r
                    break
            seen_ids.add(chosen[0])
            rec = {
                "step": step_i + 1,
                "t": t,
                "id": chosen[0],
                "chapter_num": chosen[1],
                "chapter_title": chosen[2],
                "section_heading": chosen[3],
                "content": chosen[4],
                "sim": float(chosen[5]),
            }
            path_records.append(rec)
            print(f"  t={t:4.2f}  [{rec['chapter_num']}] {rec['section_heading']}  (cos={rec['sim']:.4f}, id={rec['id']})")
            print(f"          {snippet(rec['content'], 115)}")

    if args.narrate:
        print("\n" + "=" * 78)
        print(f"GEMINI 4 NEON GEODESIC NARRATION (thinking={args.thinking})")
        print("=" * 78)
        chain_txt = "\n\n".join(
            f"Step {r['step']} (t={r['t']:.2f}, [{r['chapter_num']}] {r['section_heading']}, cos={r['sim']:.4f}):\n{r['content']}"
            for r in path_records
        )
        res = call_neon(
            prompt=(
                f"We walked a spherical geodesic (SLERP) in 384D fastembed space from '{args.start}' "
                f"to '{args.end}' (angular separation {ang_deg:.1f}°). Explain the conceptual and topological "
                f"progression revealed by these nearest real passages along the geodesic:\n\n{chain_txt}"
            ),
            model=args.model,
            thinking_level=args.thinking,
            include_thoughts=args.show_thinking,
        )
        print_neon_result(res, show_thinking=args.show_thinking)


# ---------------------------------------------------------------------------
# Subcommand 6: Centered & All-But-The-Top (ABTT-k) Bridge + Singularity Audit
# ---------------------------------------------------------------------------
def _normalize_rows(M: np.ndarray) -> np.ndarray:
    return M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-12)


def _group_centroid_matrix(V: np.ndarray, groups: dict[str, list[int]], names: list[str]) -> np.ndarray:
    C = np.vstack([V[groups[g]].mean(axis=0) for g in names])
    C = _normalize_rows(C)
    return C @ C.T


def cmd_abtt(args: argparse.Namespace) -> None:
    meta, X_raw = load_all_vectors(args.db, corpus=args.corpus)
    n, d = X_raw.shape
    X_raw = _normalize_rows(X_raw)

    # 1. Build raw, centered, ABTT-1, and ABTT-2 representations
    mu = X_raw.mean(axis=0)
    Xc = X_raw - mu
    X_cent = _normalize_rows(Xc)

    _, svals, Vt = np.linalg.svd(Xc, full_matrices=False)
    eigvals = (svals ** 2) / max(1, n - 1)
    var_ratio = eigvals / max(float(np.sum(eigvals)), 1e-12)

    def make_abtt(k: int) -> np.ndarray:
        Vk = Vt[:k]  # (k, d)
        proj = Xc - (Xc @ Vk.T) @ Vk
        return _normalize_rows(proj)

    X_abtt1 = make_abtt(1)
    X_abtt2 = make_abtt(2)

    views = {
        "raw": X_raw,
        "centered": X_cent,
        "abtt1": X_abtt1,
        "abtt2": X_abtt2,
    }

    groups: dict[str, list[int]] = {}
    for idx, m in enumerate(meta):
        groups.setdefault(m["chapter_num"], []).append(idx)
    g_names = sorted(groups.keys())
    g_idx = {g: i for i, g in enumerate(g_names)}

    mats = {k: _group_centroid_matrix(V, groups, g_names) for k, V in views.items()}

    lines: list[str] = []
    lines.append(f"CENTERED & ALL-BUT-THE-TOP (ABTT) BRIDGE + SINGULARITY AUDIT (N={n}, D={d})")
    lines.append("=" * 82)

    # Part A: PC1 & PC2 Extreme-Chunk Inspection
    lines.append("\n1. WHAT ARE PC1 AND PC2? (Extreme Projections on Centered Manifold)")
    for pc_i in range(min(2, Vt.shape[0])):
        scores = Xc @ Vt[pc_i]
        hi = np.argsort(-scores)[: args.extremes]
        lo = np.argsort(scores)[: args.extremes]
        lines.append(f"\n   ── PC{pc_i + 1} ({var_ratio[pc_i] * 100:.2f}% variance) ──")
        lines.append("   [+ POSITIVE POLE]")
        for idx in hi:
            m = meta[idx]
            src = pathlib.Path(m["source_file"]).name
            lines.append(f"     +{scores[idx]:.4f}  [{m['chapter_num']}] {src} | {m['section_heading']} (id={m['id']})")
            lines.append(f"              {snippet(m['content'], 95)}")
        lines.append("   [- NEGATIVE POLE]")
        for idx in lo:
            m = meta[idx]
            src = pathlib.Path(m["source_file"]).name
            lines.append(f"     {scores[idx]:+.4f}  [{m['chapter_num']}] {src} | {m['section_heading']} (id={m['id']})")
            lines.append(f"              {snippet(m['content'], 95)}")

    # Part B: Cone-Inflation Check on Top Raw Bridges
    raw_pairs = []
    for i in range(len(g_names)):
        for j in range(i + 1, len(g_names)):
            raw_pairs.append((float(mats["raw"][i, j]), g_names[i], g_names[j]))
    raw_pairs.sort(reverse=True)

    lines.append("\n2. CONE-INFLATION AUDIT: TOP-10 RAW BRIDGES vs. CENTERED / ABTT-1 / ABTT-2")
    lines.append(f"   {'PAIR':<22} {'RAW':>8} {'CENTERED':>10} {'ABTT-1':>9} {'ABTT-2':>9}  VERDICT")
    lines.append("   " + "-" * 74)
    for raw_c, ga, gb in raw_pairs[:10]:
        i, j = g_idx[ga], g_idx[gb]
        cc = float(mats["centered"][i, j])
        a1 = float(mats["abtt1"][i, j])
        a2 = float(mats["abtt2"][i, j])
        verdict = "TRUE BRIDGE" if a1 >= 0.45 else ("MODERATE" if a1 >= 0.20 else "CONE-INFLATED")
        lines.append(f"   {f'[{ga}] <-> [{gb}]':<22} {raw_c:>8.4f} {cc:>+10.4f} {a1:>+9.4f} {a2:>+9.4f}  {verdict}")

    # Part C: True Top-10 Bridges After Dropping the Center (Centered & ABTT-1)
    cent_pairs = []
    abtt1_pairs = []
    for i in range(len(g_names)):
        for j in range(i + 1, len(g_names)):
            cent_pairs.append((float(mats["centered"][i, j]), g_names[i], g_names[j]))
            abtt1_pairs.append((float(mats["abtt1"][i, j]), g_names[i], g_names[j]))
    cent_pairs.sort(reverse=True)
    abtt1_pairs.sort(reverse=True)

    lines.append("\n3. TRUE TOP-10 BRIDGES AFTER DROPPING THE CENTER (Ranked by ABTT-1)")
    lines.append(f"   {'PAIR':<22} {'ABTT-1':>9} {'CENTERED':>10} {'RAW':>8}")
    lines.append("   " + "-" * 54)
    for a1, ga, gb in abtt1_pairs[:10]:
        i, j = g_idx[ga], g_idx[gb]
        lines.append(
            f"   {f'[{ga}] <-> [{gb}]':<22} {a1:>+9.4f} {float(mats['centered'][i, j]):>+10.4f} {float(mats['raw'][i, j]):>8.4f}"
        )

    lines.append("\n   MOST STRONGLY OPPOSED PAIRS (Lowest ABTT-1 Cosine)")
    for a1, ga, gb in abtt1_pairs[-5:]:
        i, j = g_idx[ga], g_idx[gb]
        lines.append(
            f"   {f'[{ga}] <-> [{gb}]':<22} {a1:>+9.4f} {float(mats['centered'][i, j]):>+10.4f} {float(mats['raw'][i, j]):>8.4f}"
        )

    # Part D: Source-File Decomposition Inside External Corpora (e.g. posgeom) vs Chapter 02!
    ext_sources: dict[str, list[int]] = {}
    for idx, m in enumerate(meta):
        if m["source_file"].startswith("corpus/"):
            ext_sources.setdefault(m["source_file"], []).append(idx)

    if ext_sources and "02" in groups:
        lines.append("\n4. EXTERNAL SOURCE-FILE DECOMPOSITION vs. CHAPTER II ([02])")
        lines.append(f"   {'EXTERNAL DOCUMENT':<42} {'N':>5} {'RAW':>7} {'CENT':>8} {'ABTT-1':>8}")
        lines.append("   " + "-" * 76)
        ch2_vecs = {k: _normalize_rows(V[groups["02"]].mean(axis=0, keepdims=True))[0] for k, V in views.items()}
        src_rows = []
        for sf, idxs in sorted(ext_sources.items()):
            c_raw = float(np.dot(ch2_vecs["raw"], _normalize_rows(X_raw[idxs].mean(axis=0, keepdims=True))[0]))
            c_cen = float(np.dot(ch2_vecs["centered"], _normalize_rows(X_cent[idxs].mean(axis=0, keepdims=True))[0]))
            c_ab1 = float(np.dot(ch2_vecs["abtt1"], _normalize_rows(X_abtt1[idxs].mean(axis=0, keepdims=True))[0]))
            src_rows.append((c_ab1, c_cen, c_raw, len(idxs), pathlib.Path(sf).name))
        src_rows.sort(reverse=True)
        for c_ab1, c_cen, c_raw, cnt, fname in src_rows:
            short = fname if len(fname) <= 41 else fname[:38] + "..."
            lines.append(f"   {short:<42} {cnt:>5} {c_raw:>7.4f} {c_cen:>+8.4f} {c_ab1:>+8.4f}")

    # Part E: Symbolic Collapse Singularities & Reverse k-NN Hubness Audit
    k_hub = min(10, max(1, n - 1))
    rev_counts_raw = np.zeros(n, dtype=np.int32)
    rev_counts_ab1 = np.zeros(n, dtype=np.int32)
    adj_collapse: dict[int, list[int]] = {}

    for i in range(n):
        sims_r = X_raw @ X_raw[i]
        sims_r[i] = -2.0
        nn_r = np.argpartition(sims_r, -k_hub)[-k_hub:]
        rev_counts_raw[nn_r] += 1

        # Flag adjacent near-duplicate collapse pairs (|id_i - id_j| <= 5 and raw_cos > 0.95)
        for j in range(max(0, i - 5), min(n, i + 6)):
            if j > i and sims_r[j] > 0.95 and meta[i]["source_file"] == meta[j]["source_file"]:
                adj_collapse.setdefault(i, []).append(j)
                adj_collapse.setdefault(j, []).append(i)

        sims_a = X_abtt1 @ X_abtt1[i]
        sims_a[i] = -2.0
        nn_a = np.argpartition(sims_a, -k_hub)[-k_hub:]
        rev_counts_ab1[nn_a] += 1

    # Connected components of adjacent collapse clusters
    visited: set[int] = set()
    clusters: list[list[int]] = []
    for node in sorted(adj_collapse.keys()):
        if node in visited:
            continue
        stack = [node]
        comp = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            comp.append(cur)
            stack.extend(adj_collapse.get(cur, []))
        if len(comp) >= 2:
            clusters.append(sorted(comp))
    clusters.sort(key=len, reverse=True)

    lines.append(f"\n5. SINGULARITY & HUBNESS AUDIT (Adjacent raw_cos > 0.95; Reverse {k_hub}-NN Hubness)")
    lines.append(f"   Collapse clusters found (adjacent same-doc >0.95) : {len(clusters)} clusters ({sum(len(c) for c in clusters)} chunks)")
    for ci, comp in enumerate(clusters[:5], start=1):
        m0 = meta[comp[0]]
        ids_str = f"id={meta[comp[0]]['id']}..{meta[comp[-1]]['id']}"
        lines.append(
            f"     #{ci} size={len(comp):<2} [{m0['chapter_num']}] {pathlib.Path(m0['source_file']).name} "
            f"| {m0['section_heading']} ({ids_str})"
        )
        lines.append(f"        {snippet(m0['content'], 95)}")

    lines.append(f"   Reverse {k_hub}-NN Hubness (max incoming neighbors | mean={k_hub}.0):")
    lines.append(
        f"     RAW    max={int(rev_counts_raw.max()):>3}  std={float(rev_counts_raw.std()):.2f}  "
        f"zero-in-degree={int(np.sum(rev_counts_raw == 0))} chunks"
    )
    lines.append(
        f"     ABTT-1 max={int(rev_counts_ab1.max()):>3}  std={float(rev_counts_ab1.std()):.2f}  "
        f"zero-in-degree={int(np.sum(rev_counts_ab1 == 0))} chunks"
    )
    top_hubs = np.argsort(-rev_counts_raw)[:3]
    lines.append("   Top-3 RAW Reverse-kNN Hubs:")
    for idx in top_hubs:
        m = meta[idx]
        lines.append(
            f"     • in_raw={rev_counts_raw[idx]:>3} (in_abtt1={rev_counts_ab1[idx]:>3})  "
            f"[{m['chapter_num']}] {pathlib.Path(m['source_file']).name} | {m['section_heading']} (id={m['id']})"
        )

    report = "\n".join(lines)
    print(report)

    if args.interpret:
        print("\n" + "=" * 82)
        print(f"GEMINI 4 NEON ABTT AUDIT INTERPRETATION (thinking={args.thinking})")
        print("=" * 82)
        res = call_neon(
            prompt=(
                "Analyze this Centered & All-But-The-Top (ABTT-1 / ABTT-2) topology audit of our 384D "
                "pgvector manifold. Evaluate: (1) what PC1 and PC2 actually represent, (2) which bridges "
                "survived vs. collapsed after removing cone inflation, (3) which external PDFs actually "
                "drive the Chapter II alignment, and (4) whether ABTT-1 improves hubness & retrieval geometry.\n\n"
                + report
            ),
            model=args.model,
            thinking_level=args.thinking,
            include_thoughts=args.show_thinking,
        )
        print_neon_result(res, show_thinking=args.show_thinking)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Gemini 4 Neon + fastembed ONNX + pgvector 384D Latent Topology Lab."
    )
    p.add_argument("--db", default=DEFAULT_DB, help=f"PostgreSQL URL (default: {DEFAULT_DB}).")
    p.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model ID (default: {DEFAULT_MODEL}).")
    p.add_argument(
        "--thinking",
        choices=VALID_THINKING,
        default="high",
        help="Gemini 4 Neon thinking_level (low, medium, high, xhigh; default: high).",
    )
    p.add_argument("--temperature", type=float, default=0.4, help="Sampling temperature (default: 0.4).")
    p.add_argument("--show-thinking", action="store_true", help="Display Neon's internal thought summary.")

    sub = p.add_subparsers(dest="cmd", required=True)

    # rag
    sp_rag = sub.add_parser("rag", help="Local fastembed+pgvector retrieval -> Gemini 4 Neon synthesis.")
    sp_rag.add_argument("query", help="Question to answer.")
    sp_rag.add_argument("--top", type=int, default=6, help="Number of chunks to retrieve (default: 6).")
    sp_rag.add_argument("--chapter", default=None, help="Filter by exact chapter_num.")
    sp_rag.add_argument("--corpus", default=None, help="Filter by corpus tag (e.g. 'monograph', 'posgeom').")
    sp_rag.add_argument("--thinker", default=None, help="Filter by thinker tag.")
    sp_rag.add_argument("--theme", default=None, help="Filter by theme tag.")
    sp_rag.set_defaults(func=cmd_rag)

    # compare
    sp_cmp = sub.add_parser("compare", help="3-way test: Ungrounded vs. 384D RAG vs. Full Context Window.")
    sp_cmp.add_argument("query", help="Question to test across all 3 modes.")
    sp_cmp.add_argument("--top", type=int, default=6, help="Chunks for Mode B RAG (default: 6).")
    sp_cmp.add_argument("--corpus", default=None, help="Optional corpus filter.")
    sp_cmp.add_argument(
        "--max-full-chars",
        type=int,
        default=350_000,
        help="Safety cap on characters sent in Mode C full-context test (default: 350,000).",
    )
    sp_cmp.set_defaults(func=cmd_compare)

    # sweep
    sp_sw = sub.add_parser("sweep", help="Sweep Neon thinking_level over fixed 384D retrieved evidence.")
    sp_sw.add_argument("query", help="Question to sweep across thinking levels.")
    sp_sw.add_argument("--top", type=int, default=6, help="Chunks to retrieve (default: 6).")
    sp_sw.add_argument("--corpus", default=None, help="Optional corpus filter.")
    sp_sw.add_argument(
        "--levels",
        nargs="+",
        choices=VALID_THINKING,
        default=["low", "medium", "high"],
        help="Thinking levels to compare (default: low medium high).",
    )
    sp_sw.set_defaults(func=cmd_sweep)

    # topology
    sp_top = sub.add_parser("topology", help="Analyze 384D latent manifold (anisotropy, SVD rank, hubs, outliers).")
    sp_top.add_argument("--corpus", default=None, help="Optional corpus filter ('monograph' or custom corpus tag).")
    sp_top.add_argument("--k", type=int, default=8, help="Neighbors for local density estimation (default: 8).")
    sp_top.add_argument("--show", type=int, default=5, help="Number of hubs/outliers to display (default: 5).")
    sp_top.add_argument("--interpret", action="store_true", help="Send the topology report to Gemini 4 Neon.")
    sp_top.set_defaults(func=cmd_topology)

    # walk
    sp_wk = sub.add_parser("walk", help="Spherical geodesic (SLERP) walk between two concepts on S^383.")
    sp_wk.add_argument("start", help="Starting concept/phrase.")
    sp_wk.add_argument("end", help="Ending concept/phrase.")
    sp_wk.add_argument("--steps", type=int, default=6, help="Number of geodesic steps (default: 6).")
    sp_wk.add_argument("--corpus", default=None, help="Optional corpus filter.")
    sp_wk.add_argument("--narrate", action="store_true", help="Ask Gemini 4 Neon to narrate the geodesic bridge.")
    sp_wk.set_defaults(func=cmd_walk)

    # abtt
    sp_ab = sub.add_parser("abtt", help="Centered & All-But-The-Top (ABTT-1/2) bridge, PC1/PC2 & singularity audit.")
    sp_ab.add_argument("--corpus", default=None, help="Optional corpus filter.")
    sp_ab.add_argument("--extremes", type=int, default=4, help="Top/bottom extreme chunks per PC axis (default: 4).")
    sp_ab.add_argument("--interpret", action="store_true", help="Send the ABTT audit report to Gemini 4 Neon.")
    sp_ab.set_defaults(func=cmd_abtt)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
