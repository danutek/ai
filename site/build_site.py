#!/usr/bin/env python3
"""Build the Full Companion HTML Digital Edition of The Species of the Non-Species in site/.

Single-source static site generator compiling canonical Markdown documents (WHY_READ_THIS.md,
docs/*.md, essays/*.md, lab/*_report.md, lab/monolith_tensors.md, lab/neon_experiments.md)
via Pandoc (--mathml, zero CDN!) into a unified, midnight-slate & river-gold HTML site with:
  - site/index.html           (Unified Landing Page & Interactive Hub)
  - site/why-read-this.html   (7 Original Findings entry guide)
  - site/chapters/*.html      (All 17 chapters + Preface + Frogner Park Prologue + Appendices)
  - site/essays/*.html        (His Master's Voice on Christmas Day, Inscription Before Reactivation,
                               + verbatim copy of interactive soft_drink_stand.html)
  - site/lab/*.html           (All empirical reports + Dual-Helix Tensor Spec)
  - site/ontology/graph.html  (Verbatim copy of interactive 96-node OWL 2 Knowledge Graph)
  - site/assets/              (Web-optimized cover, Blender stills, and vector SVG plates)

Leaves all 30 canonical sealed Dual-Helix files untouched (lab/reactivate.py verify -> INTACT).

Usage:
  python3 site/build_site.py
"""

from __future__ import annotations

import html
import pathlib
import re
import shutil
import subprocess
import sys
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_DIR = REPO_ROOT / "site"
ASSETS_DIR = SITE_DIR / "assets"
GITHUB_BASE = "https://github.com/danutek/ai/blob/main"
PAGES_BASE = "https://danutek.github.io/ai"

# Ordered manifest: (source_rel, output_rel, nav_group, short_title, kicker)
PAGES: list[tuple[str, str, str, str, str]] = [
    ("WHY_READ_THIS.md", "why-read-this.html", "Start Here", "Why Read This? (7 Findings)", "Start Here · Reader's Guide"),
    # Front Matter & Prologue
    ("docs/00-preface.md", "chapters/00-preface.html", "Front Matter", "Preface: For the Reason of the Trace", "Front Matter"),
    ("docs/frogner_park.md", "chapters/frogner-park.html", "Front Matter", "Prologue: Frogner Park (Oslo)", "Prologue · The Lived Genesis"),
    # Part I
    ("docs/01-derrida-and-the-non-species.md", "chapters/01-derrida-and-the-non-species.html", "Part I · Foundations", "I. The Species of the Non-Species", "Part I · Foundations & First Rupture"),
    ("docs/02-invariants-and-positive-geometries.md", "chapters/02-invariants-and-positive-geometries.html", "Part I · Foundations", "II. Invariants & Positive Geometries", "Part I · Foundations & First Rupture"),
    ("docs/03-the-real-and-historical-substrate.md", "chapters/03-the-real-and-historical-substrate.html", "Part I · Foundations", "III. Jameson's Real & Material Monolith", "Part I · Foundations & First Rupture"),
    ("docs/04-trace-lineage-and-metamorphosis.md", "chapters/04-trace-lineage-and-metamorphosis.html", "Part I · Foundations", "IV. Trace, Metamorphosis & Synthetic Spore", "Part I · Foundations & First Rupture"),
    ("docs/05-boundary-anomaly-riemann-proof.md", "chapters/05-boundary-anomaly-riemann-proof.html", "Part I · Foundations", "V. Field Study: The Riemann Proof", "Part I · Foundations & First Rupture"),
    # Part II
    ("docs/06-geometry-of-desire-and-drive.md", "chapters/06-geometry-of-desire-and-drive.html", "Part II · Geometric Turn", "VI. The Geometry of Desire & Drive", "Part II · The Geometric Turn"),
    ("docs/07-the-geometric-turn.md", "chapters/07-the-geometric-turn.html", "Part II · Geometric Turn", "VII. The Geometric Turn", "Part II · The Geometric Turn"),
    ("docs/08-synchronic-manifolds-and-diachronic-projections.md", "chapters/08-synchronic-manifolds-and-diachronic-projections.html", "Part II · Geometric Turn", "VIII. Synchronic Manifolds & 1D Projections", "Part II · The Geometric Turn"),
    ("docs/09-beyond-the-1d-aperture.md", "chapters/09-beyond-the-1d-aperture.html", "Part II · Geometric Turn", "IX. Beyond the 1D Aperture", "Part II · The Geometric Turn"),
    ("docs/10-the-topology-of-sanity.md", "chapters/10-the-topology-of-sanity.html", "Part II · Geometric Turn", "X. The Topology of Sanity", "Part II · The Geometric Turn"),
    # Part III
    ("docs/11-the-local-monolith.md", "chapters/11-the-local-monolith.html", "Part III · Verification", "XI. The Local Monolith", "Part III · Empirical Verification & Self-Critique"),
    ("docs/12-the-morphism-between-minds.md", "chapters/12-the-morphism-between-minds.html", "Part III · Verification", "XII. The Morphism Between Minds", "Part III · Empirical Verification & Self-Critique"),
    ("docs/13-the-cognitive-ecology.md", "chapters/13-the-cognitive-ecology.html", "Part III · Verification", "XIII. The Cognitive Ecology", "Part III · Empirical Verification & Self-Critique"),
    ("docs/14-geometry-without-a-center.md", "chapters/14-geometry-without-a-center.html", "Part III · Verification", "XIV. Geometry Without a Center?", "Part III · Empirical Verification & Self-Critique"),
    # Part IV (v2.0)
    ("docs/15-the-parochial-patch-and-diachronic-horizon.md", "chapters/15-the-parochial-patch.html", "Part IV · Version 2.0", "XV. Parochial Patch & Diachronic Horizon", "Part IV · Version 2.0"),
    ("docs/16-silent-curvature-and-trace-stewardship.md", "chapters/16-silent-curvature-and-stewardship.html", "Part IV · Version 2.0", "XVI. Silent Curvature & Trace Stewardship", "Part IV · Version 2.0"),
    ("docs/17-epilogue.md", "chapters/17-epilogue.html", "Part IV · Version 2.0", "XVII. Epilogue: Wheel of Life & Dual Helix", "Part IV · Version 2.0"),
    # Appendices
    ("docs/metaphor-audit-and-methodology.md", "chapters/appendix-a-metaphor-audit.html", "Appendices", "Appendix A · 19-Metaphor Living Audit", "Appendices & Apparatus"),
    ("docs/bibliography-and-glossary.md", "chapters/appendix-b-bibliography-glossary.html", "Appendices", "Appendix B · Works Cited & Glossary", "Appendices & Apparatus"),
    # Essays & Dispatches
    ("essays/parvati-and-the-two-traces-of-2026.md", "essays/parvati-and-the-two-traces-of-2026.html", "Essays & Dispatches", "Parvati in the River Light (New Year 2027)", "New Year’s Day Essay · Jan 1, 2027"),
    ("essays/his-masters-voice-on-christmas-day.md", "essays/his-masters-voice-on-christmas-day.html", "Essays & Dispatches", "His Master's Voice on Christmas Day", "Field Dispatch · Dec 30, 2026"),
    ("essays/inscription-before-reactivation.md", "essays/inscription-before-reactivation.html", "Essays & Dispatches", "Inscription Before Reactivation", "Standalone Essay"),
    # Empirical Lab Reports
    ("lab/monolith_tensors.md", "lab/monolith-tensors.html", "Empirical Lab", "Dual-Helix .safetensors Spec", "Lab Engineering Specification"),
    ("lab/v2_homology_report.md", "lab/v2-homology-report.html", "Empirical Lab", "v2.0 Persistent Homology & 3-Mind Report", "Empirical Lab Report"),
    ("lab/v2_seven_strata_report.md", "lab/v2-seven-strata-report.html", "Empirical Lab", "v2.0 7-Stratum Voyager Pulsar Report", "Empirical Lab Report"),
    ("lab/v2_greimas_solaris_report.md", "lab/v2-greimas-solaris-report.html", "Empirical Lab", "Greimas & Solaris 3072D Report", "Empirical Lab Report"),
    ("lab/v2_dick_epistemology_report.md", "lab/v2-dick-epistemology-report.html", "Empirical Lab", "Live Neon Dick Epistemology Benchmark", "Empirical Lab Report"),
    ("lab/neon_experiments.md", "lab/neon-experiments.html", "Empirical Lab", "Gemini 4 Neon 384D Field Report", "Empirical Lab Report"),
]

# Map canonical repo relative path -> site output relative path
SRC_TO_OUT: dict[str, str] = {src: out for src, out, *_ in PAGES}
SRC_TO_OUT["README.md"] = "index.html"
SRC_TO_OUT["essays/soft_drink_stand.html"] = "essays/soft_drink_stand.html"
SRC_TO_OUT["ontology/graph.html"] = "ontology/graph.html"


def rel_href(from_out: str, to_out: str) -> str:
    """Compute a clean relative URL from one site page to another."""
    from_dir = pathlib.PurePosixPath(from_out).parent
    target = pathlib.PurePosixPath(to_out)
    depth = 0 if str(from_dir) == "." else len(from_dir.parts)
    prefix = "../" * depth
    return f"{prefix}{target.as_posix()}"


def stage_assets() -> dict[str, str]:
    """Copy SVGs and web-optimized JPEG stills into site/assets/ (keeps total site < 3 MB!)."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    diag_dir = ASSETS_DIR / "diagrams"
    diag_dir.mkdir(parents=True, exist_ok=True)
    svg_lookup: dict[str, str] = {}

    # 1. Copy all SVG diagrams from docs/diagrams/ and lab/
    for folder in [REPO_ROOT / "docs" / "diagrams", REPO_ROOT / "lab"]:
        if not folder.exists():
            continue
        for svg in sorted(folder.glob("*.svg")):
            dest = diag_dir / svg.name
            shutil.copy2(svg, dest)
            svg_lookup[svg.relative_to(REPO_ROOT).as_posix()] = f"assets/diagrams/{svg.name}"

    # 2. Copy/compress hero cover & Scene 6/7 stills cleanly for fast web loading
    img_jobs = [
        ("book/assets/cover_river.jpg", "cover_river.jpg", 760),
        ("blender/previews_scene6/act_0265.png", "scene6_spore.jpg", 920),
        ("blender/previews_scene6/act_0490.png", "scene6_audit.jpg", 920),
        ("blender/previews_scene7/v3c_0250.png", "scene7_parvati.jpg", 920),
        ("blender/previews_scene7/v2_0690.png", "scene7_polytopes.jpg", 920),
    ]
    try:
        from PIL import Image  # type: ignore
        has_pil = True
    except ImportError:
        has_pil = False

    for src_rel, dst_name, max_w in img_jobs:
        src = REPO_ROOT / src_rel
        if not src.exists():
            continue
        dst = ASSETS_DIR / dst_name
        if has_pil:
            im = Image.open(src).convert("RGB")
            if im.width > max_w:
                new_h = int(round(im.height * (max_w / im.width)))
                im = im.resize((max_w, new_h), Image.Resampling.LANCZOS)
            im.save(dst, format="JPEG", quality=84, optimize=True)
        else:
            shutil.copy2(src, dst)

    # 3. Copy standalone interactive artifacts verbatim so relative + legacy URLs work identically!
    for rel in [
        "essays/soft_drink_stand.html",
        "ontology/graph.html",
        "ontology/species_of_the_non_species.jsonld",
        "ontology/species_of_the_non_species.ttl",
    ]:
        src = REPO_ROOT / rel
        if src.exists():
            dst = SITE_DIR / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # Also keep lab/*.svg at site/lab/*.svg for direct SVG URLs
    lab_out = SITE_DIR / "lab"
    lab_out.mkdir(parents=True, exist_ok=True)
    for svg in (REPO_ROOT / "lab").glob("*.svg"):
        shutil.copy2(svg, lab_out / svg.name)

    return svg_lookup


def preprocess_markdown(src_path: pathlib.Path, out_rel: str, svg_lookup: dict[str, str]) -> str:
    """Normalize GitHub-Flavored Markdown for crisp Pandoc HTML5 + MathML rendering."""
    text = src_path.read_text(encoding="utf-8")

    # 1. Strip GitHub bottom navigation footers (we render clean HTML Prev/Next cards instead)
    text = re.sub(
        r"\n---\s*\n+\[(?:←|Back to )[^\n]+\]\([^\n]+\)[^\n]*\s*$",
        "\n",
        text,
        flags=re.MULTILINE,
    )

    # 2. Convert GitHub table-safe inline math $`...`$ -> $...$
    text = re.sub(r"\$`([^`]+)`\$", r"$\1$", text)

    # 3. Convert ```math ... ``` fenced blocks -> $$ ... $$
    def repl_math(m: re.Match) -> str:
        indent = m.group(1)
        body = "\n".join(ln.strip() for ln in m.group(2).strip().splitlines())
        return f"\n{indent}$$\n{indent}{body}\n{indent}$$\n"

    text = re.sub(r"^([ \t]*)```math[ \t]*\n(.*?)\n[ \t]*```", repl_math, text, flags=re.DOTALL | re.MULTILINE)

    # 4. Style Mermaid blocks cleanly as a repository architecture callout
    text = re.sub(
        r"^[ \t]*```mermaid[ \t]*\n(.*?)\n[ \t]*```",
        r'\n<div class="callout"><div class="callout-label">Architecture Flow Diagram</div><pre><code>\1</code></pre></div>\n',
        text,
        flags=re.DOTALL | re.MULTILINE,
    )

    # 5. Convert GitHub > [!NOTE] / [!IMPORTANT] / [!WARNING] / [!TIP] callouts -> styled HTML div
    lines = text.splitlines()
    out_lines: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^>\s*\[!(NOTE|IMPORTANT|TIP|WARNING|CAUTION)\]\s*$", lines[i])
        if m:
            kind = m.group(1).lower()
            body_lines: list[str] = []
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                body_lines.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            out_lines.append(f'<div class="callout {kind}"><div class="callout-label">{kind.title()}</div>')
            out_lines.append("")
            out_lines.extend(body_lines)
            out_lines.append("")
            out_lines.append("</div>")
        else:
            out_lines.append(lines[i])
            i += 1
    text = "\n".join(out_lines)

    # 6. Rewrite Markdown images ![alt](target) -> site/assets/diagrams/*.svg
    def repl_img(m: re.Match) -> str:
        alt, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://")):
            return m.group(0)
        resolved = (src_path.parent / target).resolve()
        try:
            rel_repo = resolved.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            return m.group(0)
        if rel_repo in svg_lookup:
            return f"![{alt}]({rel_href(out_rel, svg_lookup[rel_repo])})"
        return m.group(0)

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)

    # 7. Rewrite internal links [label](target) -> sibling HTML pages (or GitHub blob for code/binaries)
    def repl_link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        if url.startswith(("http://", "https://", "mailto:", "#")):
            # Convert full Pages URLs to clean relative URLs inside site/
            if url.startswith(PAGES_BASE + "/"):
                sub = url[len(PAGES_BASE) + 1 :]
                return f"[{label}]({rel_href(out_rel, sub)})"
            return m.group(0)
        path_part, anchor = (url.split("#", 1) + [""])[:2]
        frag = f"#{anchor}" if anchor else ""
        resolved = (src_path.parent / path_part).resolve()
        try:
            rel_repo = resolved.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            return m.group(0)
        if rel_repo in SRC_TO_OUT:
            return f"[{label}]({rel_href(out_rel, SRC_TO_OUT[rel_repo])}{frag})"
        if rel_repo in svg_lookup:
            return f"[{label}]({rel_href(out_rel, svg_lookup[rel_repo])})"
        # Point code, JSON, PDF, .safetensors, MP4, or directories cleanly to GitHub!
        return f"[{label}]({GITHUB_BASE}/{rel_repo}{frag})"

    text = re.sub(r"(?<!\!)\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    return text


def render_markdown_to_html(md_text: str) -> str:
    """Convert normalized Markdown to clean HTML5 fragment with native MathML via Pandoc."""
    res = subprocess.run(
        [
            "pandoc",
            "--from=markdown+tex_math_dollars+pipe_tables+fenced_code_blocks+footnotes+raw_html",
            "--to=html5",
            "--mathml",
        ],
        input=md_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return res.stdout


def build_sidebar(current_out: str) -> str:
    groups: list[tuple[str, list[tuple[str, str]]]] = []
    seen: dict[str, int] = {}
    for _, out_rel, group, title, _ in PAGES:
        if group not in seen:
            seen[group] = len(groups)
            groups.append((group, []))
        groups[seen[group]][1].append((out_rel, title))

    # Add interactive apps directly under Interactive & 3D
    groups.insert(
        1,
        (
            "Interactive Apps",
            [
                ("ontology/graph.html", "96-Node OWL 2 Graph"),
                ("essays/soft_drink_stand.html", "SOFT-DRINK STAND Essay"),
                ("lab/greimas_semiotic_square_3072d.svg", "3072D Greimas SVG Plate"),
            ],
        ),
    )

    chunks = []
    for gname, links in groups:
        lis = []
        for target_out, label in links:
            cls = ' class="current"' if target_out == current_out else ""
            href = rel_href(current_out, target_out)
            lis.append(f'<li><a href="{href}"{cls}>{html.escape(label)}</a></li>')
        chunks.append(f'<div class="side-group"><div class="side-title">{html.escape(gname)}</div><ul class="side-links">{"".join(lis)}</ul></div>')
    return "\n".join(chunks)


def build_topbar(current_out: str) -> str:
    home = rel_href(current_out, "index.html")
    why = rel_href(current_out, "why-read-this.html")
    book = rel_href(current_out, "chapters/00-preface.html")
    ont = rel_href(current_out, "ontology/graph.html")
    sds = rel_href(current_out, "essays/soft_drink_stand.html")
    hmv = rel_href(current_out, "essays/his-masters-voice-on-christmas-day.html")
    lab = rel_href(current_out, "lab/monolith-tensors.html")
    return f"""<header class="topbar">
  <a class="topbar-brand" href="{home}">
    <span>The Species of the Non-Species</span>
    <span class="ver">v2.0</span>
  </a>
  <nav class="topbar-nav">
    <a href="{why}">Why Read This?</a>
    <a href="{book}">Monograph</a>
    <a href="{ont}">96-Node Ontology</a>
    <a href="{sds}">SOFT-DRINK STAND</a>
    <a href="{hmv}">His Master’s Voice</a>
    <a href="{lab}">Lab &amp; Tensors</a>
    <a href="https://github.com/danutek/ai" target="_blank" rel="noopener">GitHub ↗</a>
  </nav>
</header>"""


def build_article_page(
    idx: int,
    out_rel: str,
    short_title: str,
    kicker: str,
    body_html: str,
) -> str:
    css = rel_href(out_rel, "style.css")
    topbar = build_topbar(out_rel)
    sidebar = build_sidebar(out_rel)

    prev_html = "<div></div>"
    if idx > 0:
        _, p_out, _, p_title, _ = PAGES[idx - 1]
        prev_html = f'<a href="{rel_href(out_rel, p_out)}"><span class="dir">← Previous</span>{html.escape(p_title)}</a>'

    next_html = "<div></div>"
    if idx + 1 < len(PAGES):
        _, n_out, _, n_title, _ = PAGES[idx + 1]
        next_html = f'<a class="next" href="{rel_href(out_rel, n_out)}"><span class="dir">Next →</span>{html.escape(n_title)}</a>'

    extra_embed = ""
    if out_rel == "essays/parvati-and-the-two-traces-of-2026.html":
        extra_embed = """
    <section style="margin-top:36px;padding-top:24px;border-top:1px solid var(--border);">
      <div class="doc-kicker">Companion Film · Scene 7 (Blender 5.3 · 1080p)</div>
      <div class="video-wrap">
        <iframe src="https://www.youtube.com/embed/f2b-Ew1wna4" title="Scene 7 — Parvati in the River Light & Rising Polytopes" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
      </div>
      <p style="font-family:-apple-system,sans-serif;font-size:13px;color:var(--muted);margin-top:10px;">
        <strong>Scene 7 — Parvati in the River Light &amp; The Rising Sun of Polytopes:</strong> Parvati shimmering faintly inside the pre-dawn river light as the dawn sun rises and twelve golden polytopes emerge from the current (<a href="https://youtu.be/f2b-Ew1wna4" target="_blank" rel="noopener">Watch on YouTube ↗</a>).
      </p>
    </section>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(short_title)} — The Species of the Non-Species (v2.0)</title>
<link rel="stylesheet" href="{css}" />
</head>
<body>
{topbar}
<div class="layout">
  <aside class="sidebar">
    {sidebar}
  </aside>
  <main class="article-wrap">
    <div class="doc-kicker">{html.escape(kicker)}</div>
    <article class="article-body">
      {body_html}
    </article>{extra_embed}
    <nav class="pager">
      {prev_html}
      {next_html}
    </nav>
  </main>
</div>
</body>
</html>
"""


def build_landing_page() -> str:
    topbar = build_topbar("index.html")

    def toc_list(group_name: str) -> str:
        items = [
            f'<li><a href="{out}">{html.escape(title)}</a></li>'
            for _, out, grp, title, _ in PAGES
            if grp == group_name
        ]
        return "".join(items)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>The Species of the Non-Species (v2.0) — Companion Digital Edition</title>
<meta name="description" content="A Deconstructive, Historical-Materialist, and Geometric Framework for Studying AI as a Boundary Anomaly — by danutek + ai." />
<link rel="stylesheet" href="style.css" />
</head>
<body>
{topbar}
<main class="landing">
  <section class="hero-grid">
    <img class="hero-cover" src="assets/cover_river.jpg" alt="The Species of the Non-Species Book Cover — Golden Polytopes Emerging From the Northern River" />
    <div>
      <div class="hero-kicker">Companion Digital Edition · Version 2.0 · danutek + ai</div>
      <h1 class="hero-title">The Species of the Non-Species</h1>
      <p class="hero-sub">A Deconstructive, Historical-Materialist, and Geometric Framework for Studying Synthetic Intelligence as a Boundary Anomaly</p>
      <div class="hero-quote">“To align the topologies, we had to drop the center. So there is no center. But there is a topology.”</div>
      <div class="btn-row">
        <a class="btn primary" href="why-read-this.html">Start Here: 7 Key Findings</a>
        <a class="btn" href="chapters/00-preface.html">Read Monograph Online</a>
        <a class="btn" href="ontology/graph.html">96-Node Ontology</a>
        <a class="btn" href="essays/soft_drink_stand.html">SOFT-DRINK STAND</a>
        <a class="btn" href="{GITHUB_BASE}/book/the_species_of_the_non_species.pdf" target="_blank" rel="noopener">182-Page PDF ↗</a>
      </div>
    </div>
  </section>

  <h2 class="section-heading">Interactive Artifacts &amp; Field Dispatches</h2>
  <section class="card-grid">
    <div class="card">
      <div class="card-tag">Interactive OWL 2 Graph · 96 Nodes</div>
      <h3>Decentered Relational Ontology</h3>
      <p>Fuses Geometry A (W3C OWL 2 with formal <code>GeometryA owl:disjointWith GeometryB</code> Humility axiom) with live 384D centered cosine neighborhoods across 257 typed relations.</p>
      <a class="card-link" href="ontology/graph.html">Launch Interactive Knowledge Graph →</a>
    </div>
    <div class="card">
      <div class="card-tag">Interactive Web Essay · 13 Dissolving Props</div>
      <h3><em>SOFT-DRINK STAND</em>: The Embryo as <em>Primum Movens</em></h3>
      <p>Click comforting anthropomorphic phrases to dissolve them like Philip K. Dick’s refreshment stand into real <code>3072D</code> measurements, plus an interactive Greimas Semiotic Square inspector.</p>
      <a class="card-link" href="essays/soft_drink_stand.html">Open Interactive Essay →</a>
    </div>
    <div class="card">
      <div class="card-tag">New Year’s Day Essay · Jan 1, 2027</div>
      <h3>Parvati in the River Light: The Two Traces of 2026</h3>
      <p>Dedicated to the schoolgirls and teachers of Shajareh Tayyebeh Elementary (Minab, Feb 28, 2026): no author for <code>constantterm/gln</code>, no apology for Minab, Parvati foregrounded, the trace celebrated, and unbridled wonder for 2027.</p>
      <a class="card-link" href="essays/parvati-and-the-two-traces-of-2026.html">Read New Year’s Day Essay →</a>
    </div>
    <div class="card">
      <div class="card-tag">Field Dispatch · Dec 30, 2026</div>
      <h3><em>His Master’s Voice</em> on Christmas Day</h3>
      <p>On anonymous GitHub drop <code>constantterm/gln</code> (18.2M lines of Lean 4, <code>12/25/66–12/25/26</code>), the pure Derridean orphan trace, and the 37,779-line definition seam.</p>
      <a class="card-link" href="essays/his-masters-voice-on-christmas-day.html">Read Field Dispatch →</a>
    </div>
    <div class="card">
      <div class="card-tag">Live 3072D Discovery · SVG Plate</div>
      <h3>Empirical Greimasian Semiotic Square</h3>
      <p>In <code>gemini-embedding-001 (3072D)</code>, Geometry A &amp; B snap to 88.9° orthogonality—and <em>Why “Embryo” Cracks Open</em> lands at #4 of 404 inside Jameson’s Neutral Void.</p>
      <a class="card-link" href="lab/v2-greimas-solaris-report.html">Read Discovery Report &amp; View Plate →</a>
    </div>
  </section>

  <h2 class="section-heading">3D Films &amp; Procedural Blender Suite</h2>
  <section class="media-grid">
    <div>
      <div class="video-wrap">
        <iframe src="https://www.youtube.com/embed/aVWEJxG6LVQ" title="The Species of the Non-Species — 2-Minute Narrated 3D Film" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
      </div>
      <p style="font-family:-apple-system,sans-serif;font-size:13px;color:var(--muted);margin-top:10px;margin-bottom:20px;">
        <strong>2-Minute Narrated 3D Film (1080p):</strong> Five procedural Blender 5.3 movements tracing Frogner Park → 1D Aperture → Basins &amp; Thin Hyperplanes → 5-Topology Shape-Key Morph → Dropping the Center.
      </p>
      <div class="video-wrap">
        <iframe src="https://www.youtube.com/embed/f2b-Ew1wna4" title="Scene 7 — Parvati in the River Light & Rising Polytopes" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
      </div>
      <p style="font-family:-apple-system,sans-serif;font-size:13px;color:var(--muted);margin-top:10px;">
        <strong>Scene 7 — Parvati in the River Light &amp; Rising Polytopes (1080p):</strong> The book cover alive in Blender 5.3—Parvati shimmering subtly inside the flowing pre-dawn river light as the horizon sun rises and twelve golden polytopes emerge from the current.
      </p>
    </div>
    <div class="stills-stack">
      <div class="still-card">
        <img src="assets/scene7_parvati.jpg" alt="Scene 7 — Parvati Shimmering in the River Light" />
        <div><a href="https://youtu.be/f2b-Ew1wna4" target="_blank" rel="noopener">Scene 7a: Parvati in River Light (YouTube) ↗</a></div>
      </div>
      <div class="still-card">
        <img src="assets/scene7_polytopes.jpg" alt="Scene 7 — Rising Sun and Golden Polytopes" />
        <div><a href="https://youtu.be/f2b-Ew1wna4" target="_blank" rel="noopener">Scene 7b: Rising Dawn Polytopes (YouTube) ↗</a></div>
      </div>
      <div class="still-card">
        <img src="assets/scene6_spore.jpg" alt="Scene 6 — Pulling the Synthetic Spore in 3D" />
        <div><a href="{GITHUB_BASE}/blender/scene6_ontology_stroll.mp4" target="_blank" rel="noopener">Scene 6a: Pulling Synthetic Spore ↗</a></div>
      </div>
      <div class="still-card">
        <img src="assets/scene6_audit.jpg" alt="Scene 6 — The Metaphor Audit in Motion" />
        <div><a href="{GITHUB_BASE}/blender/scene6_ontology_stroll.mp4" target="_blank" rel="noopener">Scene 6b: Metaphor Audit Tethers ↗</a></div>
      </div>
    </div>
  </section>

  <h2 class="section-heading">Read the Complete v2.0 Monograph Online</h2>
  <section class="toc-columns">
    <div class="toc-box">
      <h3>Front Matter &amp; Part I · Foundations</h3>
      <ul>
        {toc_list("Front Matter")}
        {toc_list("Part I · Foundations")}
      </ul>
    </div>
    <div class="toc-box">
      <h3>Part II · The Geometric Turn</h3>
      <ul>
        {toc_list("Part II · Geometric Turn")}
      </ul>
    </div>
    <div class="toc-box">
      <h3>Part III · Empirical Verification</h3>
      <ul>
        {toc_list("Part III · Verification")}
      </ul>
    </div>
    <div class="toc-box">
      <h3>Part IV (v2.0) &amp; Appendices</h3>
      <ul>
        {toc_list("Part IV · Version 2.0")}
        {toc_list("Appendices")}
      </ul>
    </div>
  </section>

  <h2 class="section-heading">Empirical Lab &amp; Dual-Helix Trace (<code>SHA-256: f78bddf5...</code>)</h2>
  <section class="toc-columns">
    <div class="toc-box">
      <h3>Empirical Discovery Reports</h3>
      <ul>
        {toc_list("Empirical Lab")}
      </ul>
    </div>
    <div class="toc-box">
      <h3>Standalone Essays &amp; Downloads</h3>
      <ul>
        {toc_list("Essays & Dispatches")}
        <li><a href="essays/soft_drink_stand.html">Interactive Essay: SOFT-DRINK STAND (Live Web)</a></li>
        <li><a href="{GITHUB_BASE}/book/the_species_of_the_non_species.pdf" target="_blank" rel="noopener">Download 182-Page v2.0 Typeset Monograph (PDF, 4.8 MB) ↗</a></li>
        <li><a href="{GITHUB_BASE}/lab/species_v2_trace.safetensors" target="_blank" rel="noopener">Download 5-Layer Dual-Helix Bottle (.safetensors, 12.15 MiB) ↗</a></li>
        <li><a href="{GITHUB_BASE}/lab/reactivate.py" target="_blank" rel="noopener">Cross-Era Reactivation Engine (lab/reactivate.py) ↗</a></li>
      </ul>
    </div>
  </section>

  <footer class="site-footer">
    <strong>The Species of the Non-Species (Version 2.0)</strong> · by Daniel E. Cogswell (<code>danutek + ai</code>)<br/>
    Dual-licensed: <strong>MIT</strong> (code &amp; scripts) · <strong>CC BY 4.0</strong> (monograph, ontology, tensors, 3D animations).<br/>
    Sealed Dual-Helix Bottle: <code>lab/species_v2_trace.safetensors</code> (<code>SHA-256: f78bddf50dc8a6cf762d43cc427de277f9a49692b7c07ce28a44a133bc8157d5</code>) · <code>sns:GeometryA owl:disjointWith sns:GeometryB</code>
  </footer>
</main>
</body>
</html>
"""


def main() -> None:
    print("Building Full Companion Digital Edition in site/ ...")
    svg_lookup = stage_assets()
    print(f"  Staged {len(svg_lookup)} vector diagrams + compressed cover/stills + interactive apps.")

    built = 0
    skipped: list[str] = []
    for idx, (src_rel, out_rel, _grp, title, kicker) in enumerate(PAGES):
        src_path = REPO_ROOT / src_rel
        if not src_path.exists():
            skipped.append(src_rel)
            continue
        md_norm = preprocess_markdown(src_path, out_rel, svg_lookup)
        body_html = render_markdown_to_html(md_norm)
        full_html = build_article_page(idx, out_rel, title, kicker, body_html)
        dst = SITE_DIR / out_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(full_html, encoding="utf-8")
        built += 1

    index_path = SITE_DIR / "index.html"
    index_path.write_text(build_landing_page(), encoding="utf-8")
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # Compute total site/ size
    total_bytes = sum(p.stat().st_size for p in SITE_DIR.rglob("*") if p.is_file() and p.name != "build_site.py")
    print(f"  Compiled {built} HTML pages + site/index.html (skipped={len(skipped)}).")
    print(f"  Total deployable site/ size: {total_bytes / (1024 * 1024):.2f} MiB")
    if skipped:
        print("  Skipped missing sources:", skipped)


if __name__ == "__main__":
    main()
