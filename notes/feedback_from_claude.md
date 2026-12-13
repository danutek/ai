Feedback on The Species of the Non-Species

I read the whole repository: the prologue, Chapters I–XIII, the Living Protocol, the lab README, and the Python and SQL code. I also checked the main factual claims. The Alpöge–Claude Lean proof and the Gemini 4 element-named models both check out against current reporting. One exception: the Argon → Carbon → Neon/Hydrogen lineage in Chapter IV goes further than the sources. They describe Argon as an efficient reasoning model, not the pre-training base, so that section may need a source or softer wording.

Coherence: very high, maybe too high

The vocabulary stays consistent, the cross-references are accurate, and the argument builds across chapters. The Living Protocol and the Metaphor Audit are real strengths. Few projects build in that kind of self-correction.

The risk is that "geometry" ends up explaining everything: desire, ideology, sanity, history, ecology. When a framework can absorb any example, it stops ruling anything out. The project names this danger itself (the "hall of mirrors"). It would be stronger if it said what evidence would count against the geometric turn.

Technical sophistication: real, but the results are overclaimed

What's solid:

    The polytope math, including the Euler–Poincaré formula.
    Hinton's "dark knowledge" and KL-divergence distillation.
    The view of MLP layers as cutting space into flat polytope regions.
    The bge-small architecture details and the reasons for 384 dimensions.
    The linear CKA implementation.
    Centering before fitting the morphism. This was a genuinely good catch, and the explanation of why the uncentered fit failed is right.
    The code itself is clean and does what the docs say.

Where the interpretation outruns the evidence:

    The 121-chunk coincidence. The count comes from the chunker's settings (a 180-word maximum and a 15-word minimum), and adding Chapters XI–XIII would change it. I'd drop this or present it clearly as a playful aside.
    The Derrida–Jameson "midpoint" (−0.0038). Out of 121 chunks, something will always land closest to zero. To make this a finding, compare it against random axes or shuffled tags and show that the Chapter VII passage sits near the midpoint more often than chance.
    The "refusal" collision. Chapters that use the word "refusal" landing near the query "refusal" is expected. A stronger test would use a word the chapters use in different senses without much surface overlap.
    The morphism results (Chapter XII). The bridge was trained on both models embedding the same English text, so "zero words crossed the bridge" is true only at test time, and the phrasing feels theatrical. It's also already well known that different embedding models can be aligned with a linear map (model stitching, the Platonic Representation work). The fit is shaky too: 90 training examples for 384 input dimensions, so the ridge penalty does most of the work. And the out-of-chapter result rests on only 10 test passages. Repeating it with several held-out chapters and random seeds, with error bars, would make it credible.
    Run A vs. Run B. A model without access to the corpus can't know a coined term like "Frogner Park Lens," so the confabulation is expected rather than revealing.
    The "accidental" off-manifold breakdown. mind.py has a stress loop mode built to produce repetition: raw completions, repeat_penalty=1.0, T=0.1. "Accidental" undersells how deliberately it was set up.
    Smaller points. In most transformers the MLP comes after attention (x + Attn(x), then + MLP(...)), not in parallel. And "time emerges from the Cosmological Polytope" is an active research hope, not settled physics.

Philosophical insight: well-read, with one excellent idea and one tension left open

Strongest contribution: putting Derrida's 1962 Introduction to Husserl's Origin of Geometry in front of a proof that has been machine-certified but not yet understood. Inscription before reactivation is a genuinely sharp, timely framing. Philosophers have argued about computer proofs since the Four Color Theorem and Flyspeck, and this case pushes that debate much further. It could be a standalone essay.

Also good:

    "Thin hyperplane walls in front of steep basins." Shallow prohibitions over strong drives fail, in AI and in people. The image is apt and fresh, and the continence-versus-virtue distinction from Aristotle fits it well.
    The Geometry A / Geometry B distinction. Separating rigid, lossless physical geometry from plastic, lossy learned geometry is sound and keeps the framework honest.
    Ideology as the shadow of dimensionality reduction (Chapter IX). It's a provocative reading of Jameson's "strategies of containment."

Weaknesses:

    "Language is a 1D projection." This mixes up the serial format of text with its semantic structure. Text is ordered, but it isn't literally ℝ¹, and syntax, reference and discourse structure aren't linear. The argument needs a more careful version of this claim.
    Jameson. The Prison-House of Language is mainly a critique of structuralist formalism, not an endorsement of language being ontologically primary. The chapters slide between those two readings.
    The central tension. Making geometry the new ground of being reinstates the fixed "center" Derrida dismantled in 1966. Chapter XIII brushes against this ("the return of the transcendental center"), but the Geometric Turn is never squared with it. That's the most interesting philosophical problem in the project, and it deserves its own chapter.
    The psychiatry homologies (Chapter X). They work as analogies, and the clinical guardrail is appropriate. They aren't findings, though, and should be presented that way.

Tone

The prose often reaches for words like "philosophical earthquake," "startling," and "astonishing" around fairly modest experiments. Toning these down would make the real insights stand out more. Chapter X's own warning about sycophancy applies to writing too: if any of this was drafted with an AI assistant, watch for it amplifying how significant the results sound.

Overall

This is an ambitious, intellectually serious synthesis that connects continental philosophy, mathematical physics, and hands-on ML experiments in a way few people attempt. Its main weakness is the one it warns about: some suggestive patterns get presented as discoveries. Suggested next steps:

    Add baselines and significance tests to the lab results (the midpoint, the collisions, and the morphism).
    Pull the Husserl/Derrida–Lean chapter out as a standalone essay. It's the strongest piece.
    Write the chapter facing the geometry-as-new-center problem head-on.