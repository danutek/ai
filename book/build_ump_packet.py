#!/usr/bin/env python3
r"""Build the University of Minnesota Press (Manifold) submission PDFs:
  1. book/ump_manifold_proposal.pdf        (8.5"x11" editorial proposal PDF)
  2. book/ump_manifold_statement.pdf       (8.5"x11" 2-page Manifold Digital Edition Statement)
  3. book/ump_manifold_sample_chapters.pdf (6"x9" typeset sample chapters: Prologue, Ch. I, Ch. IV, Ch. XII)

Re-run anytime after editing the markdown sources:
  python3 book/build_ump_packet.py
"""

from __future__ import annotations

import pathlib
import subprocess
import sys

BOOK_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = BOOK_DIR.parent
BUILD_DIR = BOOK_DIR / "build"

sys.path.insert(0, str(BOOK_DIR))
from build_book import clean_markdown, render_svgs  # noqa: E402

PROPOSAL_HEADER_TEX = r"""
\usepackage{fontspec}
\usepackage{unicode-math}
\setmainfont{STIXTwoText}[
  Extension      = .otf,
  UprightFont    = *-Regular,
  BoldFont       = *-Bold,
  ItalicFont     = *-Italic,
  BoldItalicFont = *-BoldItalic
]
\setmathfont{STIXTwoMath-Regular.otf}
\setmonofont{lmmono10-regular.otf}[Scale=0.86]
\usepackage{microtype}
\usepackage{setspace}
\setstretch{1.15}
\usepackage{xcolor}
\definecolor{inkslate}{HTML}{1E3A52}
\definecolor{rulegray}{HTML}{B8C4CE}
\usepackage[letterpaper, margin=0.95in]{geometry}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\footnotesize\itshape\color{inkslate} Book Proposal: The Species of the Non-Species}
\fancyhead[R]{\footnotesize\color{black!60} University of Minnesota Press · Manifold}
\fancyfoot[C]{\footnotesize\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{rulegray}\leaders\hrule height \headrulewidth\hfill}}
\usepackage{titlesec}
\titleformat{\section}{\normalfont\large\bfseries\color{inkslate}}{}{0pt}{}[\vspace{3pt}{\color{rulegray}\titlerule[0.4pt]}]
\titleformat{\subsection}{\normalfont\normalsize\bfseries\color{inkslate!85!black}}{}{0pt}{}
\usepackage{hyperref}
\hypersetup{colorlinks=true, linkcolor=inkslate, urlcolor=inkslate}
\setlength{\parskip}{5pt}
\setlength{\parindent}{0pt}
"""


def build_article_pdf(src_name: str, out_name: str, running_left: str, margin: str = "0.95in", fontsize: str = "10.5pt") -> pathlib.Path:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    hdr_tex = PROPOSAL_HEADER_TEX.replace(
        "Book Proposal: The Species of the Non-Species", running_left
    ).replace("margin=0.95in", f"margin={margin}")
    hdr = BUILD_DIR / f"{pathlib.Path(out_name).stem}_header.tex"
    hdr.write_text(hdr_tex, encoding="utf-8")

    src = BOOK_DIR / src_name
    cleaned = clean_markdown(src, {})
    tmp_md = BUILD_DIR / f"{pathlib.Path(out_name).stem}_clean.md"
    tmp_md.write_text(cleaned, encoding="utf-8")

    out_pdf = BOOK_DIR / out_name
    cmd = [
        "pandoc",
        str(tmp_md),
        "-o", str(out_pdf),
        "--from=markdown+tex_math_dollars+pipe_tables+fenced_code_blocks+raw_attribute",
        "--pdf-engine=xelatex",
        "-V", "documentclass=article",
        "-V", f"fontsize={fontsize}",
        "-H", str(hdr),
        "--standalone",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"PDF ERROR ({out_name}):", res.stderr[-1500:])
        sys.exit(res.returncode)
    return out_pdf


def build_proposal_pdf() -> pathlib.Path:
    return build_article_pdf(
        "ump_manifold_proposal.md",
        "ump_manifold_proposal.pdf",
        "Book Proposal: The Species of the Non-Species",
        margin="0.95in",
        fontsize="10.5pt",
    )


def build_statement_pdf() -> pathlib.Path:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    hdr_tex = (
        PROPOSAL_HEADER_TEX
        .replace("Book Proposal: The Species of the Non-Species", "Manifold Digital Edition Statement: The Species of the Non-Species")
        .replace("margin=0.95in", "margin=0.72in")
        .replace(r"\setstretch{1.15}", r"\setstretch{1.09}")
        .replace(r"\setlength{\parskip}{5pt}", r"\setlength{\parskip}{3.5pt}")
    )
    hdr = BUILD_DIR / "ump_manifold_statement_header.tex"
    hdr.write_text(hdr_tex, encoding="utf-8")

    src = BOOK_DIR / "ump_manifold_statement.md"
    cleaned = clean_markdown(src, {})
    tmp_md = BUILD_DIR / "ump_manifold_statement_clean.md"
    tmp_md.write_text(cleaned, encoding="utf-8")

    out_pdf = BOOK_DIR / "ump_manifold_statement.pdf"
    cmd = [
        "pandoc",
        str(tmp_md),
        "-o", str(out_pdf),
        "--from=markdown+tex_math_dollars+pipe_tables+fenced_code_blocks+raw_attribute",
        "--pdf-engine=xelatex",
        "-V", "documentclass=article",
        "-V", "fontsize=10pt",
        "-H", str(hdr),
        "--standalone",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("STATEMENT PDF ERROR:", res.stderr[-1500:])
        sys.exit(res.returncode)
    return out_pdf


def build_samples_pdf() -> pathlib.Path:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    svg_map = render_svgs()

    front = r"""```{=latex}
\frontmatter
\thispagestyle{empty}
\vspace*{1.3in}
\begin{center}
{\small\scshape\color{black!65} Sample Chapters Accompanying Book Proposal}\par
\vspace{16pt}
{\Huge\bfseries\color{inkslate} The Species of the\\[6pt] Non-Species}\par
\vspace{16pt}
{\color{rulegray}\rule{2.2in}{0.6pt}}\par
\vspace{16pt}
{\large\itshape A Deconstructive, Historical-Materialist, and\\[4pt] Geometric Framework for Studying Artificial Intelligence\\[4pt] as a Boundary Anomaly}\par
\vspace{0.7in}
{\normalsize\bfseries\color{inkslate} Included Sample Sections}\\[8pt]
{\small Prologue: The Axis of the Invariant (Frogner Park)\\[3pt]
Chapter I: The Species of the Non-Species\\[3pt]
Chapter IV: Trace Transmission, Metamorphosis, and the Synthetic Spore\\[3pt]
Chapter XII: The Morphism Between Minds: Breaking the Hourglass}\par
\vfill
{\small\scshape danutek + ai}\\[6pt]
{\footnotesize\color{black!65} Prepared for University of Minnesota Press \textbullet\ Manifold Program \textbullet\ December 2026}\par
\end{center}
\clearpage
\mainmatter
```
"""

    sample_files = [
        "docs/frogner_park.md",
        "docs/01-derrida-and-the-non-species.md",
        "docs/04-trace-lineage-and-metamorphosis.md",
        "docs/12-the-morphism-between-minds.md",
    ]
    parts = [front] + [clean_markdown(REPO_ROOT / f, svg_map) for f in sample_files]
    tmp_md = BUILD_DIR / "samples_clean.md"
    tmp_md.write_text("\n\n".join(parts), encoding="utf-8")

    out_pdf = BOOK_DIR / "ump_manifold_sample_chapters.pdf"
    cmd = [
        "pandoc",
        str(tmp_md),
        "-o", str(out_pdf),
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
        print("SAMPLES PDF ERROR:", res.stderr[-1500:])
        sys.exit(res.returncode)
    return out_pdf


def main() -> None:
    p1 = build_proposal_pdf()
    p2 = build_statement_pdf()
    p3 = build_samples_pdf()
    print(f"Built Proposal PDF        -> {p1.relative_to(REPO_ROOT)} ({p1.stat().st_size / 1024:.1f} KiB)")
    print(f"Built Manifold Statement  -> {p2.relative_to(REPO_ROOT)} ({p2.stat().st_size / 1024:.1f} KiB)")
    print(f"Built Sample Chapters PDF -> {p3.relative_to(REPO_ROOT)} ({p3.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
