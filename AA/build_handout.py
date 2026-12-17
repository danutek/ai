#!/usr/bin/env python3
"""Compile a crisp, print-friendly 1-page US Letter takeaway handout PDF for the guest lecture:
'Confronting the Synthetic Mind at Scale — Field Playbook' -> AA/enterprise_synthetic_mind_handout.pdf
"""

from __future__ import annotations

import pathlib
import subprocess
import sys

AA_DIR = pathlib.Path(__file__).resolve().parent
BUILD_DIR = AA_DIR / "_handout_build"
OUT_PDF = AA_DIR / "enterprise_synthetic_mind_handout.pdf"

TEX_SOURCE = r"""\documentclass[10pt]{article}
\usepackage[paperwidth=8.5in, paperheight=11in, margin=0pt]{geometry}
\usepackage{fontspec}
\usepackage{amssymb}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{calc}

\setmainfont{STIXTwoText}[
  Extension      = .otf,
  UprightFont    = *-Regular,
  BoldFont       = *-Bold,
  ItalicFont     = *-Italic,
  BoldItalicFont = *-BoldItalic
]
\setmonofont{lmmono10-regular.otf}[Scale=0.88]

% Print-friendly light theme matching the midnight-slate / river-gold / cyan lecture identity
\definecolor{slate}{HTML}{0B1520}
\definecolor{slate2}{HTML}{16283B}
\definecolor{ivorybg}{HTML}{FAF8F3}
\definecolor{cardbg}{HTML}{FFFFFF}
\definecolor{softblue}{HTML}{EEF6FC}
\definecolor{softgold}{HTML}{FBF5E6}
\definecolor{softgreen}{HTML}{ECFDF5}
\definecolor{border}{HTML}{CBD5E1}
\definecolor{gold}{HTML}{B58124}
\definecolor{goldlight}{HTML}{E8C57B}
\definecolor{cyanacc}{HTML}{0284C7}
\definecolor{emerald}{HTML}{047857}
\definecolor{crimson}{HTML}{B91C1C}
\definecolor{ink}{HTML}{1E293B}
\definecolor{muted}{HTML}{475569}

\pagestyle{empty}

\newcommand{\colbox}[2]{%
  \begin{minipage}[t][#1][t]{\linewidth}\raggedright #2\end{minipage}%
}

\begin{document}
\noindent
\begin{tikzpicture}[remember picture, overlay, shift={(current page.south west)}]

  % Light warm-white page canvas (clean on screen and economical to print)
  \fill[ivorybg] (0in, 0in) rectangle (8.5in, 11in);

  % ===========================================================================
  % HEADER BANNER (Top 1.18 in)
  % ===========================================================================
  \fill[slate] (0in, 9.82in) rectangle (8.5in, 11in);
  \fill[goldlight] (0in, 9.77in) rectangle (8.5in, 9.82in);

  \node[anchor=north west, text width=5.6in, align=left] at (0.48in, 10.78in) {%
    {\fontsize{8}{9}\selectfont\bfseries\scshape\color{goldlight} Guest Lecture One-Page Field Playbook}\\[3pt]
    {\fontsize{19}{22}\selectfont\bfseries\color{white} Confronting the Synthetic Mind at Scale}\\[3pt]
    {\fontsize{9.5}{12}\selectfont\itshape\color{goldlight!75} Enterprise AI Lessons \& Practical Cheat Sheet for SMB AI Automation Sales}
  };

  \node[anchor=north east, text width=2.3in, align=right] at (8.02in, 10.68in) {%
    {\fontsize{9.5}{12}\selectfont\bfseries\color{goldlight} Daniel E. Cogswell}\\[2pt]
    {\fontsize{8}{11}\selectfont\color{white!88} Cloud Architect, IBM Expert Labs\\
    \textit{Views expressed are my own}\\[3pt]
    \texttt{\color{goldlight!90}github.com/danutek/ai}}
  };

  % ===========================================================================
  % BAND 1 — CORE MENTAL MODEL & DEC 2026 REALITY CHECK
  % ===========================================================================
  \node[anchor=north west, fill=softgold, draw=gold!75, line width=0.8pt, rounded corners=5pt, text width=7.29in, inner sep=9pt, align=left]
    at (0.48in, 9.56in) {%
      {\fontsize{8.5}{10}\selectfont\bfseries\scshape\color{gold} The Core Mental Model (Built on Your 10 Hours of AI \& Business Fundamentals)}\\[4pt]
      {\fontsize{9.3}{13.2}\selectfont\color{ink}\raggedright
      \textbf{\color{slate}1. The Golden Split:} \textbf{\color{cyanacc}Programs} calculate, enforce rules \& log truth \textbullet\ \textbf{\color{gold}AI} reads, judges \& drafts \textbullet\ \textbf{\color{emerald}Humans} own risk \& decide.\par\vspace{2.5pt}
      \textbf{\color{slate}2. Seed vs.\ Soil:} A trained model is a \textit{synthetic spore} copyable overnight. Value shifts from the \textit{seed} to \textbf{the soil}: clean data, workflows, harnesses \& trust.\par\vspace{2.5pt}
      \textbf{\color{slate}3. ``Intelligence Is Not GDP'' (Anthropic \& Stanford, Dec 10, 2026):} AI progress \textbf{more than doubled} since late 2025 (Claude writes $>$90\% of Anthropic's own new code)---yet faster datacenter models \textbf{widen} the deployment gap, making workflow \& trust builders \textbf{\color{emerald}more} valuable.}
    };

  % ===========================================================================
  % BAND 2 — TWO-COLUMN ARCHITECTURE & FIVE HARD WALLS
  % ===========================================================================
  % Left Column: The 4-Layer Production Stack + Weak-Link Law
  \node[anchor=north west, fill=cardbg, draw=border, line width=0.7pt, rounded corners=5pt, text width=3.46in, inner sep=10pt, align=left]
    at (0.48in, 7.96in) {%
      \colbox{3.96in}{%
        {\fontsize{8.5}{10}\selectfont\bfseries\scshape\color{cyanacc} 1. Nobody Buys ``A Chatbot'' — The 4-Layer Stack}\\[3pt]
        {\fontsize{8.5}{11.5}\selectfont\itshape\color{muted} In production, the model is only $\sim$20\% of the system:}\\[7pt]
        % Layer 4
        {\fontsize{9}{12.5}\selectfont\color{ink}
        \textbf{\color{emerald}LAYER 4 \textbullet\ HUMAN DECIDER}\\
        Clear sign-off before irreversible actions (money, legal promises, deleting data).\par\vspace{6pt}
        % Layer 3
        \textbf{\color{gold}LAYER 3 \textbullet\ THE HARNESS \& RAILS}\\
        Permissions, deterministic calculators, rate limits, approval gates, full audit logs.\par\vspace{6pt}
        % Layer 2
        \textbf{\color{cyanacc}LAYER 2 \textbullet\ GROUNDED CONTEXT}\\
        Verified docs \& live systems (RAG). \textit{Facts given are copied; facts missing are guessed.}\par\vspace{6pt}
        % Layer 1
        \textbf{\color{slate}LAYER 1 \textbullet\ RIGHT-SIZED MODEL}\\
        \textbf{Model routing:} frontier models for $\sim$10--15\% hard tasks; lean/private models (10--30$\times$ cheaper) for 80\% daily volume.\par\vspace{9pt}
        \noindent\color{border}\rule{\linewidth}{0.5pt}\par\vspace{6pt}
        \textbf{\color{gold}THE WEAK-LINK LAW (Dec 2026):}\\
        \color{ink}Even if AI speeds up \textbf{98\%} of a workflow, the slowest \textbf{2\%} in \textit{Create $\rightarrow$ Win $\rightarrow$ Keep} still controls the business. Hunt the bottleneck!}
      }%
    };

  % Right Column: Five Enterprise Walls (and How to Pre-Empt Them)
  \node[anchor=north west, fill=cardbg, draw=border, line width=0.7pt, rounded corners=5pt, text width=3.46in, inner sep=10pt, align=left]
    at (4.28in, 7.96in) {%
      \colbox{3.96in}{%
        {\fontsize{8.5}{10}\selectfont\bfseries\scshape\color{crimson} 2. Five Enterprise Walls (Pre-Empt These Early!)}\\[3pt]
        {\fontsize{8.5}{11.5}\selectfont\itshape\color{muted} Enterprises hit every AI failure mode at 1,000$\times$ scale:}\\[7pt]
        {\fontsize{9}{12.5}\selectfont\color{ink}
        \textbf{\color{crimson}1. The Data \& Context Swamp}\\
        Outdated docs = polite, confident errors. $\sim$70\% of real AI work is data hygiene \& access control.\par\vspace{6pt}
        \textbf{\color{crimson}2. Auditability (``The Courtroom'')}\\
        Log \textit{who triggered it}, \textit{which docs were retrieved}, and \textit{who approved it}. Speed without audit is liability.\par\vspace{6pt}
        \textbf{\color{crimson}3. Security \& ``Shadow AI''}\\
        Banning a 5$\times$ tool drives staff onto personal phones. Give a fast, zero-retention private lane with role-based permissions.\par\vspace{6pt}
        \textbf{\color{crimson}4. Clonal Blast Radius \& Firebreaks}\\
        500 identical agents make 5,000 identical mistakes in 10 seconds. Use \textbf{Shadow Mode}, circuit breakers, and waiting periods (even Anthropic pauses 2--6 weeks internally).\par\vspace{6pt}
        \textbf{\color{crimson}5. The Human Wall (``Pilot Purgatory'')}\\
        Tech rarely kills rollouts---\textbf{unaddressed human fear} does.}
      }%
    };

  % ===========================================================================
  % BAND 3 — YOUR SALES FUNDAMENTALS PLAYBOOK & LIVE DISCOVERY CHECKLIST
  % ===========================================================================
  % Left: 4 Enterprise Habits to Steal for SMB Sales
  \node[anchor=north west, fill=softgreen, draw=emerald!65, line width=0.8pt, rounded corners=5pt, text width=3.46in, inner sep=10pt, align=left]
    at (0.48in, 3.58in) {%
      \colbox{2.32in}{%
        {\fontsize{8.5}{10}\selectfont\bfseries\scshape\color{emerald} 3. Four Habits to Steal for Sales Fundamentals}\\[3pt]
        {\fontsize{8.3}{11}\selectfont\itshape\color{muted} SMB superpower: clean context, one decider, weeks to ROI.}\\[6pt]
        {\fontsize{9}{12.5}\selectfont\color{ink}
        \textbf{\color{emerald}1. Sell the bottleneck, never ``AI'':} Ask \textit{``Where do you lose the most hours waiting on reading, sorting, or drafting?''}\par\vspace{5pt}
        \textbf{\color{emerald}2. Bring up mistakes FIRST:} Showing the harness, permission caps \& human approval click closes more deals than hype.\par\vspace{5pt}
        \textbf{\color{emerald}3. Pitch 2-Week Shadow Mode:} \textit{``Let it draft beside your team while humans still click Send.''}\par\vspace{5pt}
        \textbf{\color{emerald}4. Win all three chairs:} \textbf{Owner} (margin/speed) \textbullet\ \textbf{Manager} (visibility/calm KPIs) \textbullet\ \textbf{Staff} (relief from drudgery).}
      }%
    };

  % Right: 4-Question Client Discovery Diagnostic
  \node[anchor=north west, fill=softblue, draw=cyanacc!65, line width=0.8pt, rounded corners=5pt, text width=3.46in, inner sep=10pt, align=left]
    at (4.28in, 3.58in) {%
      \colbox{2.32in}{%
        {\fontsize{8.5}{10}\selectfont\bfseries\scshape\color{cyanacc} 4. Live Client Discovery Checklist (First Call)}\\[3pt]
        {\fontsize{8.3}{11}\selectfont\itshape\color{muted} Run every 10--40 person prospect through these four questions:}\\[6pt]
        {\fontsize{9}{12.5}\selectfont\color{ink}
        $\square$ \textbf{\color{cyanacc}The Chain:} Where is the slowest step in \textit{Create $\rightarrow$ Win $\rightarrow$ Keep} where text/email/notes pile up?\par\vspace{5.5pt}
        $\square$ \textbf{\color{gold}The Split:} What should \textbf{AI read/draft} vs.\ what must \textbf{deterministic software} (CRM/accounting) calculate?\par\vspace{5.5pt}
        $\square$ \textbf{\color{crimson}The Harness:} What is the agent strictly \textit{forbidden} to do without a human click (pricing, refunds, sending)?\par\vspace{5.5pt}
        $\square$ \textbf{\color{emerald}The Room:} What does the \textbf{Owner} want---and what might the \textbf{Manager or Staff} secretly fear?}
      }%
    };

  % ===========================================================================
  % FOOTER STRIP
  % ===========================================================================
  \fill[slate2] (0.48in, 0.38in) rectangle (8.02in, 0.86in);
  \node[anchor=west, text width=7.2in, align=center] at (0.62in, 0.62in) {%
    {\fontsize{9.5}{12}\selectfont\itshape\color{goldlight} ``Greet the synthetic mind with genuine wonder---and unshakeable humility: the map is never the territory.''}
  };

\end{tikzpicture}\null
\end{document}
"""


def main() -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    tex_path = BUILD_DIR / "handout.tex"
    tex_path.write_text(TEX_SOURCE, encoding="utf-8")

    cmd = ["xelatex", "-interaction=nonstopmode", f"-output-directory={BUILD_DIR}", str(tex_path)]
    for _ in range(2):
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("HANDOUT XELATEX ERROR:", res.stdout[-1500:], res.stderr[-1500:])
            sys.exit(res.returncode)

    built_pdf = BUILD_DIR / "handout.pdf"
    OUT_PDF.write_bytes(built_pdf.read_bytes())
    print(f"SUCCESS: Built {OUT_PDF.relative_to(AA_DIR.parent)} ({OUT_PDF.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
