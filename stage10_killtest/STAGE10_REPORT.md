# Stage 10 Report — External Confirmation Kill-Test (Siraj SatMut)

**Date:** 2026-12-20 · Frozen genome/hybrid/endpoint before downloading
labels (FREEZE_MANIFEST.md); preregistered (PREREGISTRATION_STAGE10.md);
pilot on 28 validation CREs only; sealed test 86 CREs × 4 units
(R/A background × HepG2/K562) × 3 seeds × 4 arms = 4,128 campaigns,
825,600 ledger rows. Nothing published.

## Simple conclusion first

**Direction confirms, preregistered kill-test FAILS.** Frozen v2 beats
Greedy-P externally by +1.08 pp with cluster CI excluding 0 — but that is
only **+6.0% relative**, far below the ≥20% pass bar, because hit
prevalence here is ~14.5% (vs Kircher 4.8%), so the same absolute gain is
relatively diluted. Thompson again beats Greedy-P (+0.81 pp) but loses to
v2 (−0.27 pp): **no RSI claim.** The Kircher advantage is real but
smaller in relative terms on fresh elements; manuscript claims must be
downgraded from "~27% relative" to "~+1.1 pp absolute, ~6% relative at
this prevalence."

| Arm | Hit rate % @200 (delta≥0.30) | Mean delta | Best |
|---|---|---|---|
| hybrid_frozen | **19.02±8.40** | 0.035 | 1.71 |
| v2_frozen | 18.99±8.48 | 0.034 | 1.71 |
| thompson_original | 18.71±8.39 | 0.049 | 1.73 |
| Greedy-P | 17.91±8.45 | 0.045 | 1.69 |

Paired, CRE-cluster bootstrap (86 clusters, 10k resamples):
- **K1 v2−Greedy-P +1.080 pp CI [+0.685,+1.480], relative +6.0%
  CI [+3.7%,+8.6%], 58/86 CREs: FAIL** (CI>0 but relative <<20%).
- K1b hybrid−Greedy-P +1.112 pp CI [+0.707,+1.532], +6.2%: FAIL same way.
  Hybrid−v2 +0.032 pp CI [−0.093,+0.156]: tie, operator restriction
  again adds nothing.
- Thompson−Greedy-P +0.809 pp CI [+0.634,+0.992], +4.5%, 75/86 CREs —
  most consistent vs Greedy-P, smallest magnitude.
- **K2 Thompson−v2 −0.271 pp cluster CI [−0.584,+0.033]: FAIL.**
  Note naive campaign CI [−0.455,−0.088] would call this significant;
  clustering (ICC≈0.64–0.67) correctly widens it to include 0. This is
  exactly why cluster-robust inference was preregistered.
Consistent across cells (HepG2/K562) and backgrounds (R/A): ordering
hybrid≈v2>Thompson>Greedy-P in all four breakdowns.

## Dataset audit (ChatGPT claim verified, with corrections)
Siraj et al., Nature 2026, DOI 10.1038/s41586-026-10121-6. Archive
Zenodo 15297965, **CC BY-NC 4.0** (non-commercial; cite, no raw
redistribution), `data_satmut.zip` MD5 verified
0043848d7658ac5cf402634b9685102e. Paper: 128 CREs / 136 TARVs / 200-bp /
>170k substitutions / 284 backgrounds — claim accurate. Archive audit:
454,092 rows total; final-128 subset 341,152; primary R/A non-diplotype
subset **114 CREs, 228 backgrounds, 273,988 rows** (14 diplotype-pair
CREs excluded per preregistration); coverage mean 99.98%, min 96.8% of
600 mutants/unit; 0 missing labels, 0 duplicates; delta = log2Skew =
log2FC−baseline (identity max err 2e-15). **Kircher overlap: none** —
no coordinate overlap (±1 kb) and max 31-mer parent-sequence share 0.0
vs all Kircher elements. Split by sha256(CRE id): 28 validation /
86 test CREs. Surrogate prior = all Kircher SNVs only (n=39,170,
sigma=0.355); no Siraj label in prior.

## Pilot (validation only, no tuning)
Yield 99.93%, init hit prevalence 16.4%, Greedy-P 20.68% > random
16.32% (surrogate transfers), v2 21.46% / hybrid 21.54% / Thompson
21.52%. ICC across CREs 0.46–0.59 validation, 0.62–0.67 test — element
identity dominates campaign variance; effective sample is CREs, not
campaigns. All pilot gates passed; protocol unchanged for test.

## Interpretation
1. **Local-structure advantage generalises**: +1.08 pp externally vs
   +1.55 pp Kircher @200 — same order, somewhat smaller. It was not
   pure test-set reuse artefact.
2. **Relative-lift framing does not generalise**: at 14.5% prevalence,
   +20% relative demands +3.6 pp over Greedy-P, implausible for any
   acquisition tweak. Future bars should be absolute pp or
   prevalence-normalised (e.g. fraction of headroom), preregistered.
   Reporting-only: v2 captures 1.08/(100−17.91)=1.3% of remaining
   headroom; vs random-init prevalence lift 18.99/14.46=1.31×.
3. **Thompson RSI still not the winner** on fresh data either; its
   consistency (75/86 CREs vs Greedy-P) with smaller magnitude fits
   slow allocation learning. Terminology unchanged: meta-learned
   acquisition (v2/hybrid), operator-bandit mechanism (Thompson),
   not powerful RSI.
4. Mean delta favours Thompson/Greedy-P over v2/hybrid despite hit-rate
   ordering — genome trades mean for threshold hits, as in Kircher.

## Verification
Ledger recomputation: 4,128 campaigns, budgets exact 200, duplicates 0,
max hit-rate diff 0.0, init identical across arms 100%, generation yield
99.95%. Frozen parameters per FREEZE_MANIFEST (original v2, not tuned/
shrunk). Nulls/gate failures as-is.

## Next ranked
1. Manuscript: replace relative-lift claims with absolute pp +
   prevalence context; add Stage 10 as external confirmation of
   direction, failure of 20% bar.
2. If RSI claim pursued: mechanism must beat v2, not Greedy-P — new
   mechanism, preregistered on remaining untouched data (14 diplotype
   CREs + validation CREs are now seen; truly fresh data needed for
   another kill-test).
3. Explain-back before submission claims.
