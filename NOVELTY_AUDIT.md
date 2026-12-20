# Novelty Audit — Evolution + Bounded RSI for Regulatory DNA Design

**Stage:** 0 (audit only — no model built, no novelty claimed)
**Search date:** 2026-12-20
**Core idea under audit:** Evolutionary search over regulatory DNA (promoter/enhancer)
sequences, where sequence → pattern (transcription-factor motifs / motif grammar) →
measured expression trait; plus *bounded recursive self-improvement* (RSI) of the search
policy itself — mutation/motif operators, exploration/exploitation balance, acquisition
rule, stopping rule — updated from campaign history, versioned, kept only if the new
policy version beats the previous one at **equal measurement budget on held-out real
MPRA labels**, rolled back otherwise; and tested for **cross-context transfer**
(medium / cell type / species).

> **Absence in this search is not proof of novelty.** This audit searched the public web
> and chased citations from the closest papers. It did not search every scholarly
> database (e.g. full Scopus/Web of Science), patents, theses, or non-English literature,
> and very recent preprints may be missed. The correct claim after Stage 0 is only:
> "no exact match was found in these searches on 2026-12-20." A stronger novelty claim
> requires a deeper database search and, ideally, a professor's judgement before any
> public post or proposal.

## 1. Exact-phrase searches run (2026-12-20)

| # | Exact phrase / query | What came back |
|---|---|---|
| 1 | `"recursive self-improvement" regulatory DNA promoter design evolutionary search policy` | No relevant regulatory-DNA RSI paper. General RSI/AI-policy material and unrelated omics work. |
| 2 | `"self-improving" "regulatory DNA" design active learning evolution policy transfer cell type` | Adjacent work only: Ctrl-DNA, regulatory active learning, self-improving seq2func review, DNA-CRAFT. No versioned/rollback evolutionary-policy RSI with held-out real-label transfer. |
| 3 | `"recursive self-improvement" "regulatory DNA" OR promoter OR enhancer design policy` | News/policy coverage of RSI at AI labs; nothing on regulatory DNA design. |
| 4 | `"self-improving" evolutionary algorithm sequence design MPRA promoter enhancer transfer` | TACO (RL CRE design), self-improving seq2func review, Evo 2 few-shot enhancer design preprint. No exact match. |
| 5 | Title/author searches: Shen et al. active learning regulatory DNA; TACO; AdaLead; Taskiran et al. synthetic enhancers; Learned Genetic Algorithms; EnzymeRSI; SILO; meta-learning adaptive operator selection | Each located and read at abstract/method level (Section 2). Citation chasing from these surfaced Ctrl-DNA, DNA-CRAFT, and the seq2func review. |

Synthetic spam/aggregator sites (e.g. freederia-type pages) were excluded as evidence.

## 2. Adjacent work that already exists

Each component of the idea exists somewhere. That is expected and healthy — the audit
question is only whether the *exact combination* exists.

### 2.1 Regulatory DNA active learning — Shen, Kudla & Oyarzún (2025)
"Optimization of regulatory DNA with active learning." Iterative loop: measure → train
model → sample/select next sequences. Tested on synthetic landscapes and an
experimentally characterised yeast promoter landscape; active learning beat one-shot
optimisation in epistatic landscapes; showed optimisation can leverage datasets from
different experimental conditions (cross-condition data use).
- **Overlap:** iterative measurement-budgeted regulatory DNA optimisation; cross-condition leverage.
- **Difference:** the *model* is retrained each round; the search policy itself is not
  versioned, self-updated from campaign history, and kept/rolled back by equal-budget
  held-out real-label comparison, with policy transfer as the central claim.
- Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC12553016/ ·
  https://pubmed.ncbi.nlm.nih.gov/41142759/ · DOI 10.1016/j.csbj.2025.09.033

### 2.2 TACO — RL regulatory DNA design (Yang et al., ICLR 2025)
"Regulatory DNA Sequence Design with Reinforcement Learning." RL fine-tunes a pretrained
autoregressive DNA model; reward includes inferred activator TFBS addition and repressor
TFBS removal. Evaluated on yeast promoters in two media and human enhancers in HepG2,
K562, SK-N-SH. Uses oracle/reward (surrogate) models for offline optimisation and final
scoring. Baselines include AdaLead and PEX.
- **Overlap:** same domain and even same contexts (yeast two media; three human cell lines); motif-aware rewards.
- **Difference:** a generative policy trained against surrogate oracles — not bounded RSI
  of an evolutionary search policy validated by equal-budget held-out *real* labels with
  rollback. Its oracle-based scoring is exactly the circularity our anti-circularity
  rules are designed to avoid.
- Sources: https://proceedings.iclr.cc/paper_files/paper/2025/file/b65b7e0d910fbb9f05b2c1d241e7ade1-Paper-Conference.pdf ·
  https://iclr.cc/virtual/2025/poster/30369

### 2.3 AdaLead — adaptive greedy evolutionary design (Sinai et al., 2020)
Seeds near the current best, recombines/mutates, ranks candidates with a surrogate model,
proposes the top batch. Hyperparameters: recombination rate, mutation rate, threshold κ.
- **Overlap:** evolutionary sequence design with within-campaign adaptation. Strong baseline we must beat.
- **Difference:** adaptation is inside one campaign against a surrogate; no cross-campaign
  recursive policy improvement, versioning, rollback, or context transfer test.
- Sources: https://arxiv.org/abs/2010.02141

### 2.4 Directed evolution of synthetic enhancers — Taskiran et al. (Nature 2024)
"Cell-type-directed design of synthetic enhancers." Deep-learning oracle-guided in-silico
evolution from random sequences; designed Drosophila and human enhancers validated in
fly and human-cell contexts. Selected mutations mainly destroyed candidate repressor
sites and created activator sites.
- **Overlap:** in-silico directed evolution of enhancers; direct evidence that motif
  grammar (activator creation / repressor destruction) is the mechanism selection acts on.
- **Difference:** fixed oracle + fixed evolution; no self-improvement of the search policy.
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC10830415/ · DOI 10.1038/s41586-023-06936-2

### 2.5 Learned Genetic Algorithms — Lange et al. (2023)
Selection and mutation-rate adaptation parameterised as attention modules, meta-evolved
on diverse optimisation tasks; generalised to unseen problems, dimensions, and budgets
(mainly BBOB / neuroevolution).
- **Overlap:** proves learned/meta-evolved GA operators and cross-task transfer already
  exist in general optimisation. We cannot claim "learned evolutionary operators" as new.
- **Difference:** not regulatory DNA, no MPRA labels, no motif operators, no biological
  context (medium/cell type) transfer.
- Source: https://arxiv.org/abs/2304.03995

### 2.6 EnzymeRSI (arXiv, 2026-11-04)
Dual-loop recursive self-improvement for enzyme design. Outer loop evolves harness
assets (prompts/pipelines/skills/subagents) without changing model weights; inner loop
develops predictors, training recipes, search operators, acquisition functions. Uses
paired comparisons, matched budgets, adoption/rollback. Reported ProteinGym mean
development Spearman +0.044 across five assays.
- **Overlap:** closest RSI framing — matched budgets and rollback are already used there.
  We cannot claim those mechanisms as new in themselves.
- **Difference:** enzyme/protein domain; harness/algorithm development rather than an
  evolutionary regulatory-DNA search policy tested for transfer across MPRA contexts.
- Sources: https://arxiv.org/abs/2611.06321v1 · https://arxiv.org/html/2611.06321v1

### 2.7 SILO — self-improvement imitation for protein design (Khanna & Grimm, arXiv 2026-05-26)
Hierarchical position-then-residue edit policy, stochastic beam search, UCB proxy
ensemble; policy updated by imitation on the best oracle-labelled trajectories across
eight protein fitness landscapes.
- **Overlap:** self-improving edit policy under an oracle budget.
- **Difference:** protein domain; oracle-labelled trajectories (surrogate circularity risk);
  no regulatory DNA / MPRA cross-context policy rollback.
- Source: http://arxiv.org/abs/2605.26690

### 2.8 Other adjacent regulatory-design methods found by citation chasing
- **Ctrl-DNA:** constrained RL for controllable cell-type-specific regulatory DNA design;
  autoregressive genomic language model, target-cell activity maximisation with
  off-target constraints, six human cell types. https://arxiv.org/html/2505.20578v1
- **DNA-CRAFT:** conditional discrete diffusion + Monte Carlo tree search for
  cell-type-specific regulatory DNA, trained on ENCODE registry (3.2M candidate
  elements). https://arxiv.org/html/2604.20488v1
- **Self-improving seq2func review:** argues sequence-to-function models should become
  continually refined/self-improving via targeted perturbation experiments, systematic
  evaluation, iterative updates, AI–experiment feedback. Conceptual precedent only; not
  an implemented versioned evolutionary search policy with rollback/equal-budget MPRA
  transfer. https://arxiv.org/pdf/2602.01230
- **Meta-learning adaptive operator selection** for evolutionary algorithms (e.g. LSTM
  operator selection, TSP): operator adaptation already exists generally.
  https://www.sciencedirect.com/science/article/pii/S1568494625012438
- **Evo 2 few-shot enhancer design** (bioRxiv preprint, 2026-10): in-context generation
  of enhancers + RL against a predictor reward; small wet-lab proof of concept.
  Adjacent generative design, not policy RSI.

## 3. What exists vs. what was not found

**Already exists (do not claim as new):**
- Evolutionary / directed-evolution design of promoters and enhancers (Taskiran; AdaLead).
- Active-learning optimisation of regulatory DNA under measurement budgets (Shen et al.).
- RL/generative CRE design in yeast two-media and human three-cell-line contexts (TACO, Ctrl-DNA, DNA-CRAFT).
- Learned/meta-evolved genetic-algorithm operators with cross-task transfer (Lange et al.).
- Recursive self-improvement with matched budgets and rollback — in enzyme design (EnzymeRSI).
- Self-improving edit policies under oracle budgets — in protein design (SILO).
- The concept of self-improving sequence-to-function models (review).

**Exact combination not found in these searches (candidate gap only):**

> Bounded recursive self-improvement of an evolutionary regulatory-DNA search policy —
> mutation/motif operators, exploration/exploitation, acquisition, and stopping — where
> each policy version is updated from campaign history, retained only if it beats the
> previous version at equal measurement budget on held-out real MPRA labels, rolled back
> otherwise, and tested for transfer to a held-out medium / cell type / species.

The defensible contribution, if results support it, is the *combination plus the
evaluation discipline* (real held-out labels, equal budget, rollback, transfer drop),
not any single ingredient.

## 4. Risks to the gap / what could close it
- A very recent preprint (post-2026-12-20, or missed by web search) doing policy-level
  self-improvement on MPRA data.
- Shen et al.'s cross-condition active learning being extended by its authors toward
  policy adaptation.
- EnzymeRSI/SILO methods being ported to regulatory DNA by others first.
- Mitigation: re-run this audit before any public claim; keep the claim narrow and
  empirical ("best-performing tested method under these conditions"), never "ideal model"
  or "first ever" without deeper verification.
