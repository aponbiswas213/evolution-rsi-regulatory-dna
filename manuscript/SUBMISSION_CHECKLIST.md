# Submission Checklist — NOT SUBMITTED

**Status: draft package only. Nothing has been submitted, posted, or
published. Do not submit until every blocker below is cleared by Apon
personally.**

## Blockers (must clear before any submission)
- [ ] **Explain-back checkpoint (44 questions for current Stages 1–12 manuscript)**: 22 in
  `STAGE3_REPORT.md` (accumulating Stages 1–3) plus questions 23–26 in
  `../STAGE4_REPORT.md` (locus-cluster splitting/ref-alt leakage,
  SK-N-SH vs K562 criterion, strict vs loose adoption/rollback, weak
  predictor still guiding), plus questions 27–41 in
  `STAGES5_10_AMENDMENT.md` §9, plus 42–44: factorial attribution
  (genome/Thompson/online effects), why online fit learns
  anti-inheritance and sign constraints repair but do not gain, and
  why frozen genome+Thompson awaits fresh data with no RSI claim. Apon must be able to explain, in his own
  words: promoter/enhancer, MPRA label and ceiling, motif grammar, fitness
  landscape, surrogate vs measurement, evolution vs RSI loops, equal
  budgets, rollback (all five stages, different reasons), transfer drop /
  lift, wet-lab claim limits, saturation vs target-seeking, band prevalence,
  sequence-disjoint pools, adoption counts, why greedy wins, shared motifs
  across media, surrogate λ, winner's curse, ensemble uncertainty, human cell-type transfer.
- [ ] **Read and approve the full manuscript** sentence by sentence;
  rewrite interpretation in his own judgement where needed. bioRxiv/medRxiv
  require human authors to shape, review, and stand behind AI-assisted
  work; AI cannot be an author, and uncritically AI-generated
  discussion/conclusions or fabricated references can be declined at
  screening.
- [ ] **Verify every reference** (full author lists, titles, volumes/pages,
  DOIs) — several are marked [Author to verify] in `MANUSCRIPT.md`,
  especially Shen et al., TACO, Taskiran et al., Lange et al., EnzymeRSI,
  SILO, Gosai et al. 2024 (full author list/volume/pages). Remove any reference that cannot be verified.
- [ ] **Confirm dataset licences**: DREAM CC BY (via OpenAIRE; confirm on
  Zenodo record 7395397), Vaishnav Zenodo 4436477, and Gosai Zenodo
  10698013 (licences not displayed on record pages when fetched). Do not
  redistribute data files.
- [ ] **Stage 4 amendment applied 2026-12-20** at Apon's acceptance
  (abstract/intro/methods/results/discussion/limitations/conclusions,
  Table 7, Figure 4). Apon to confirm final amendment wording personally
  sentence by sentence; SK-N-SH nominal edge must not be promoted to a
  success claim.
- [ ] **Stages 5–12 + RSI v2/v4 amendment applied 2026-12-20** at
  Apon's acceptance (title option A, v2/v4 included, replacement
  abstract + Stages 11–12, arena-dependence framing, absolute-pp +
  prevalence, terminology guard, adaptive-reuse disclosure, Tables
  8–15, Figures 5–11, Kircher/Siraj references, AI disclosure incl.
  ChatGPT/DeepSeek). Apon to confirm final wording sentence by
  sentence; verify Kircher/Siraj full citations and licences
  (MPRA-MNIST CC-BY-4.0, Siraj CC BY-NC 4.0).
- [ ] **Fill placeholders**: affiliation, corresponding email, ORCID
  (optional), author contributions, competing interests, funding,
  AI-assistance disclosure completeness (add any other AI tools used),
  data/code availability DOI.
- [ ] **Authorship decision**: sole author vs adding a supervisor/mentor.
  Strongly consider showing the draft to a professor (e.g. DUT lab) before
  posting; a mentor's judgement also strengthens the novelty framing.
- [ ] **Re-run novelty audit** immediately before any public claim
  (audit is dated 2026-12-20; absence ≠ proof of novelty; no "first/ideal"
  claims anywhere).

## bioRxiv preparation
- [ ] Choose subject category (e.g. Bioinformatics / Synthetic Biology /
  Genetics — author to decide).
- [ ] Convert `MANUSCRIPT.md` + `TABLES.md` + figures to a single PDF
  (figures embedded, legends included, tables readable).
- [ ] Abstract within bioRxiv limits; title/keywords final.
- [ ] Licence choice for the preprint (e.g. CC BY) — author's decision.
- [ ] Declare competing interests and funding in submission form.
- [ ] AI-use disclosure included in manuscript (already drafted; confirm
  wording matches current bioRxiv policy at submission time).
- [ ] Confirm no human/animal ethics approval is required (retrospective
  public yeast and human cell-line MPRA data only) and state data sources clearly.
- [ ] Corresponding author account, affiliation verification.

## Code/data release (before or with preprint)
- [ ] Create GitHub repository: code/, preregistrations, stage reports,
  manuscript/, results summaries/logs (check size; query logs are large),
  README with rerun commands from `REPRODUCIBILITY.md`.
- [ ] Exclude downloaded datasets from the repo (licence/size); provide
  download routes + MD5s instead.
- [ ] Add a code licence (author's choice, e.g. MIT) — decision needed.
- [ ] Archive a release on Zenodo for a citable DOI; insert DOI into
  manuscript data/code availability.
- [ ] Record exact Python/NumPy/SciPy/Matplotlib versions.
- [ ] Test rerun from a clean checkout (smoke mode at minimum).

## After posting (only if Apon decides)
- [ ] LinkedIn post linking preprint + code, honest negative-result framing.
- [ ] Consider workshop/journal submission later with a professor.
- [ ] Avoid predatory pay-to-publish journals soliciting by email.
