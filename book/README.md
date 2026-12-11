# Print & Publication Build Pipeline (`book/`)

This directory contains the reproducible **6" × 9" academic monograph** typesetting pipeline for *The Species of the Non-Species*, built with **Pandoc 3.9** and **XeLaTeX** (`STIX Two Text` + `STIX Two Math`).

## Output Artifact
* **[`the_species_of_the_non_species.pdf`](the_species_of_the_non_species.pdf)** — Complete 141-page typeset monograph (Half-Title, Title Page, Colophon, Table of Contents, Preface, Prologue, Parts I–III, Epilogue, Living Protocol & Metaphor Audits, Works Cited & Glossary, Standalone Essay, and the Monolith Tensors Engineering Specification, with all 8 high-DPI plates embedded).

## Rebuilding the PDF

```bash
# Full edition (monograph + all appendices)
python3 book/build_book.py

# Include your name on the title page
python3 book/build_book.py --author "Your Name"

# Core monograph + Living Protocol + Bibliography/Glossary only (omits Standalone Essay & Tensor Spec)
python3 book/build_book.py --core-only
```

## Pipeline Architecture
1. **`book/header.tex`** — 6" × 9" XeLaTeX book preamble (`STIX Two Text` with OldStyle numerals, `STIX Two Math`, `microtype`, `fancyhdr` running headers, `titlesec` chapter/part styling, `tcolorbox` callout boxes, compact `booktabs`/`longtable` formatting).
2. **`book/build_book.py`** — Renders all repo `.svg` figures to 2000px PNGs in `book/assets/`, strips GitHub-only navigation footers, normalizes GitHub table-safe math (`` $`...`$ ``) and fenced ` ```math ` blocks, converts `[!NOTE]` callouts into styled LaTeX boxes, routes bare Unicode arrows (`→`, `↔`, `≠`) to `STIX Two Math`, and compiles via `pandoc --pdf-engine=xelatex`.
