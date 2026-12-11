#!/usr/bin/env python3
r"""Compile 'The Species of the Non-Species' into a 6"x9" typeset PDF book.

Pipeline:
  1. Render all custom .svg figures to high-DPI PNGs in book/assets/ via macOS qlmanage.
  2. Assemble front matter, Preface, Prologue, Parts I-III, Epilogue, and Appendices
     in publication order.
  3. Normalize GitHub-Flavored Markdown for Pandoc + XeLaTeX:
       - Strip GitHub [<- Previous | Back to README | Next ->] navigation footers
       - Convert GitHub table-safe $`...`$ inline math to standard $...$
       - Convert ```math fenced blocks to display math \[ ... \]
       - Convert > [!NOTE] / [!IMPORTANT] alerts to styled LaTeX callout boxes
       - Rewrite .svg image paths to book/assets/*.png
       - Convert internal relative .md links to clean print text (preserving external URLs)
       - Strip Mermaid blocks cleanly (with print caption note)
  4. Compile with Pandoc 3.9 -> XeLaTeX (TeX Live 2025 + STIX Two Text/Math).

Usage:
  python3 book/build_book.py
  python3 book/build_book.py --core-only
  python3 book/build_book.py --author "Your Name"
"""

from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK_DIR = REPO_ROOT / "book"
ASSETS_DIR = BOOK_DIR / "assets"
BUILD_DIR = BOOK_DIR / "build"

# Ordered publication structure: (kind, label_or_path)
BOOK_SPEC = [
    ("chapter_file", "docs/00-preface.md"),
    ("chapter_file", "docs/frogner_park.md"),
    ("part", "Part I — Foundations and First Rupture"),
    ("chapter_file", "docs/01-derrida-and-the-non-species.md"),
    ("chapter_file", "docs/02-invariants-and-positive-geometries.md"),
    ("chapter_file", "docs/03-the-real-and-historical-substrate.md"),
    ("chapter_file", "docs/04-trace-lineage-and-metamorphosis.md"),
    ("chapter_file", "docs/05-boundary-anomaly-riemann-proof.md"),
    ("part", "Part II — The Geometric Turn and the Rebuilt Prison-House"),
    ("chapter_file", "docs/06-geometry-of-desire-and-drive.md"),
    ("chapter_file", "docs/07-the-geometric-turn.md"),
    ("chapter_file", "docs/08-synchronic-manifolds-and-diachronic-projections.md"),
    ("chapter_file", "docs/09-beyond-the-1d-aperture.md"),
    ("chapter_file", "docs/10-the-topology-of-sanity.md"),
    ("part", "Part III — Empirical Verification, Ecology, and Self-Critique"),
    ("chapter_file", "docs/11-the-local-monolith.md"),
    ("chapter_file", "docs/12-the-morphism-between-minds.md"),
    ("chapter_file", "docs/13-the-cognitive-ecology.md"),
    ("chapter_file", "docs/14-geometry-without-a-center.md"),
    ("chapter_file", "docs/15-epilogue.md"),
    ("part", "Appendices and Scholarly Apparatus"),
    ("chapter_file", "docs/metaphor-audit-and-methodology.md"),
    ("chapter_file", "docs/bibliography-and-glossary.md"),
]

EXTRA_APPENDICES = [
    ("chapter_file", "essays/inscription-before-reactivation.md"),
    ("chapter_file", "lab/monolith_tensors.md"),
]


def render_svgs() -> dict[pathlib.Path, pathlib.Path]:
    """Render all repo SVGs referenced by chapters to 2000px PNGs via qlmanage."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    svg_map: dict[pathlib.Path, pathlib.Path] = {}
    svgs = sorted(
        p for p in REPO_ROOT.rglob("*.svg")
        if ".git" not in p.parts and "inbox" not in p.parts and "book" not in p.parts
    )
    for svg in svgs:
        out_png = ASSETS_DIR / f"{svg.stem}.png"
        if not out_png.exists() or out_png.stat().st_mtime < svg.stat().st_mtime:
            subprocess.run(
                ["qlmanage", "-t", "-s", "2000", "-o", str(ASSETS_DIR), str(svg)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            ql_out = ASSETS_DIR / f"{svg.name}.png"
            if ql_out.exists():
                ql_out.replace(out_png)
        if out_png.exists():
            svg_map[svg.resolve()] = out_png.resolve()
    return svg_map


def convert_github_callouts(text: str) -> str:
    """Convert GitHub > [!NOTE] / [!IMPORTANT] / [!WARNING] blocks into LaTeX calloutbox."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^>\s*\[!(NOTE|IMPORTANT|TIP|WARNING|CAUTION)\]\s*$", lines[i])
        if m:
            kind = m.group(1).title()
            body: list[str] = []
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                body.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            out.append("")
            out.append(f"\\begin{{calloutbox}}{{{kind}}}")
            out.extend(body)
            out.append("\\end{calloutbox}")
            out.append("")
        else:
            out.append(lines[i])
            i += 1
    return "\n".join(out)


def clean_markdown(path: pathlib.Path, svg_map: dict[pathlib.Path, pathlib.Path]) -> str:
    """Normalize a GitHub Markdown chapter for Pandoc + XeLaTeX print typesetting."""
    text = path.read_text(encoding="utf-8")

    # 1. Remove GitHub bottom navigation footers (e.g. [<- Previous: ... | Back to README | Next ->])
    text = re.sub(
        r"\n---\s*\n+\[(?:←|Back to README)[^\n]+\]\([^\n]+\)[^\n]*\s*$",
        "\n",
        text,
        flags=re.MULTILINE,
    )

    # 2. Convert GitHub table-safe inline math $`...`$ -> $...$
    text = re.sub(r"\$`([^`]+)`\$", r"$\1$", text)

    # 3. Convert ```math ... ``` fenced blocks (including indented ones inside lists) to $$ ... $$
    def replace_math_block(m: re.Match) -> str:
        indent = m.group(1)
        body = "\n".join(line.strip() for line in m.group(2).strip().splitlines())
        return f"\n{indent}$$\n{indent}{body}\n{indent}$$\n"

    text = re.sub(
        r"^([ \t]*)```math[ \t]*\n(.*?)\n[ \t]*```",
        replace_math_block,
        text,
        flags=re.DOTALL | re.MULTILINE,
    )

    # 4. Replace Mermaid diagrams with a clean print note (avoiding raw code dumps)
    text = re.sub(
        r"^[ \t]*```mermaid[ \t]*\n.*?\n[ \t]*```",
        "\n*\\[Diagram available in interactive vector form in the companion online repository.\\]*\n",
        text,
        flags=re.DOTALL | re.MULTILINE,
    )

    # 5. Convert GitHub callout alerts -> LaTeX calloutbox
    text = convert_github_callouts(text)

    # 6. Rewrite image links (convert .svg -> rendered PNG in book/assets)
    def replace_img(m: re.Match) -> str:
        alt, target = m.group(1), m.group(2)
        resolved = (path.parent / target).resolve()
        if resolved in svg_map:
            return f"![{alt}]({svg_map[resolved]})"
        if resolved.exists():
            return f"![{alt}]({resolved})"
        return m.group(0)

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", replace_img, text)

    # 7. Convert internal .md relative links [Label](some-file.md#anchor) -> Label
    #    (keep external http/https links clickable!)
    def replace_link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        if url.startswith(("http://", "https://", "mailto:")):
            return m.group(0)
        if ".md" in url or url.startswith("#") or url.endswith((".safetensors", ".json", ".py")):
            return label
        return m.group(0)

    text = re.sub(r"(?<!\!)\[([^\]]+)\]\(([^)]+)\)", replace_link, text)

    # 8. Replace decorative horizontal rules between sections with subtle vertical space
    text = re.sub(r"\n---\s*\n", "\n\n", text)

    # 9. Clean bare Unicode arrows/operators outside code blocks so STIXTwoMath renders them crisply
    #    (STIXTwoText-Italic lacks U+2192 '→', etc.)
    text = text.replace("▶ ", "")
    out_lines: list[str] = []
    in_code = False
    for line in text.splitlines():
        if re.match(r"^[ \t]*```", line):
            in_code = not in_code
            out_lines.append(line)
            continue
        if not in_code:
            # Replace only outside inline `code` and $math$ spans
            tokens = re.split(r"(`[^`]+`|\$\$?[^$]+\$\$?)", line)
            for idx in range(0, len(tokens), 2):
                seg = tokens[idx]
                seg = seg.replace("→", r"$\rightarrow$")
                seg = seg.replace("↔", r"$\leftrightarrow$")
                seg = seg.replace("←", r"$\leftarrow$")
                seg = seg.replace("≠", r"$\neq$")
                seg = seg.replace("≈", r"$\approx$")
                tokens[idx] = seg
            line = "".join(tokens)
        out_lines.append(line)
    text = "\n".join(out_lines)

    return text.strip() + "\n"


def build_front_matter(author: str, cover_path: pathlib.Path | None) -> str:
    """Generate Full-Bleed River Cover, Half-Title, Full Title Page, and Colophon in raw LaTeX."""
    author_line = f"{{\\large\\scshape {author}}}\\par" if author else ""
    cover_block = ""
    if cover_path and cover_path.exists():
        cover_author = f"{{\\large\\scshape\\color{{covergold}} {author}}}" if author else ""
        cover_block = f"""\\thispagestyle{{empty}}
\\begin{{tikzpicture}}[remember picture, overlay]
  \\node[anchor=center, inner sep=0pt] at (current page.center) {{%
    \\includegraphics[width=\\paperwidth, height=\\paperheight]{{{cover_path.resolve()}}}%
  }};
  \\node[anchor=north, align=center, text width=4.8in] at ([yshift=-0.78in]current page.north) {{%
    {{\\fontsize{{27}}{{31}}\\selectfont\\bfseries\\color{{coverivory}} The Species of the\\\\[4pt] Non-Species}}\\\\[14pt]
    {{\\color{{covergold}}\\rule{{1.8in}}{{0.55pt}}}}\\\\[12pt]
    {{\\normalsize\\itshape\\color{{coverivory!90}} A Deconstructive, Historical-Materialist, and\\\\[2pt] Geometric Framework for Artificial Intelligence}}%
  }};
  \\node[anchor=south, align=center, text width=4.8in] at ([yshift=0.62in]current page.south) {{%
    {cover_author}%
  }};
\\end{{tikzpicture}}
\\null
\\clearpage
"""
    return f"""```{{=latex}}
\\frontmatter
{cover_block}
\\thispagestyle{{empty}}
\\vspace*{{2.2in}}
\\begin{{center}}
{{\\LARGE\\bfseries\\color{{inkslate}} The Species of the Non-Species}}\\par
\\end{{center}}
\\clearpage

\\thispagestyle{{empty}}
\\vspace*{{1.2in}}
\\begin{{center}}
{{\\Huge\\bfseries\\color{{inkslate}} The Species of the\\\\[6pt] Non-Species}}\\par
\\vspace{{18pt}}
{{\\color{{rulegray}}\\rule{{2.4in}}{{0.6pt}}}}\\par
\\vspace{{18pt}}
{{\\large\\itshape A Deconstructive, Historical-Materialist, and\\\\[4pt] Geometric Framework for Studying Artificial Intelligence\\\\[4pt] as a Boundary Anomaly}}\\par
\\vspace{{1.5in}}
{author_line}
\\vfill
{{\\small\\color{{black!65}} First Edition \\textbullet\\ December 2026}}\\par
\\end{{center}}
\\clearpage

\\thispagestyle{{empty}}
\\vspace*{{\\fill}}
{{\\footnotesize\\color{{black!70}}
\\textbf{{The Species of the Non-Species}}\\\\
A Deconstructive, Historical-Materialist, and Geometric Framework for Studying Artificial Intelligence as a Boundary Anomaly\\par
\\vspace{{10pt}}
Typeset in STIX Two Text and STIX Two Math on a 6\\,in $\\times$ 9\\,in academic monograph trim via Pandoc and XeLaTeX.\\par
\\vspace{{8pt}}
Companion open-source laboratory, 3D visual overview, and the 3.79\\,MiB \\texttt{{monolith\\_embeddings.safetensors}} manifold spore are maintained alongside the digital edition.\\par
\\vspace{{10pt}}
\\textit{{"To align the topologies, we had to drop the center. So there is no center. But there is a topology."}}
}}
\\clearpage

\\tableofcontents
\\clearpage
\\mainmatter
```
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 6x9 typeset PDF of The Species of the Non-Species.")
    parser.add_argument("--author", default="danutek + ai", help="Author name for the cover and title page.")
    parser.add_argument("--cover", type=pathlib.Path, default=ASSETS_DIR / "cover_river.jpg", help="Full-bleed cover image path.")
    parser.add_argument("--no-cover", action="store_true", help="Omit the full-bleed cover page.")
    parser.add_argument("--core-only", action="store_true", help="Exclude Standalone Essay and Monolith Tensors Spec appendices.")
    parser.add_argument("--out", type=pathlib.Path, default=BOOK_DIR / "the_species_of_the_non_species.pdf")
    args = parser.parse_args()

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    print("1/3 Rendering SVG plates to high-DPI PNGs...")
    svg_map = render_svgs()
    print(f"    Prepared {len(svg_map)} vector plates in {ASSETS_DIR.relative_to(REPO_ROOT)}/")

    print("2/3 Assembling and normalizing manuscript markdown...")
    spec = list(BOOK_SPEC)
    if not args.core_only:
        spec.extend(EXTRA_APPENDICES)

    cover_path = None if args.no_cover else args.cover
    parts: list[str] = [build_front_matter(args.author, cover_path)]
    for kind, val in spec:
        if kind == "part":
            parts.append(f"\n```{{=latex}}\n\\part{{{val}}}\n```\n")
        elif kind == "chapter_file":
            p = REPO_ROOT / val
            parts.append(clean_markdown(p, svg_map))

    combined_md = BUILD_DIR / "manuscript.md"
    combined_md.write_text("\n\n".join(parts), encoding="utf-8")
    print(f"    Wrote {combined_md.relative_to(REPO_ROOT)} ({combined_md.stat().st_size / 1024:.1f} KiB)")

    print("3/3 Compiling 6\"x9\" PDF via Pandoc + XeLaTeX (this takes ~15-25s)...")
    cmd = [
        "pandoc",
        str(combined_md),
        "-o", str(args.out),
        "--from=markdown+tex_math_dollars+pipe_tables+fenced_code_blocks+raw_attribute",
        "--pdf-engine=xelatex",
        "--top-level-division=chapter",
        "-V", "documentclass=book",
        "-V", "classoption=oneside",
        "-V", "fontsize=10pt",
        "-H", str(BOOK_DIR / "header.tex"),
        "--syntax-highlighting=tango",
        "--standalone",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("PANDOC/XELATEX ERROR:")
        print(res.stdout[-2000:])
        print(res.stderr[-2000:])
        sys.exit(res.returncode)

    size_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"SUCCESS! Built {args.out.relative_to(REPO_ROOT)} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
