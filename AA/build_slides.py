#!/usr/bin/env python3
"""Compile a crisp 16:9 widescreen presentation PDF for the 45-minute guest lecture:
'Confronting the Synthetic Mind at Scale' -> AA/enterprise_synthetic_mind_slides.pdf

Built with XeLaTeX + TikZ (STIX Two Text + clean geometric slate/gold/cyan visual layout).
"""

from __future__ import annotations

import pathlib
import subprocess
import sys

AA_DIR = pathlib.Path(__file__).resolve().parent
BUILD_DIR = AA_DIR / "_slide_build"
OUT_PDF = AA_DIR / "enterprise_synthetic_mind_slides.pdf"
COVER_IMG = AA_DIR.parent / "book" / "assets" / "cover_river.jpg"

TEX_SOURCE = r"""\documentclass[12pt]{article}
\usepackage[paperwidth=13.333in, paperheight=7.5in, margin=0pt]{geometry}
\usepackage{fontspec}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows.meta, positioning, calc}

\setmainfont{STIXTwoText}[
  Extension      = .otf,
  UprightFont    = *-Regular,
  BoldFont       = *-Bold,
  ItalicFont     = *-Italic,
  BoldItalicFont = *-BoldItalic
]
\setmonofont{lmmono10-regular.otf}[Scale=0.88]

% Signature Midnight-Slate, River-Gold & Electric-Cyan Presentation Palette
\definecolor{bgdark}{HTML}{0B1520}
\definecolor{bgcard}{HTML}{132334}
\definecolor{bgcardhi}{HTML}{1A3046}
\definecolor{bordercol}{HTML}{27425D}
\definecolor{ivory}{HTML}{F4F0E6}
\definecolor{gold}{HTML}{E8C57B}
\definecolor{cyanacc}{HTML}{38BDF8}
\definecolor{crimson}{HTML}{F87171}
\definecolor{emerald}{HTML}{34D399}
\definecolor{muted}{HTML}{94A8BE}

\pagestyle{empty}

% Top-aligned fixed-height card body helper so side-by-side headers align razor-flat
\newcommand{\cardbox}[2]{%
  \begin{minipage}[t][#1][t]{\linewidth}\raggedright #2\end{minipage}%
}

% Reusable slide canvas macro: \begin{slide}{ACT LABEL}{SLIDE TITLE}{SLIDE NUM}
\newenvironment{slide}[3]{%
  \clearpage\noindent
  \begin{tikzpicture}[remember picture, overlay, shift={(current page.south west)}]
    % Background
    \fill[bgdark] (0in, 0in) rectangle (13.333in, 7.5in);
    % Subtle top accent bar
    \fill[gold] (0in, 7.44in) rectangle (13.333in, 7.5in);
    % Act Pill (top-left)
    \node[anchor=north west, fill=bgcard, draw=bordercol, rounded corners=3pt, inner xsep=10pt, inner ysep=4pt]
      at (0.72in, 7.05in) {\fontsize{9}{10}\selectfont\bfseries\scshape\color{gold} #1};
    % Slide Title
    \node[anchor=north west, text width=11.6in, align=left]
      at (0.70in, 6.50in) {\fontsize{28}{33}\selectfont\bfseries\color{ivory} #2};
    % Hairline divider under title
    \draw[bordercol, line width=0.8pt] (0.72in, 5.82in) -- (12.61in, 5.82in);
    % Footer
    \node[anchor=south west] at (0.72in, 0.30in) {\fontsize{9}{10}\selectfont\color{muted} Confronting the Synthetic Mind at Scale \textbullet\ Daniel E. Cogswell (IBM Expert Labs · personal views)};
    \node[anchor=south east] at (12.61in, 0.30in) {\fontsize{9.5}{10}\selectfont\bfseries\color{gold} #3 / 16};
}{%
  \end{tikzpicture}\null
}

\begin{document}

% =============================================================================
% SLIDE 1 — TITLE SLIDE (Full-Bleed River Accent on Right!)
% =============================================================================
\noindent
\begin{tikzpicture}[remember picture, overlay, shift={(current page.south west)}]
  \fill[bgdark] (0in, 0in) rectangle (13.333in, 7.5in);
  \fill[gold] (0in, 7.42in) rectangle (13.333in, 7.5in);
  % Right visual panel with subtle river cover artwork
  \begin{scope}
    \clip (8.45in, 0in) rectangle (13.333in, 7.42in);
    \node[anchor=east, inner sep=0pt] at (13.333in, 3.71in) {%
      \includegraphics[height=7.44in]{__COVER_IMG__}%
    };
  \end{scope}
  \draw[gold, opacity=0.45, line width=1pt] (8.45in, 0.6in) -- (8.45in, 6.85in);

  % Left title content
  \node[anchor=north west, fill=bgcard, draw=gold!50, rounded corners=3pt, inner xsep=12pt, inner ysep=5pt]
    at (0.85in, 6.45in) {\fontsize{10}{11}\selectfont\bfseries\scshape\color{gold} Guest Lecture \textbullet\ 45 Minutes};

  \node[anchor=north west, text width=7.1in, align=left]
    at (0.82in, 5.70in) {\fontsize{40}{46}\selectfont\bfseries\color{ivory} Confronting the\\[4pt] Synthetic Mind\\[4pt] at Scale};

  \draw[gold, line width=1.2pt] (0.85in, 3.30in) -- (3.15in, 3.30in);

  \node[anchor=north west, text width=7.0in, align=left]
    at (0.82in, 3.00in) {\fontsize{15.5}{22}\selectfont\itshape\color{muted} How large enterprises approach, manage, and win with AI---and what every SMB AI sales rep can steal from them.};

  \node[anchor=south west, text width=7.1in, align=left]
    at (0.82in, 0.72in) {%
      {\fontsize{13}{17}\selectfont\bfseries\color{gold} Daniel E. Cogswell}\\
      {\fontsize{11}{15}\selectfont\color{ivory!88} Cloud Architect, IBM Expert Labs \textbullet\ \textit{Views expressed are my own}}\\
      {\fontsize{9.5}{13}\selectfont\color{muted} Built directly on your 10 hours of AI \& Business Fundamentals}
    };
\end{tikzpicture}\null

% =============================================================================
% SLIDE 2 — THE PARADIGM SHIFT ("THE SPECIES OF THE NON-SPECIES")
% =============================================================================
\begin{slide}{Act I \textbullet\ The Paradigm Shift}{Something Genuinely New Has Arrived}{2}
  \node[anchor=north west, text width=11.8in] at (0.72in, 5.55in) {%
    \fontsize{15}{21}\selectfont\color{ivory!92}
    Refuse both lazy clichés: AI is \textbf{\color{crimson}not} ``just another software upgrade,'' and it is \textbf{\color{crimson}not} ``a human employee in silicon.'' It is a new boundary category---\textit{\color{gold}a species of the non-species}.
  };

  % Card 1
  \node[anchor=north west, fill=bgcard, draw=cyanacc!60, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (0.72in, 4.55in) {%
      \cardbox{2.32in}{%
        {\fontsize{11.5}{14}\selectfont\bfseries\scshape\color{cyanacc} 1. Stored Judgment Meets Exact Rules}\\[10pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!92}
        For 70 years, software automated \textbf{exact tasks} (math, billing, ledgers). \textbf{Judgment} always required a human brain in a chair.\par\vspace{10pt}
        Today, judgment is a computational primitive---but it only works in business when locked tightly to deterministic programs.}
      }%
    };

  % Card 2
  \node[anchor=north west, fill=bgcard, draw=gold!65, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (6.72in, 4.55in) {%
      \cardbox{2.32in}{%
        {\fontsize{11.5}{14}\selectfont\bfseries\scshape\color{gold} 2. The ``Synthetic Spore''}\\[10pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!92}
        A trained model sits dormant on disk like a \textbf{spore}---copyable a million times overnight without wearing out the original.\par\vspace{10pt}
        Because anyone can copy the \textit{seed}, competitive advantage shifts to \textbf{\color{gold}the soil}: clean data, workflows, guardrails, and trust.}
      }%
    };

  % Bottom callout bar
  \node[anchor=south west, fill=bgcardhi, draw=gold!55, rounded corners=5pt, text width=11.45in, inner sep=11pt]
    at (0.72in, 0.76in) {%
      \fontsize{12}{16}\selectfont\color{ivory}\raggedright
      \textbf{\color{gold}Fresh Signal (Anthropic \& Stanford, Dec 10, 2026):} AI capability progress \textbf{more than doubled} since late 2025---and Claude now writes \textbf{$>$90\%} of Anthropic's own new code.
    };
\end{slide}

% =============================================================================
% SLIDE 3 — FROM 40 PEOPLE TO 40,000 PEOPLE
% =============================================================================
\begin{slide}{Act I \textbullet\ The Paradigm Shift}{Adding Three Zeros: 40 People vs.\ 40,000 People}{3}
  % Left: SMB Column
  \node[anchor=north west, fill=bgcard, draw=emerald!60, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (0.72in, 5.45in) {%
      \cardbox{3.45in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{emerald} Your World: 40-Person SMB}\\[12pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!92}
        \textbf{\color{emerald}\textbullet\ Decision Maker:} The owner decides---often in one meeting.\par\vspace{10pt}
        \textbf{\color{emerald}\textbullet\ Tech Stack:} 3--8 cloud tools (CRM, email, accounting).\par\vspace{10pt}
        \textbf{\color{emerald}\textbullet\ Data Context:} Small, clean, easy to audit.\par\vspace{10pt}
        \textbf{\color{emerald}\textbullet\ Superpower:} \textbf{Speed.} Weeks from idea to profit.}
      }%
    };

  % Right: Enterprise Column
  \node[anchor=north west, fill=bgcard, draw=gold!65, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (6.72in, 5.45in) {%
      \cardbox{3.45in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{gold} My World: 40,000-Person Enterprise}\\[12pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!92}
        \textbf{\color{gold}\textbullet\ Decision Makers:} Committees---Security, Legal, Compliance, IT, Finance all hold veto power.\par\vspace{10pt}
        \textbf{\color{gold}\textbullet\ Tech Stack:} 500+ systems, 40-year mainframes, global queues.\par\vspace{10pt}
        \textbf{\color{gold}\textbullet\ Data Context:} Decades of mergers \& conflicting silos.\par\vspace{10pt}
        \textbf{\color{gold}\textbullet\ Blast Radius:} One mistake hits federal regulators \& headlines.}
      }%
    };

  \node[anchor=south west, fill=bgcardhi, draw=bordercol, rounded corners=5pt, text width=11.45in, inner sep=11pt]
    at (0.72in, 0.78in) {%
      \fontsize{12.5}{16}\selectfont\color{ivory}
      \textbf{\color{gold}Why Learn Enterprise First?} Enterprises hit every AI failure mode at 1,000$\times$ scale---giving you battle-tested instincts for SMB clients.
    };
\end{slide}

% =============================================================================
% SLIDE 4 — THE FOUR-LAYER ENTERPRISE AI STACK (NOT A CHATBOT!)
% =============================================================================
\begin{slide}{Act II \textbullet\ Inside the Enterprise}{Nobody Buys ``A Chatbot'' — The Four-Layer Stack}{4}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.58in) {%
    \fontsize{13.5}{18}\selectfont\color{muted}
    In production enterprise AI, \textbf{\color{ivory}the model is only $\sim$20\% of the system.} Every layer maps directly to your 6 AI Fundamentals:
  };

  % 4 Stacked Horizontal Architectural Layers (Bottom -> Top or Top -> Bottom)
  \node[anchor=north west, fill=bgcardhi, draw=emerald!70, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=12pt]
    at (0.72in, 4.95in) {%
      \fontsize{13}{17}\selectfont\color{ivory}
      \textbf{\color{emerald}LAYER 4 \textbullet\ HUMAN-IN-THE-LOOP (``The Decider'')} --- Clear escalation \& sign-off before irreversible business actions.
    };

  \node[anchor=north west, fill=bgcard, draw=gold!70, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=12pt]
    at (0.72in, 3.92in) {%
      \fontsize{13}{17}\selectfont\color{ivory}
      \textbf{\color{gold}LAYER 3 \textbullet\ THE HARNESS \& RAILS} --- Permissions, deterministic calculators, approval gates, rate limits, full audit logs.
    };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!70, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=12pt]
    at (0.72in, 2.89in) {%
      \fontsize{13}{17}\selectfont\color{ivory}
      \textbf{\color{cyanacc}LAYER 2 \textbullet\ GROUNDED CONTEXT (``The Memory'')} --- Vector search (RAG) over verified docs (e.g.\ 14,000 pages of IBM MQ manuals).
    };

  \node[anchor=north west, fill=bgcard, draw=bordercol, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=12pt]
    at (0.72in, 1.86in) {%
      \fontsize{13}{17}\selectfont\color{ivory}
      \textbf{\color{ivory}LAYER 1 \textbullet\ THE MODEL (``The Synthetic Spore'')} --- Frozen judgment weights (frontier or private small model), swappable underneath.
    };

  \node[anchor=south west] at (0.72in, 0.78in) {%
    \fontsize{12.5}{16}\selectfont\itshape\color{gold}
    ``Programs calculate. AI reads and drafts. A person decides.'' --- Business Fundamentals \#4
  };
\end{slide}

% =============================================================================
% SLIDE 5 — WHERE ENTERPRISES ACTUALLY WIN TODAY
% =============================================================================
\begin{slide}{Act II \textbullet\ Inside the Enterprise}{Where Large Enterprises Actually Get ROI Today}{5}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.56in) {%
    \fontsize{14}{19}\selectfont\color{ivory!90}
    Real enterprise AI targets \textbf{\color{gold}the slowest step in Create $\rightarrow$ Win $\rightarrow$ Keep}---wherever unstructured text chokes a high-value pipeline:
  };

  % 2x2 Grid of Production Use Cases
  \node[anchor=north west, fill=bgcard, draw=bordercol, rounded corners=7pt, text width=5.35in, inner sep=14pt, align=left]
    at (0.72in, 4.92in) {%
      \cardbox{1.22in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{cyanacc} 1. Legacy Modernization \& IT Operations}\\[6pt]
        {\fontsize{12}{17}\selectfont\color{ivory!90} Translating decades-old code, triaging 3:00\,AM production outages, and building AI-assisted control planes over complex infrastructure.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=bordercol, rounded corners=7pt, text width=5.35in, inner sep=14pt, align=left]
    at (6.72in, 4.92in) {%
      \cardbox{1.22in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{gold} 2. High-Volume Document \& Risk Triage}\\[6pt]
        {\fontsize{12}{17}\selectfont\color{ivory!90} Reading 400-page insurance claims, loan underwriting packets, contracts, and regulatory filings in minutes instead of days.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=bordercol, rounded corners=7pt, text width=5.35in, inner sep=14pt, align=left]
    at (0.72in, 3.06in) {%
      \cardbox{1.22in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{emerald} 3. Customer Ops \& Knowledge Copilots}\\[6pt]
        {\fontsize{12}{17}\selectfont\color{ivory!90} Drafting grounded, policy-accurate responses so a new support rep performs like a 10-year institutional veteran.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=bordercol, rounded corners=7pt, text width=5.35in, inner sep=14pt, align=left]
    at (6.72in, 3.06in) {%
      \cardbox{1.22in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{ivory} 4. Software \& Sales Proposal Acceleration}\\[6pt]
        {\fontsize{12}{17}\selectfont\color{ivory!90} Answering 500-question enterprise RFPs and clearing multi-year integration backlogs in weeks instead of quarters.}
      }%
    };

  \node[anchor=south west, fill=bgcardhi, draw=gold!55, rounded corners=5pt, text width=11.45in, inner sep=10pt]
    at (0.72in, 0.74in) {%
      \fontsize{12}{15.5}\selectfont\color{ivory}\raggedright
      \textbf{\color{gold}The Weak-Link Law (Anthropic \& Stanford, Dec 2026):} Even if AI speeds up \textbf{98\%} of a pipeline, the slowest \textbf{2\%} still controls the business.
    };
\end{slide}

% =============================================================================
% SLIDE 6 — THE RIGHT-SIZED MODEL REVOLUTION
% =============================================================================
\begin{slide}{Act II \textbullet\ Inside the Enterprise}{The ``Right-Sized Model'' Revolution (Model Routing)}{6}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.55in) {%
    \fontsize{15}{21}\selectfont\color{ivory!92}
    You wouldn't hire a \$900/hour Manhattan partner to sort incoming mail. Enterprises don't throw frontier models at routine work either.
  };

  % Three Routing Tiers
  \node[anchor=north west, fill=bgcard, draw=gold!65, rounded corners=7pt, text width=3.45in, inner sep=16pt, align=left]
    at (0.72in, 4.55in) {%
      \cardbox{2.55in}{%
        {\fontsize{11.5}{14}\selectfont\bfseries\scshape\color{gold} Heavy Frontier Models}\\[10pt]
        {\fontsize{12.5}{19}\selectfont\color{ivory!90}
        \textbullet\ Complex architecture\\[4pt]
        \textbullet\ Multi-step strategy\\[4pt]
        \textbullet\ Hard synthesis \& planning\\[14pt]
        {\color{muted}\small $\sim$10--15\% of enterprise volume}}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!65, rounded corners=7pt, text width=3.45in, inner sep=16pt, align=left]
    at (4.72in, 4.55in) {%
      \cardbox{2.55in}{%
        {\fontsize{11.5}{14}\selectfont\bfseries\scshape\color{cyanacc} Lean / Distilled Models}\\[10pt]
        {\fontsize{12.5}{19}\selectfont\color{ivory!90}
        \textbullet\ Ticket routing \& tagging\\[4pt]
        \textbullet\ Invoice \& form extraction\\[4pt]
        \textbullet\ Fast grounded Q\&A\\[14pt]
        {\color{muted}\small 10--30$\times$ cheaper · millisecond speed}}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=emerald!65, rounded corners=7pt, text width=3.45in, inner sep=16pt, align=left]
    at (8.72in, 4.55in) {%
      \cardbox{2.55in}{%
        {\fontsize{11.5}{14}\selectfont\bfseries\scshape\color{emerald} Private / Local Soil}\\[10pt]
        {\fontsize{12.5}{19}\selectfont\color{ivory!90}
        \textbullet\ Open-weight checkpoints\\[4pt]
        \textbullet\ Runs in private cloud or even on a single workstation\\[4pt]
        \textbullet\ Zero external data leak\\[14pt]
        {\color{muted}\small Huge win for SMB budgets!}}
      }%
    };

  \node[anchor=south west, fill=bgcardhi, draw=bordercol, rounded corners=5pt, text width=11.45in, inner sep=11pt]
    at (0.72in, 0.78in) {%
      \fontsize{12.5}{16}\selectfont\color{ivory}
      \textbf{\color{emerald}SMB Takeaway:} Compression \& distillation mean enterprise-grade judgment now fits an SMB's monthly software budget.
    };
\end{slide}

% =============================================================================
% SLIDE 7 — CHALLENGE 1: THE DATA & CONTEXT SWAMP
% =============================================================================
\begin{slide}{Act III \textbullet\ Five Hard Walls}{Challenge 1: The Data \& Context Swamp}{7}
  \node[anchor=north west, fill=bgcardhi, draw=crimson!65, rounded corners=6pt, text width=11.45in, inner sep=14pt]
    at (0.72in, 5.45in) {%
      \fontsize{15}{20}\selectfont\bfseries\color{ivory}
      AI Fundamentals \#4 at Enterprise Scale: \textit{\color{gold}``Facts given are copied; facts missing are guessed.''}
    };

  \node[anchor=north west, text width=11.4in, align=left] at (0.72in, 4.25in) {%
    \fontsize{15}{22}\selectfont\color{ivory!92}\raggedright
    \textbf{\color{crimson}\textbullet\ 30 Years of Acquisitions} = 14 CRMs, 9 ERPs, and four conflicting versions of the refund policy sitting on SharePoint.\par\vspace{16pt}
    \textbf{\color{crimson}\textbullet\ Tribal Knowledge} lives in Slack threads, email attachments, and the heads of veterans retiring next year.\par\vspace{16pt}
    \textbf{\color{crimson}\textbullet\ Garbage Context In $\rightarrow$ Confident Errors Out:} The model never complains that a policy is from 2019---it politely quotes the wrong answer 500 times.
  };

  \node[anchor=south west, fill=bgcard, draw=gold!55, rounded corners=6pt, text width=11.45in, inner sep=12pt]
    at (0.72in, 0.82in) {%
      \fontsize{13}{17}\selectfont\color{ivory}
      \textbf{\color{gold}Reality Check:} Roughly \textbf{70\% of enterprise AI engineering} is data hygiene, curation, and access control---not prompt writing.
    };
\end{slide}

% =============================================================================
% SLIDE 8 — CHALLENGE 2: THE HARNESS & "THE COURTROOM"
% =============================================================================
\begin{slide}{Act III \textbullet\ Five Hard Walls}{Challenge 2: Auditability \& ``The Courtroom''}{8}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.52in) {%
    \fontsize{15}{21}\selectfont\color{ivory!92}
    In banking, healthcare, and insurance, getting the right answer isn't enough---you must \textbf{\color{gold}prove why the system acted} to a regulator six months later.
  };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!60, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (0.72in, 4.52in) {%
      \cardbox{2.65in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{cyanacc} What the Harness Must Enforce}\\[10pt]
        {\fontsize{13}{20}\selectfont\color{ivory!90}
        \textbullet\ \textbf{Permission Boundaries:} What tools can it touch?\par\vspace{8pt}
        \textbullet\ \textbf{Deterministic Checks:} Code verifies math \& schemas.\par\vspace{8pt}
        \textbullet\ \textbf{Hard Stop Gates:} Human click before moving money, deleting records, or making legal promises.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=gold!60, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (6.72in, 4.52in) {%
      \cardbox{2.65in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{gold} The Courtroom Audit Trail}\\[10pt]
        {\fontsize{13}{20}\selectfont\color{ivory!90}
        Every automated action must leave a human-readable record:\par\vspace{8pt}
        1.\ Who triggered the request?\par\vspace{6pt}
        2.\ Which exact documents were retrieved?\par\vspace{6pt}
        3.\ Which rule or person approved execution?}
      }%
    };

  \node[anchor=south west] at (0.72in, 0.80in) {%
    \fontsize{13}{17}\selectfont\bfseries\color{crimson}
    Speed without an audit trail isn't automation---it is uninsurable liability.
  };
\end{slide}

% =============================================================================
% SLIDE 9 — CHALLENGE 3: SECURITY, SOVEREIGNTY & SHADOW AI
% =============================================================================
\begin{slide}{Act III \textbullet\ Five Hard Walls}{Challenge 3: Security, Sovereignty \& ``Shadow AI''}{9}
  \node[anchor=north west, fill=bgcard, draw=crimson!65, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (0.72in, 5.42in) {%
      \cardbox{3.15in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{crimson} The Trap of Banning AI}\\[12pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!90}
        You cannot ban away a 5$\times$ productivity tool.\par\vspace{10pt}
        When IT blocks AI completely, employees quietly copy confidential client contracts and spreadsheets into personal accounts on their phones.\par\vspace{10pt}
        \textbf{Result:} Maximum leak risk, zero visibility.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=emerald!65, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (6.72in, 5.42in) {%
      \cardbox{3.15in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{emerald} The Enterprise Solution: Safe Soil}\\[12pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!90}
        Give teams a \textbf{fast, sanctioned private lane}:\par\vspace{10pt}
        \textbullet\ Zero-data-retention private endpoints.\par\vspace{8pt}
        \textbullet\ Data stays inside sovereign regions / VPCs.\par\vspace{8pt}
        \textbullet\ \textbf{Role-Based Context:} If an intern can't read payroll, their AI agent can't retrieve payroll either.}
      }%
    };

  \node[anchor=south west, fill=bgcardhi, draw=bordercol, rounded corners=5pt, text width=11.45in, inner sep=11pt]
    at (0.72in, 0.78in) {%
      \fontsize{12.5}{16}\selectfont\color{ivory}
      \textbf{\color{gold}Sales Gold:} SMB owners worry about data leaks too---explaining zero-retention private APIs wins immediate credibility.
    };
\end{slide}

% =============================================================================
% SLIDE 10 — CHALLENGE 4: CLONAL BLAST RADIUS & FIREBREAKS
% =============================================================================
\begin{slide}{Act III \textbullet\ Five Hard Walls}{Challenge 4: Clonal Blast Radius \& Firebreaks}{10}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.52in) {%
    \fontsize{14.5}{20}\selectfont\color{ivory!92}
    Remember our \textbf{\color{gold}synthetic spore}: when 1,000 automated agents share the exact same weights and prompt, a single blind spot behaves like \textbf{\color{crimson}crop blight hitting a monoculture}.
  };

  % Contrast box
  \node[anchor=north west, fill=bgcard, draw=bordercol, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (0.72in, 4.48in) {%
      \cardbox{2.45in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{crimson} Human Error vs.\ Synthetic Error}\\[10pt]
        {\fontsize{13.5}{20}\selectfont\color{ivory!90}
        \textbullet\ A tired human rep makes \textbf{1 mistake} in an hour.\par\vspace{10pt}
        \textbullet\ 500 identical agents can make \textbf{5,000 identical mistakes in 10 seconds} before anyone notices.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!65, line width=1pt, rounded corners=8pt, text width=5.3in, inner sep=18pt, align=left]
    at (6.72in, 4.48in) {%
      \cardbox{2.45in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{cyanacc} Enterprise Firebreaks}\\[10pt]
        {\fontsize{13}{19.5}\selectfont\color{ivory!90}
        \textbullet\ \textbf{Shadow Mode First:} Drafts invisibly beside humans.\par\vspace{7pt}
        \textbullet\ \textbf{Deliberate Waiting Periods:} Time-lags beat hardware freezes (even Anthropic pauses 2--6 weeks internally).\par\vspace{7pt}
        \textbullet\ \textbf{Circuit Breakers:} Auto-pause if error or cost spikes.}
      }%
    };

  \node[anchor=south west, fill=bgcardhi, draw=gold!55, rounded corners=5pt, text width=11.45in, inner sep=11pt]
    at (0.72in, 0.76in) {%
      \fontsize{12}{16}\selectfont\color{ivory}\raggedright
      \textbf{\color{gold}Architect's Rule:} Never jump 0\% $\rightarrow$ 100\% on Day 1. Pitching a 2-week Shadow Mode isn't timid---it's frontier-grade engineering.
    };
\end{slide}

% =============================================================================
% SLIDE 11 — CHALLENGE 5: THE HUMAN WALL ("PILOT PURGATORY")
% =============================================================================
\begin{slide}{Act III \textbullet\ Five Hard Walls}{Challenge 5: The Human Wall (``Pilot Purgatory'')}{11}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.55in) {%
    \fontsize{14.5}{20}\selectfont\color{ivory!92}
    \textbf{\color{gold}Business Fundamentals \#1:} \textit{``Employee, manager, and owner want and fear different things.''}
  };

  % Three Chairs Cards
  \node[anchor=north west, fill=bgcard, draw=gold!65, line width=1pt, rounded corners=7pt, text width=3.45in, inner sep=16pt, align=left]
    at (0.72in, 4.65in) {%
      \cardbox{2.65in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{gold} The Executive / Owner}\\[12pt]
        {\fontsize{12.5}{19}\selectfont\color{ivory!90}
        \textbf{\color{emerald}Wants:} Margin, speed, competitive edge.\par\vspace{12pt}
        \textbf{\color{crimson}Fears:} Wasted budget, falling behind, or public embarrassment.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!65, line width=1pt, rounded corners=7pt, text width=3.45in, inner sep=16pt, align=left]
    at (4.72in, 4.65in) {%
      \cardbox{2.65in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{cyanacc} The Middle Manager}\\[12pt]
        {\fontsize{12.5}{19}\selectfont\color{ivory!90}
        \textbf{\color{emerald}Wants:} Predictable KPIs and calmer teams.\par\vspace{12pt}
        \textbf{\color{crimson}Fears:} Losing visibility or getting blamed when an AI agent slips up.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=emerald!65, line width=1pt, rounded corners=7pt, text width=3.45in, inner sep=16pt, align=left]
    at (8.72in, 4.65in) {%
      \cardbox{2.65in}{%
        {\fontsize{12}{14}\selectfont\bfseries\scshape\color{emerald} The Frontline Employee}\\[12pt]
        {\fontsize{12.5}{19}\selectfont\color{ivory!90}
        \textbf{\color{emerald}Wants:} Less tedious copy-paste drudgery.\par\vspace{12pt}
        \textbf{\color{crimson}Fears:} Being replaced---or babysitting a noisy tool that creates extra work.}
      }%
    };

  \node[anchor=south west, fill=bgcardhi, draw=crimson!55, rounded corners=5pt, text width=11.45in, inner sep=11pt]
    at (0.72in, 0.78in) {%
      \fontsize{13}{16}\selectfont\bfseries\color{ivory}
      Hard Truth: Technology rarely kills AI rollouts. \color{crimson}Unaddressed human fear kills AI rollouts.
    };
\end{slide}

% =============================================================================
% SLIDE 12 — FOUR UNFAIR OPPORTUNITIES FOR LARGE ENTERPRISES
% =============================================================================
\begin{slide}{Act IV \textbullet\ Unique Opportunities}{The Flip Side: Four Unfair Enterprise Advantages}{12}
  \node[anchor=north west, fill=bgcard, draw=gold!60, line width=1pt, rounded corners=7pt, text width=5.35in, inner sep=16pt, align=left]
    at (0.72in, 5.45in) {%
      \cardbox{1.55in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{gold} 1. Waking Up Institutional Memory}\\[8pt]
        {\fontsize{12.5}{18.5}\selectfont\color{ivory!90} Decades of tickets, clinical notes, and veteran engineering judgment---proprietary context no public model possesses---turned into live copilots.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!60, line width=1pt, rounded corners=7pt, text width=5.35in, inner sep=16pt, align=left]
    at (6.72in, 5.45in) {%
      \cardbox{1.55in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{cyanacc} 2. Solve Once, Replicate Everywhere}\\[8pt]
        {\fontsize{12.5}{18.5}\selectfont\color{ivory!90} Engineer one rock-solid, audited workflow in Zurich---then replicate that exact verified capability across 40 countries overnight.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=emerald!60, line width=1pt, rounded corners=7pt, text width=5.35in, inner sep=16pt, align=left]
    at (0.72in, 3.05in) {%
      \cardbox{1.55in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{emerald} 3. Breaking ``Impossible'' Backlogs}\\[8pt]
        {\fontsize{12.5}{18.5}\selectfont\color{ivory!90} Modernizing 40-year-old codebases and bridging siloed departments that used to cost \$50M and 5 years of manual labor.}
      }%
    };

  \node[anchor=north west, fill=bgcard, draw=ivory!45, line width=1pt, rounded corners=7pt, text width=5.35in, inner sep=16pt, align=left]
    at (6.72in, 3.05in) {%
      \cardbox{1.55in}{%
        {\fontsize{12.5}{15}\selectfont\bfseries\color{ivory} 4. The Human--Machine Dyad at Scale}\\[8pt]
        {\fontsize{12.5}{18.5}\selectfont\color{ivory!90} Pairing sharp people with tireless synthetic partners---elevating staff from manual data-wranglers into supervisors, architects, and builders.}
      }%
    };
\end{slide}

% =============================================================================
% SLIDE 13 — STEAL THIS PLAYBOOK (BRIDGE TO SALES FUNDAMENTALS!)
% =============================================================================
\begin{slide}{Act IV \textbullet\ Your SMB Superpower}{Steal This Playbook for Sales Fundamentals}{13}
  \node[anchor=north west, text width=11.6in] at (0.72in, 5.58in) {%
    \fontsize{13}{18}\selectfont\color{ivory!92}\raggedright
    \textbf{\color{emerald}Your SMB clients have an advantage Fortune 500s envy:} cleaner context, one decision-maker, and weeks (not years) to ROI. Bring these four enterprise habits to every pitch:
  };

  \node[anchor=north west, fill=bgcard, draw=gold!65, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=9pt]
    at (0.72in, 4.82in) {%
      \fontsize{12.5}{16.5}\selectfont\color{ivory}\raggedright
      \textbf{\color{gold}1. Sell the bottleneck, never ``AI'':} Ask \textit{``Where does your team lose the most hours waiting on reading, sorting, or drafting?''}
    };

  \node[anchor=north west, fill=bgcard, draw=cyanacc!65, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=9pt]
    at (0.72in, 4.02in) {%
      \fontsize{12.5}{16.5}\selectfont\color{ivory}\raggedright
      \textbf{\color{cyanacc}2. Bring up mistakes BEFORE the owner does:} Showing the harness, permission limits, and human approval click closes more deals than hype.
    };

  \node[anchor=north west, fill=bgcard, draw=emerald!65, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=9pt]
    at (0.72in, 3.22in) {%
      \fontsize{12.5}{16.5}\selectfont\color{ivory}\raggedright
      \textbf{\color{emerald}3. Propose Shadow Mode first:} \textit{``Let it draft beside your team for two weeks while humans still click Send.''}
    };

  \node[anchor=north west, fill=bgcard, draw=bordercol, line width=1pt, rounded corners=6pt, text width=11.45in, inner sep=9pt]
    at (0.72in, 2.42in) {%
      \fontsize{12.5}{16.5}\selectfont\color{ivory}\raggedright
      \textbf{\color{ivory}4. Win all three chairs:} ROI for the Owner \textbullet\ Visibility for the Manager \textbullet\ Relief from drudgery for the Staff.
    };

  \node[anchor=south west, fill=bgcardhi, draw=gold!80, line width=1.1pt, rounded corners=6pt, text width=11.45in, inner sep=10pt]
    at (0.72in, 0.72in) {%
      \fontsize{12}{16}\selectfont\color{ivory}\raggedright
      \textbf{\color{gold}``Intelligence is not GDP'' (Anthropic \& Stanford, Dec 2026):} Faster datacenter models \textbf{widen} the deployment gap---making workflow, harness \& trust builders \textit{\color{emerald}more} valuable, not obsolete.
    };
\end{slide}

% =============================================================================
% SLIDE 14 — CLOSING: WONDER + HUMILITY
% =============================================================================
\begin{slide}{Act V \textbullet\ Closing Mindset}{Boldness + Humility: The Winning Formula}{14}
  \node[anchor=north, align=center, text width=10.6in] at (6.667in, 5.15in) {%
    {\fontsize{23}{32}\selectfont\itshape\color{gold} ``Greet the synthetic mind with genuine wonder---\\[4pt] and unshakeable humility: the map is never the territory.''}
  };

  \draw[bordercol, line width=1pt] (3.2in, 3.85in) -- (10.1in, 3.85in);

  % Three bold pillars
  \node[anchor=north, fill=bgcard, draw=cyanacc!65, rounded corners=8pt, text width=3.3in, minimum height=1.85in, inner sep=14pt, align=center]
    at (2.6in, 3.45in) {%
      {\fontsize{18}{22}\selectfont\bfseries\color{cyanacc} Programs}\\[6pt]
      {\fontsize{13}{18}\selectfont\color{ivory!90} Calculate, enforce rules, check permissions, log the truth.}
    };

  \node[anchor=north, fill=bgcard, draw=gold!65, rounded corners=8pt, text width=3.3in, minimum height=1.85in, inner sep=14pt, align=center]
    at (6.667in, 3.45in) {%
      {\fontsize{18}{22}\selectfont\bfseries\color{gold} AI}\\[6pt]
      {\fontsize{13}{18}\selectfont\color{ivory!90} Reads, synthesizes, navigates ambiguity, and drafts.}
    };

  \node[anchor=north, fill=bgcard, draw=emerald!65, rounded corners=8pt, text width=3.3in, minimum height=1.85in, inner sep=14pt, align=center]
    at (10.73in, 3.45in) {%
      {\fontsize{18}{22}\selectfont\bfseries\color{emerald} Humans}\\[6pt]
      {\fontsize{13}{18}\selectfont\color{ivory!90} Own the relationship, judge the risk, and decide.}
    };
\end{slide}

% =============================================================================
% SLIDE 15 — LIVE 3-MINUTE CLASS EXERCISE
% =============================================================================
\begin{slide}{Act V \textbullet\ Live Exercise}{Your Turn: Diagnose This Client in 3 Minutes}{15}
  \node[anchor=north west, fill=bgcardhi, draw=gold!65, rounded corners=7pt, text width=11.45in, inner sep=16pt]
    at (0.72in, 5.45in) {%
      \fontsize{14.5}{21}\selectfont\color{ivory}
      \textbf{\color{gold}Client Scenario:} A \textbf{35-person regional HVAC \& plumbing company} misses 30\% of after-hours quote requests and takes 4 days to turn technician field notes into accurate customer invoices.
    };

  \node[anchor=north west, text width=11.4in, align=left] at (0.72in, 3.92in) {%
    \fontsize{15}{22}\selectfont\color{ivory!92}\raggedright
    \textbf{\color{cyanacc}1. The Chain:} Where is the slowest step in \textit{Create $\rightarrow$ Win $\rightarrow$ Keep}?\par\vspace{14pt}
    \textbf{\color{gold}2. The Split:} What should \textbf{AI read/draft} vs.\ what must a \textbf{program calculate}?\par\vspace{14pt}
    \textbf{\color{crimson}3. The Harness:} What is the agent strictly \textit{forbidden} to do without a human click?\par\vspace{14pt}
    \textbf{\color{emerald}4. The Room:} What does the \textbf{Owner} want, and what might the \textbf{Office Manager} fear?
  };
\end{slide}

% =============================================================================
% SLIDE 16 — OPEN Q&A
% =============================================================================
\begin{slide}{Act V \textbullet\ Open Discussion}{Questions \& Discussion}{16}
  \node[anchor=north west, text width=11.4in, align=left] at (0.72in, 5.25in) {%
    \fontsize{15.5}{22}\selectfont\color{ivory!92}\raggedright
    \textbf{\color{gold}Ask me anything about:}\par\vspace{14pt}
    \textbullet\ Real enterprise AI architectures inside Fortune 500 environments\par\vspace{10pt}
    \textbullet\ Why pilots fail in production---and how to prevent it\par\vspace{10pt}
    \textbullet\ Handling tough buyer objections on hallucinations, security, and ROI\par\vspace{10pt}
    \textbullet\ Or the deeper ideas behind \textit{The Species of the Non-Species}
  };

  \node[anchor=south west, fill=bgcard, draw=gold!55, rounded corners=8pt, text width=11.45in, inner sep=16pt]
    at (0.72in, 0.92in) {%
      {\fontsize{14}{18}\selectfont\bfseries\color{gold} Daniel E. Cogswell} \quad {\fontsize{12}{16}\selectfont\color{ivory!85} Cloud Architect, IBM Expert Labs \textbullet\ \textit{Personal views}}\\[6pt]
      {\fontsize{11.5}{16}\selectfont\color{muted} Open Monograph, Interactive Ontology, 384D Lab \& 2-Minute 3D Film: \texttt{\color{cyanacc}https://github.com/danutek/ai}}
    };
\end{slide}

\end{document}
"""


def main() -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    tex_path = BUILD_DIR / "slides.tex"
    tex_path.write_text(TEX_SOURCE.replace("__COVER_IMG__", str(COVER_IMG.resolve())), encoding="utf-8")

    cmd = ["xelatex", "-interaction=nonstopmode", f"-output-directory={BUILD_DIR}", str(tex_path)]
    for _ in range(2):
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("SLIDES XELATEX ERROR:", res.stdout[-1500:], res.stderr[-1500:])
            sys.exit(res.returncode)

    built_pdf = BUILD_DIR / "slides.pdf"
    OUT_PDF.write_bytes(built_pdf.read_bytes())
    print(f"SUCCESS: Built {OUT_PDF.relative_to(AA_DIR.parent)} ({OUT_PDF.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
