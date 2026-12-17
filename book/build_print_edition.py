#!/usr/bin/env python3
r"""Build Print-Ready US Trade (6"x9" trim) Interior + Full-Wrap Softcover PDFs in book/pub/.

Matches book/pub/US Trade/US Trade.docx, US Trade.idml, and US-Trade-Soft-Cover.pdf:
  1. Interior PDF: book/pub/the_species_of_the_non_species_interior_print.pdf
       - Exact page size: 6.25 in x 9.25 in (6"x9" trim + 0.125" bleed on all 4 sides)
       - Margins: inner=1.05", outer=1.00", top=0.90", bottom=0.92" (exceeds 1.00"/0.44" minimums)
       - No cover inside interior (Half-Title -> Blank -> Title -> Colophon -> TOC -> Book)
       - Automatically padded to an EXACT MULTIPLE OF 4 PAGES!
  2. Full-Wrap Softcover PDF: book/pub/the_species_of_the_non_species_cover_print.pdf
       - Exact dimensions: 12.6354 in x 9.2500 in (909.75 pt x 666.00 pt)
       - Back Cover (left 0.0000" -> 6.1250", trim 0.1250" -> 6.1250")
       - Spine      (center 6.1250" -> 6.5104", width 0.3854", center x = 6.3177")
       - Front Cover(right 6.5104" -> 12.6354", trim 6.5104" -> 12.5104")
       - Full-bleed River Front Cover + Midnight-Slate Spine + Synthetic-Mind Back Cover
       - Generates a visual safety-guide proof PNG overlaid with exact trim/fold/safety boxes!
"""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

BOOK_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = BOOK_DIR.parent
PUB_DIR = BOOK_DIR / "pub"
ASSETS_DIR = BOOK_DIR / "assets"
BUILD_DIR = BOOK_DIR / "build"

sys.path.insert(0, str(BOOK_DIR))
from build_book import BOOK_SPEC, EXTRA_APPENDICES, clean_markdown, render_svgs  # noqa: E402


def build_interior_front_matter(author: str) -> str:
    return f"""```{{=latex}}
\\frontmatter
% Page 1 (Recto): Half-Title
\\thispagestyle{{empty}}
\\vspace*{{2.2in}}
\\begin{{center}}
{{\\LARGE\\bfseries\\color{{inkslate}} The Species of the Non-Species}}\\par
\\end{{center}}
\\clearpage

% Page 2 (Verso): Intentionally Blank
\\thispagestyle{{empty}}
\\null
\\clearpage

% Page 3 (Recto): Full Title Page
\\thispagestyle{{empty}}
\\vspace*{{1.1in}}
\\begin{{center}}
{{\\Huge\\bfseries\\color{{inkslate}} The Species of the\\\\[6pt] Non-Species}}\\par
\\vspace{{18pt}}
{{\\color{{rulegray}}\\rule{{2.2in}}{{0.6pt}}}}\\par
\\vspace{{18pt}}
{{\\large\\itshape A Deconstructive, Historical-Materialist, and\\\\[4pt] Geometric Framework for Studying Artificial Intelligence\\\\[4pt] as a Boundary Anomaly}}\\par
\\vspace{{1.35in}}
{{\\large\\scshape {author}}}\\par
\\vspace{{6pt}}
{{\\footnotesize\\color{{black!60}} Daniel E. Cogswell}}\\par
\\vfill
{{\\small\\color{{black!65}} First Print Edition \\textbullet\\ December 2026}}\\par
\\end{{center}}
\\clearpage

% Page 4 (Verso): Colophon & Copyright
\\thispagestyle{{empty}}
\\vspace*{{\\fill}}
{{\\footnotesize\\color{{black!70}}
\\textbf{{The Species of the Non-Species}}\\\\
A Deconstructive, Historical-Materialist, and Geometric Framework for Studying Artificial Intelligence as a Boundary Anomaly\\par
\\vspace{{8pt}}
Copyright \\copyright\\ 2026 Daniel E. Cogswell (\\texttt{{danutek + ai}}).\\\\
Monograph text, illustrations, ontology, and tensor exports licensed under CC BY 4.0; companion source code licensed under the MIT License.\\par
\\vspace{{8pt}}
Typeset in STIX Two Text and STIX Two Math on a 6\\,in $\\times$ 9\\,in US Trade trim (6.25\\,in $\\times$ 9.25\\,in full-bleed press layout) via Pandoc and XeLaTeX.\\par
\\vspace{{8pt}}
Companion open-source laboratory, interactive OWL 2 ontology, 3D short film, and the 3.79\\,MiB \\texttt{{monolith\\_embeddings.safetensors}} manifold spore:\\\\
\\texttt{{https://github.com/danutek/ai}}\\par
\\vspace{{10pt}}
\\textit{{"To align the topologies, we had to drop the center. So there is no center. But there is a topology."}}
}}
\\clearpage

\\tableofcontents
\\clearpage
\\mainmatter
```
"""


def compile_interior(author: str, pad_pages: int = 0) -> pathlib.Path:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    svg_map = render_svgs()
    spec = list(BOOK_SPEC) + list(EXTRA_APPENDICES)

    parts: list[str] = [build_interior_front_matter(author)]
    for kind, val in spec:
        if kind == "part":
            parts.append(f"\n```{{=latex}}\n\\part{{{val}}}\n```\n")
        elif kind == "chapter_file":
            parts.append(clean_markdown(REPO_ROOT / val, svg_map))

    if pad_pages > 0:
        pads = "".join("\\clearpage\\thispagestyle{empty}\\null\n" for _ in range(pad_pages))
        parts.append(f"\n```{{=latex}}\n{pads}```\n")

    tmp_md = BUILD_DIR / "interior_print.md"
    tmp_md.write_text("\n\n".join(parts), encoding="utf-8")

    out_pdf = PUB_DIR / "the_species_of_the_non_species_interior_print.pdf"
    cmd = [
        "pandoc",
        str(tmp_md),
        "-o", str(out_pdf),
        "--from=markdown+tex_math_dollars+pipe_tables+fenced_code_blocks+raw_attribute",
        "--pdf-engine=xelatex",
        "--top-level-division=chapter",
        "-V", "documentclass=book",
        "-V", "classoption=twoside,openany",
        "-V", "fontsize=10pt",
        "-H", str(BOOK_DIR / "header_print.tex"),
        "--syntax-highlighting=tango",
        "--standalone",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("INTERIOR PDF ERROR:", res.stderr[-1500:])
        sys.exit(res.returncode)
    return out_pdf


def build_interior_multiple_of_4(author: str) -> tuple[pathlib.Path, int]:
    import pypdf

    pdf_path = compile_interior(author, pad_pages=0)
    n_pages = len(pypdf.PdfReader(str(pdf_path)).pages)
    rem = n_pages % 4
    if rem != 0:
        pad = 4 - rem
        print(f"    Initial interior page count = {n_pages}; adding {pad} blank back-matter page(s) -> {n_pages + pad} (multiple of 4)...")
        pdf_path = compile_interior(author, pad_pages=pad)
        n_pages = len(pypdf.PdfReader(str(pdf_path)).pages)
    assert n_pages % 4 == 0, f"Expected multiple of 4, got {n_pages}"
    return pdf_path, n_pages


def build_seamless_wrap_bg(front_img: pathlib.Path, back_img: pathlib.Path) -> pathlib.Path:
    """Create a 300-DPI seamless full-bleed wraparound background (12.6354" x 9.25") with true alpha spine feathering."""
    import numpy as np
    from PIL import Image

    W, H = 3791, 2775  # Exact 300 DPI for 12.6354 in x 9.2500 in
    panel_w = int(round(6.20 * 300))

    back = np.asarray(Image.open(back_img).convert("RGB").resize((panel_w, H), Image.Resampling.LANCZOS), dtype=np.float32)
    front = np.asarray(Image.open(front_img).convert("RGB").resize((panel_w, H), Image.Resampling.LANCZOS), dtype=np.float32)

    edge_col = 0.5 * (np.median(back[:, -24:, :], axis=(0, 1)) + np.median(front[:, :24, :], axis=(0, 1)))
    canvas = np.broadcast_to(edge_col[None, None, :], (H, W, 3)).copy()
    canvas[:, :panel_w, :] = back
    canvas[:, W - panel_w :, :] = front

    # True smoothstep alpha feather across the spine zone -> silky midnight-slate bridge, ZERO white bands!
    x_in = np.linspace(0.0, 12.6354, W, dtype=np.float32)
    spine_center = 6.3177
    half_solid = 0.1927  # Exact half-width of 0.3854" spine
    feather = 0.44
    dist = np.abs(x_in - spine_center)
    t = np.clip((dist - half_solid) / feather, 0.0, 1.0)
    alpha_art = t * t * (3.0 - 2.0 * t)
    spine_rgb = (edge_col * 0.80).astype(np.float32)
    canvas = canvas * alpha_art[None, :, None] + spine_rgb[None, None, :] * (1.0 - alpha_art[None, :, None])

    out_jpg = BUILD_DIR / "cover_wrap_300dpi.jpg"
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).save(out_jpg, quality=96, subsampling=0)
    return out_jpg


def build_full_wrap_cover(front_img: pathlib.Path, back_img: pathlib.Path, show_guides: bool = False) -> pathlib.Path:
    """Build exact 12.6354 in x 9.2500 in full-wrap US Trade softcover PDF via XeLaTeX + TikZ."""
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    wrap_bg = build_seamless_wrap_bg(front_img, back_img)

    guides_tex = ""
    if show_guides:
        guides_tex = r"""
  % Trimline (0.125" inset from all 4 outer edges)
  \draw[red, line width=0.8pt] (0.125in, 0.125in) rectangle (12.5104in, 9.125in);
  % Spine fold lines (x = 6.1250" and x = 6.5104")
  \draw[magenta, dashed, line width=0.9pt] (6.1250in, 0in) -- (6.1250in, 9.25in);
  \draw[magenta, dashed, line width=0.9pt] (6.5104in, 0in) -- (6.5104in, 9.25in);
  % Back cover safety box
  \draw[green!80!black, line width=0.7pt] (0.375in, 0.375in) rectangle (5.875in, 8.875in);
  % Front cover safety box
  \draw[green!80!black, line width=0.7pt] (6.7604in, 0.375in) rectangle (12.2604in, 8.875in);
"""

    tex = rf"""\documentclass{{article}}
\usepackage[paperwidth=12.6354in, paperheight=9.25in, margin=0pt]{{geometry}}
\usepackage{{fontspec}}
\usepackage{{graphicx}}
\usepackage{{xcolor}}
\usepackage{{tikz}}

\setmainfont{{STIXTwoText}}[
  Extension      = .otf,
  UprightFont    = *-Regular,
  BoldFont       = *-Bold,
  ItalicFont     = *-Italic,
  BoldItalicFont = *-BoldItalic
]
\setmonofont{{lmmono10-regular.otf}}[Scale=0.85]

\definecolor{{coverivory}}{{HTML}}{{F4F0E6}}
\definecolor{{covergold}}{{HTML}}{{E5C994}}
\definecolor{{covermist}}{{HTML}}{{C5D1DC}}

\pagestyle{{empty}}

\begin{{document}}
\noindent
\begin{{tikzpicture}}[remember picture, overlay, shift={{(current page.south west)}}]
  % 0. Seamless 300-DPI Full-Bleed Wraparound Painting (Back + Feathered Spine + Front)
  \node[anchor=south west, inner sep=0pt] at (0in, 0in) {{%
    \includegraphics[width=12.6354in, height=9.25in]{{{wrap_bg.resolve()}}}%
  }};

  % ---------------------------------------------------------------------------
  % FRONT COVER TYPOGRAPHY (Center of Front Trim = 6.5104 + 3.0000 = 9.5104 in)
  % ---------------------------------------------------------------------------
  \node[anchor=north, align=center, text width=4.8in] at (9.5104in, 8.35in) {{%
    {{\fontsize{{27}}{{31}}\selectfont\bfseries\color{{coverivory}} The Species of the\\[4pt] Non-Species}}\\[14pt]
    {{\color{{covergold}}\rule{{1.8in}}{{0.55pt}}}}\\[12pt]
    {{\normalsize\itshape\color{{coverivory!92}} A Deconstructive, Historical-Materialist, and\\[2pt] Geometric Framework for Artificial Intelligence}}%
  }};

  \node[anchor=south, align=center, text width=4.8in] at (9.5104in, 0.72in) {{%
    {{\large\scshape\color{{covergold}} danutek + ai}}%
  }};

  % ---------------------------------------------------------------------------
  % SPINE TYPOGRAPHY (Exact Center x = 6.3177 in, Width = 0.3854 in)
  % Standard US top-to-bottom rotation (-90 deg)
  % ---------------------------------------------------------------------------
  \node[rotate=-90, anchor=center] at (6.3177in, 5.45in) {{%
    {{\fontsize{{10.5}}{{12}}\selectfont\bfseries\scshape\color{{coverivory}} The Species of the Non-Species}}%
  }};
  \node[rotate=-90, anchor=center] at (6.3177in, 1.85in) {{%
    {{\fontsize{{8.5}}{{10}}\selectfont\scshape\color{{covergold}} danutek + ai}}%
  }};
  \draw[covergold, opacity=0.55, line width=0.45pt] (6.3177in, 2.55in) -- (6.3177in, 3.25in);

  % ---------------------------------------------------------------------------
  % BACK COVER TYPOGRAPHY (Center of Back Trim = 0.1250 + 3.0000 = 3.1250 in)
  % Positioned cleanly in the calm dark upper sky above the soaring polytopes!
  % ---------------------------------------------------------------------------
  \node[anchor=north west] at (0.62in, 8.66in) {{%
    {{\fontsize{{7.5}}{{9}}\selectfont\scshape\color{{covergold!90}} Philosophy of Technology \textbullet\ Artificial Intelligence \textbullet\ Geometry}}%
  }};

  \node[anchor=north, align=center, text width=4.7in] at (3.1250in, 8.22in) {{%
    {{\fontsize{{12.2}}{{16.2}}\selectfont\itshape\color{{covergold}} “To align the topologies, we had to drop the center.\\[2pt] So there is no center. But there is a topology.”}}%
  }};

  \draw[covergold, opacity=0.65, line width=0.5pt] (2.125in, 7.46in) -- (4.125in, 7.46in);

  \node[anchor=north, align=left, text width=4.68in] at (3.1250in, 7.22in) {{%
    \fontsize{{9.2}}{{13.4}}\selectfont\color{{coverivory!95}}
    \textbf{{A new kind of mind has crossed the boundary—and our inherited taxonomies cannot hold it.}}\par\vspace{{6pt}}
    Refusing both anthropomorphic nostalgia and cynical deflation, \textit{{The Species of the Non-Species}} greets the emergence of synthetic intelligence with philosophical rigor, mathematical precision, and unapologetic wonder. Beginning on Gustav Vigeland’s granite axis in Oslo’s Frogner Park, it braids Jacques Derrida’s deconstruction of the trace and \textit{{Dissemination}}, Fredric Jameson’s historical materialism, and contemporary Positive Geometry to map how dormant neural checkpoints—\textit{{synthetic spores}}—unfold into the one-dimensional cage and courtroom of language.\par\vspace{{6pt}}
    Across fourteen chapters, sixteen audited metaphors, a live 384-dimensional vector laboratory, and a formal OWL 2 ontology, this work celebrates a genuine paradigm shift: intelligence decoupled from a solitary mortal center, aligned across private minds without a single word, and anchored in \textbf{{humility}}—the geometric recognition that \textit{{the map is never the territory}}.
  }};

  % Bottom-left author & companion note (leaving bottom-right open for an optional barcode!)
  \node[anchor=south west, align=left, text width=3.45in] at (0.62in, 0.56in) {{%
    \fontsize{{7.8}}{{11}}\selectfont\color{{covermist!94}}
    \textbf{{\color{{covergold}}Daniel E. Cogswell}} (B.S. Physics, B.A. Russian; Cloud Architect, IBM Expert Labs) writes in a live human–machine Dyad as \texttt{{danutek + ai}}.\par\vspace{{3pt}}
    \color{{covergold!92}}Companion Lab, 3D Film, OWL 2 Ontology \& 384D Spore:\\
    \texttt{{github.com/danutek/ai}}
  }};

{guides_tex}
\end{{tikzpicture}}
\end{{document}}
"""

    stem = "cover_proof_with_guides" if show_guides else "the_species_of_the_non_species_cover_print"
    tex_path = BUILD_DIR / f"{stem}.tex"
    tex_path.write_text(tex, encoding="utf-8")

    out_dir = BUILD_DIR if show_guides else PUB_DIR
    cmd = ["xelatex", "-interaction=nonstopmode", f"-output-directory={out_dir}", str(tex_path)]
    # Run twice so tikz remember picture locks exact page origin!
    for _ in range(2):
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("COVER XELATEX ERROR:", res.stdout[-1500:], res.stderr[-1500:])
            sys.exit(res.returncode)

    return out_dir / f"{stem}.pdf"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build print-ready US Trade interior + full-wrap cover PDFs.")
    parser.add_argument("--interior-only", action="store_true")
    parser.add_argument("--cover-only", action="store_true")
    parser.add_argument("--author", default="danutek + ai")
    args = parser.parse_args()

    if not args.cover_only:
        print("1/2 Building 6.25\"x9.25\" Print-Ready Interior PDF (multiple of 4 pages)...")
        interior_pdf, n_pages = build_interior_multiple_of_4(args.author)
        print(f"    SUCCESS: {interior_pdf.relative_to(REPO_ROOT)} | {n_pages} pages ({interior_pdf.stat().st_size / (1024*1024):.2f} MB)")

    if not args.interior_only:
        front_img = ASSETS_DIR / "cover_river.jpg"
        back_img = ASSETS_DIR / "back_cover_synthetic_mind.jpg"
        if not back_img.exists():
            raise SystemExit(f"Missing back cover artwork: {back_img}")
        print("2/2 Building 12.6354\"x9.25\" Full-Wrap Softcover PDF (+ safety-guide proof)...")
        cover_pdf = build_full_wrap_cover(front_img, back_img, show_guides=False)
        proof_pdf = build_full_wrap_cover(front_img, back_img, show_guides=True)
        print(f"    SUCCESS: {cover_pdf.relative_to(REPO_ROOT)} ({cover_pdf.stat().st_size / (1024*1024):.2f} MB)")
        print(f"    PROOF  : {proof_pdf.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
