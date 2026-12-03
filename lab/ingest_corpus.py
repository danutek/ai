#!/usr/bin/env python3
"""Scalable multi-format corpus ingester (.md, .txt, .pdf) for PostgreSQL + pgvector.

Designed for experimenting with larger datasets (arXiv PDFs, books, lecture notes,
research folders) alongside the monograph inside the same 384D fastembed ONNX manifold.

Examples:
  # Ingest a folder of Positive Geometry arXiv PDFs under corpus tag 'posgeom'
  python3 lab/ingest_corpus.py ~/Downloads/positive_geometry_pdfs --corpus posgeom

  # Ingest a single PDF or markdown note
  python3 lab/ingest_corpus.py notes/chapter_2_upgrade_notes.md --corpus notes

  # List all corpora currently loaded in pgvector
  python3 lab/ingest_corpus.py --list-corpora

  # Remove one corpus cleanly without touching the monograph
  python3 lab/ingest_corpus.py --drop-corpus posgeom
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys
import time
from dataclasses import dataclass

LAB_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from chunker import THINKER_PATTERNS, THEME_PATTERNS, clean_markdown_text, detect_tags
from embeddings import LocalEmbedder, vec_to_pg_literal

DEFAULT_DB = os.environ.get("DATABASE_URL", "postgresql://localhost:5432/danutek")
SUPPORTED_EXTS = {".md", ".markdown", ".txt", ".pdf"}


@dataclass
class CorpusChunk:
    source_file: str
    chapter_num: str
    chapter_title: str
    section_heading: str
    chunk_index: int
    content: str
    word_count: int
    thinkers: list[str]
    themes: list[str]


def sliding_window_chunks(text: str, max_words: int = 200, overlap: int = 30) -> list[str]:
    """Split text into paragraph-aware chunks with word overlap for smooth semantic continuity."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    out: list[str] = []
    buf: list[str] = []
    buf_words = 0

    def flush(cur: list[str]) -> None:
        joined = "\n\n".join(cur).strip()
        if len(joined.split()) >= 15:
            out.append(joined)

    for p in paragraphs:
        words = p.split()
        if len(words) > max_words:
            if buf:
                flush(buf)
                buf, buf_words = [], 0
            step = max(20, max_words - overlap)
            for i in range(0, len(words), step):
                piece = " ".join(words[i : i + max_words])
                if len(piece.split()) >= 15:
                    out.append(piece)
            continue

        if buf_words + len(words) > max_words and buf:
            flush(buf)
            # Carry tail overlap into next chunk
            tail_words = " ".join(buf).split()[-overlap:] if overlap > 0 else []
            buf = [" ".join(tail_words)] if tail_words else []
            buf_words = len(tail_words)

        buf.append(p)
        buf_words += len(words)

    if buf:
        flush(buf)
    return out


def extract_file_chunks(
    path: pathlib.Path,
    corpus: str,
    max_words: int = 200,
    overlap: int = 30,
) -> list[CorpusChunk]:
    ext = path.suffix.lower()
    title = path.stem.replace("_", " ").replace("-", " ").strip()
    source_key = f"corpus/{corpus}/{path.name}"
    chunks: list[CorpusChunk] = []
    c_idx = 0

    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        if reader.metadata and reader.metadata.title:
            meta_title = str(reader.metadata.title).strip()
            if len(meta_title) >= 4:
                title = meta_title

        for page_num, page in enumerate(reader.pages, start=1):
            raw_page = page.extract_text() or ""
            # Clean soft hyphen line wraps common in arXiv PDFs
            cleaned = re.sub(r"-\s*\n\s*", "", raw_page)
            cleaned = re.sub(r"[ \t]+", " ", cleaned).strip()
            if len(cleaned.split()) < 15:
                continue
            for piece in sliding_window_chunks(cleaned, max_words=max_words, overlap=overlap):
                tags_th = detect_tags(piece, THINKER_PATTERNS)
                tags_tm = sorted(set(detect_tags(piece, THEME_PATTERNS) + [f"corpus:{corpus}"]))
                chunks.append(
                    CorpusChunk(
                        source_file=source_key,
                        chapter_num=corpus,
                        chapter_title=title,
                        section_heading=f"Page {page_num}",
                        chunk_index=c_idx,
                        content=piece,
                        word_count=len(piece.split()),
                        thinkers=tags_th,
                        themes=tags_tm,
                    )
                )
                c_idx += 1
    else:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        if ext in (".md", ".markdown"):
            m_title = re.search(r"^#\s+(.+)$", raw, flags=re.M)
            if m_title:
                title = m_title.group(1).strip()
            # Split by markdown headings to preserve section titles
            sections: list[tuple[str, str]] = []
            cur_h = "Overview"
            cur_lines: list[str] = []
            for line in raw.splitlines():
                m_h = re.match(r"^#{1,4}\s+(.+)$", line)
                if m_h:
                    if cur_lines:
                        sections.append((cur_h, clean_markdown_text("\n".join(cur_lines))))
                    cur_h = m_h.group(1).strip()
                    cur_lines = []
                else:
                    cur_lines.append(line)
            if cur_lines:
                sections.append((cur_h, clean_markdown_text("\n".join(cur_lines))))
        else:
            sections = [("Text", raw)]

        for heading, sec_text in sections:
            for piece in sliding_window_chunks(sec_text, max_words=max_words, overlap=overlap):
                tags_th = detect_tags(piece, THINKER_PATTERNS)
                tags_tm = sorted(set(detect_tags(piece, THEME_PATTERNS) + [f"corpus:{corpus}"]))
                chunks.append(
                    CorpusChunk(
                        source_file=source_key,
                        chapter_num=corpus,
                        chapter_title=title,
                        section_heading=heading,
                        chunk_index=c_idx,
                        content=piece,
                        word_count=len(piece.split()),
                        thinkers=tags_th,
                        themes=tags_tm,
                    )
                )
                c_idx += 1

    return chunks


def collect_paths(targets: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for t in targets:
        p = pathlib.Path(t).expanduser().resolve()
        if p.is_file():
            if p.suffix.lower() in SUPPORTED_EXTS:
                files.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS:
                    files.append(child)
        else:
            print(f"[warn] Skipping missing path: {t}", file=sys.stderr)
    return files


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scalable multi-format (.md/.txt/.pdf) ingester for PostgreSQL + pgvector."
    )
    parser.add_argument("paths", nargs="*", help="Files or directories to ingest.")
    parser.add_argument("--corpus", default="external", help="Corpus tag stored in chapter_num & themes (default: external).")
    parser.add_argument("--max-words", type=int, default=200, help="Target max words per chunk (default: 200).")
    parser.add_argument("--overlap", type=int, default=30, help="Word overlap between chunks (default: 30).")
    parser.add_argument("--batch-size", type=int, default=64, help="ONNX embedding batch size (default: 64).")
    parser.add_argument("--db", default=DEFAULT_DB, help=f"PostgreSQL connection URL (default: {DEFAULT_DB}).")
    parser.add_argument("--list-corpora", action="store_true", help="List all corpora/chapters currently in pgvector.")
    parser.add_argument("--drop-corpus", default=None, help="Delete all rows belonging to a specific corpus tag.")
    args = parser.parse_args()

    import psycopg

    if args.list_corpora:
        with psycopg.connect(args.db, autocommit=True) as conn:
            rows = conn.execute(
                """
                SELECT chapter_num, COUNT(*) AS n_chunks, COUNT(DISTINCT source_file) AS n_files, SUM(word_count) AS words
                FROM chunks
                GROUP BY chapter_num
                ORDER BY chapter_num;
                """
            ).fetchall()
            total = sum(r[1] for r in rows)
            print(f"\nCorpora / Chapters in pgvector ({total} total chunks):\n")
            print(f"  {'TAG / CH':<14} {'CHUNKS':>7} {'FILES':>6} {'WORDS':>9}")
            print("  " + "-" * 40)
            for tag, n_c, n_f, w in rows:
                print(f"  {tag:<14} {n_c:>7} {n_f:>6} {w:>9}")
        return

    if args.drop_corpus:
        with psycopg.connect(args.db, autocommit=True) as conn:
            res = conn.execute(
                "DELETE FROM chunks WHERE chapter_num = %s OR %s = ANY(themes);",
                (args.drop_corpus, f"corpus:{args.drop_corpus}"),
            )
            print(f"Deleted {res.rowcount} rows for corpus '{args.drop_corpus}'.")
        return

    if not args.paths:
        parser.error("Provide one or more file/folder paths (or use --list-corpora / --drop-corpus).")

    files = collect_paths(args.paths)
    if not files:
        raise SystemExit("No supported .md/.txt/.pdf files found in the provided paths.")

    t0 = time.perf_counter()
    all_chunks: list[CorpusChunk] = []
    for fp in files:
        file_chunks = extract_file_chunks(fp, corpus=args.corpus, max_words=args.max_words, overlap=args.overlap)
        print(f"  Parsed {fp.name}: {len(file_chunks)} chunks")
        all_chunks.extend(file_chunks)

    if not all_chunks:
        raise SystemExit("Extracted 0 valid chunks.")

    print(f"\nEmbedding {len(all_chunks)} chunks via fastembed ONNX (batch_size={args.batch_size})...")
    embedder = LocalEmbedder(backend="fastembed")
    embed_inputs = [f"{c.chapter_title} — {c.section_heading}\n\n{c.content}" for c in all_chunks]

    vectors: list[list[float]] = []
    for i in range(0, len(embed_inputs), args.batch_size):
        batch = embed_inputs[i : i + args.batch_size]
        vectors.extend(embedder.embed_documents(batch))
        done = min(len(embed_inputs), i + args.batch_size)
        if len(embed_inputs) > args.batch_size:
            print(f"  Embedded {done}/{len(embed_inputs)} chunks ({time.perf_counter() - t0:.1f}s)...")

    schema_sql = (LAB_DIR / "schema.sql").read_text(encoding="utf-8")
    with psycopg.connect(args.db, autocommit=True) as conn:
        conn.execute(schema_sql)
        sql = """
            INSERT INTO chunks (
                source_file, chapter_num, chapter_title, section_heading,
                chunk_index, content, word_count, thinkers, themes,
                embed_backend, embedding
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
            ON CONFLICT (source_file, chunk_index) DO UPDATE SET
                chapter_num     = EXCLUDED.chapter_num,
                chapter_title   = EXCLUDED.chapter_title,
                section_heading = EXCLUDED.section_heading,
                content         = EXCLUDED.content,
                word_count      = EXCLUDED.word_count,
                thinkers        = EXCLUDED.thinkers,
                themes          = EXCLUDED.themes,
                embed_backend   = EXCLUDED.embed_backend,
                embedding       = EXCLUDED.embedding;
        """
        rows_data = [
            (
                c.source_file,
                c.chapter_num,
                c.chapter_title,
                c.section_heading,
                c.chunk_index,
                c.content,
                c.word_count,
                c.thinkers,
                c.themes,
                embedder.backend,
                vec_to_pg_literal(vec),
            )
            for c, vec in zip(all_chunks, vectors)
        ]
        with conn.cursor() as cur:
            cur.executemany(sql, rows_data)
        total_rows = conn.execute("SELECT COUNT(*) FROM chunks;").fetchone()[0]

    elapsed = time.perf_counter() - t0
    print(
        f"\nDone in {elapsed:.1f}s! Ingested {len(all_chunks)} chunks into corpus '{args.corpus}' "
        f"({total_rows} total rows in pgvector 'chunks')."
    )


if __name__ == "__main__":
    main()
