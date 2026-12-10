#!/usr/bin/env python3
"""Export PostgreSQL + pgvector embeddings to a spec-compliant .safetensors file.

Writes a zero-copy, SHA-256-verifiable Hugging Face .safetensors container holding:
  - embeddings           : float32 [N, D]  (all rows ordered by id)
  - chunk_ids            : int64   [N]     (Postgres primary keys)
  - monograph_embeddings : float32 [M, D]  (monograph docs/ & essays/ subset, if present)
  - monograph_ids        : int64   [M]
  - external_embeddings  : float32 [E, D]  (ingested external corpora e.g. posgeom, if present)
  - external_ids         : int64   [E]

Also writes a companion JSON sidecar (<out>.meta.json) mapping row indices to
chapter/section metadata so the tensor file can be used completely offline
(in NumPy, PyTorch, JAX, or Blender) without a running PostgreSQL server.

Examples:
  # Export public.chunks to lab/monolith_embeddings.safetensors
  python3 lab/export_safetensors.py

  # Export including full chunk prose in the companion sidecar
  python3 lab/export_safetensors.py --include-text

  # Inspect an exported .safetensors file (no Postgres needed)
  python3 lab/export_safetensors.py --inspect lab/monolith_embeddings.safetensors
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import struct
from typing import Any

import numpy as np

DEFAULT_DB = os.environ.get("DATABASE_URL", "postgresql://localhost:5432/danutek")
DEFAULT_OUT = pathlib.Path(__file__).resolve().parent / "monolith_embeddings.safetensors"

_NUMPY_TO_ST_DTYPE = {
    np.dtype("float32"): "F32",
    np.dtype("float64"): "F64",
    np.dtype("float16"): "F16",
    np.dtype("int64"): "I64",
    np.dtype("int32"): "I32",
    np.dtype("int16"): "I16",
    np.dtype("int8"): "I8",
    np.dtype("uint8"): "U8",
}
_ST_TO_NUMPY_DTYPE = {v: k for k, v in _NUMPY_TO_ST_DTYPE.items()}


def save_safetensors(
    tensors: dict[str, np.ndarray],
    path: pathlib.Path,
    metadata: dict[str, str] | None = None,
) -> str:
    """Write a Hugging Face spec-compliant .safetensors file and return its SHA-256."""
    header: dict[str, Any] = {}
    if metadata:
        header["__metadata__"] = {str(k): str(v) for k, v in metadata.items()}

    raw_chunks: list[bytes] = []
    offset = 0
    for name in sorted(tensors.keys()):
        arr = np.ascontiguousarray(tensors[name])
        if arr.dtype.byteorder == ">":
            arr = arr.byteswap().view(arr.dtype.newbyteorder("<"))
        st_dtype = _NUMPY_TO_ST_DTYPE.get(arr.dtype)
        if st_dtype is None:
            raise ValueError(f"Unsupported dtype {arr.dtype} for tensor '{name}'")
        raw = arr.tobytes(order="C")
        end = offset + len(raw)
        header[name] = {
            "dtype": st_dtype,
            "shape": list(arr.shape),
            "data_offsets": [offset, end],
        }
        raw_chunks.append(raw)
        offset = end

    header_bytes = json.dumps(header, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    # Pad header with spaces to 8-byte alignment (matches official safetensors writer)
    pad = (-len(header_bytes)) % 8
    if pad:
        header_bytes += b" " * pad

    path.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    with open(path, "wb") as f:
        prefix = struct.pack("<Q", len(header_bytes))
        f.write(prefix)
        h.update(prefix)
        f.write(header_bytes)
        h.update(header_bytes)
        for chunk in raw_chunks:
            f.write(chunk)
            h.update(chunk)

    return h.hexdigest()


def load_safetensors(path: pathlib.Path) -> tuple[dict[str, np.ndarray], dict[str, str]]:
    """Read a .safetensors file into NumPy arrays + __metadata__ dict."""
    with open(path, "rb") as f:
        header_len = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(header_len).decode("utf-8"))
        data_start = 8 + header_len
        buf = f.read()

    metadata = header.pop("__metadata__", {})
    tensors: dict[str, np.ndarray] = {}
    for name, info in header.items():
        dtype = _ST_TO_NUMPY_DTYPE[info["dtype"]].newbyteorder("<")
        start, end = info["data_offsets"]
        arr = np.frombuffer(buf, dtype=dtype, count=(end - start) // dtype.itemsize, offset=start)
        tensors[name] = arr.reshape(info["shape"]).copy()
    return tensors, metadata


def parse_pgvector(vec_text: str) -> list[float]:
    return [float(x) for x in vec_text.strip("[]").split(",")]


def inspect_file(path: pathlib.Path) -> None:
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    size_mb = path.stat().st_size / (1024 * 1024)
    tensors, meta = load_safetensors(path)
    print(f"File: {path} ({size_mb:.2f} MB)")
    print(f"SHA-256: {sha}")
    if meta:
        print("Metadata:")
        for k, v in meta.items():
            print(f"  {k}: {v}")
    print("Tensors:")
    for name, arr in tensors.items():
        extra = ""
        if arr.ndim == 2 and np.issubdtype(arr.dtype, np.floating):
            norms = np.linalg.norm(arr, axis=1)
            extra = f" | L2 norm mean={norms.mean():.4f} (min={norms.min():.4f}, max={norms.max():.4f})"
        print(f"  {name:22s} shape={str(list(arr.shape)):14s} dtype={str(arr.dtype):8s}{extra}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Postgres pgvector embeddings to .safetensors.")
    parser.add_argument("--db", default=DEFAULT_DB, help=f"PostgreSQL URL (default: {DEFAULT_DB})")
    parser.add_argument("--out", type=pathlib.Path, default=DEFAULT_OUT, help=f"Output .safetensors path (default: {DEFAULT_OUT})")
    parser.add_argument("--include-text", action="store_true", help="Include full chunk text in the companion .meta.json sidecar.")
    parser.add_argument("--no-sidecar", action="store_true", help="Skip writing the companion .meta.json sidecar.")
    parser.add_argument("--inspect", type=pathlib.Path, help="Inspect an existing .safetensors file and exit.")
    args = parser.parse_args()

    if args.inspect:
        inspect_file(args.inspect)
        return

    import psycopg

    with psycopg.connect(args.db) as conn:
        rows = conn.execute(
            """
            SELECT id, source_file, chapter_num, chapter_title, section_heading,
                   chunk_index, content, word_count, thinkers, themes,
                   embed_backend, embedding::text
            FROM chunks
            ORDER BY id ASC
            """
        ).fetchall()

    if not rows:
        raise SystemExit("No rows found in public.chunks.")

    ids = np.array([r[0] for r in rows], dtype=np.int64)
    embeddings = np.array([parse_pgvector(r[11]) for r in rows], dtype=np.float32)

    is_monograph = np.array(
        [r[1].startswith(("docs/", "essays/")) or r[1] == "README.md" for r in rows],
        dtype=bool,
    )

    tensors: dict[str, np.ndarray] = {
        "embeddings": embeddings,
        "chunk_ids": ids,
    }
    if is_monograph.any():
        tensors["monograph_embeddings"] = embeddings[is_monograph]
        tensors["monograph_ids"] = ids[is_monograph]
    if (~is_monograph).any():
        tensors["external_embeddings"] = embeddings[~is_monograph]
        tensors["external_ids"] = ids[~is_monograph]

    backends = sorted({r[10] for r in rows})
    metadata = {
        "format": "monolith-embeddings-v1",
        "source_table": "public.chunks",
        "embed_backend": ",".join(backends),
        "dims": str(embeddings.shape[1]),
        "total_rows": str(len(rows)),
        "monograph_rows": str(int(is_monograph.sum())),
        "external_rows": str(int((~is_monograph).sum())),
        "exported_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }

    sha = save_safetensors(tensors, args.out, metadata=metadata)
    print(f"Exported {len(rows)} vectors ({embeddings.shape[1]}D) -> {args.out}")
    print(f"SHA-256: {sha}")

    if not args.no_sidecar:
        sidecar_path = args.out.with_suffix(".meta.json")
        records = []
        for idx, r in enumerate(rows):
            rec: dict[str, Any] = {
                "row_index": idx,
                "id": r[0],
                "source_file": r[1],
                "chapter_num": r[2],
                "chapter_title": r[3],
                "section_heading": r[4],
                "chunk_index": r[5],
                "word_count": r[7],
                "thinkers": list(r[8] or []),
                "themes": list(r[9] or []),
                "embed_backend": r[10],
            }
            if args.include_text:
                rec["content"] = r[6]
            records.append(rec)
        sidecar_path.write_text(
            json.dumps({"metadata": metadata, "sha256": sha, "rows": records}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"Wrote companion metadata -> {sidecar_path}")

    print()
    inspect_file(args.out)


if __name__ == "__main__":
    main()
