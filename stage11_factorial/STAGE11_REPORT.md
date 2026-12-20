# Stage 11 Report — Factorial Attribution + Online-from-v2 (development only)

**Date:** 2026-12-20 · Preregistered (`PREREGISTRATION_STAGE11.md`) before
running · Development units only: Siraj validation 28 CREs × 4 units +
Kircher validation 6 elements = 118 units, 34 clusters, seeds 0–2,
budget 200, 5,664 campaigns, 1,132,800 ledger rows. Sealed test sets
(Siraj 86 CREs, Kircher 23 elements) untouched. Nothing published.
**No confirmatory/RSI claim can come from this stage** (dev units seen
in Stages 8–10).

## Simple conclusion first

**Attribution is now clean, and online self-modification as designed is
harmful.** Genome score terms: **+1.32 pp**. Thompson operator
selection (vs greedy argmax, same score): **+1.18 pp**. Online theta
adaptation within campaign: **−3.12 pp** — it learns to destroy the
inheritance term (w_inh +0.47 → −0.40) from selection-biased queried
data, and the adoption gate cannot detect this because held-out-half
log-likelihood on the *queried* distribution improves while
counterfactual ranking utility collapses. Best cell is frozen genome +
Thompson selector (20.99%), beating frozen v2-greedy by +0.38 pp on dev
— a candidate for a future fresh-dataset test, not a claim. Nested
grouped CV for online-from-v2: **−0.17 pp, CI includes 0 — gate O1
FAIL.** Stronger shrinkage monotonically approaches frozen v2 from
below; the grid optimum is at the frozen boundary.

## Factorial cells (hit rate % @200, delta ≥ 0.30)

| Cell | Unit-wtd | Cluster-wtd | Siraj val | Kircher val |
|---|---|---|---|---|
| G0O0greedy (=Greedy-P) | 19.84 | 18.07 | 20.56 | 6.42 |
| G0O0thompson | 20.69 | 19.01 | 21.37 | 7.97 |
| G0O1greedy | 15.33 | 13.90 | 15.91 | 4.56 |
| G0O1thompson | 17.40 | 15.88 | 18.01 | 5.92 |
| G1O0greedy (=frozen v2) | 20.61 | 19.27 | 21.15 | 10.47 |
| **G1O0thompson** | **20.99** | **19.65** | **21.53** | **10.86** |
| G1O1greedy (online default) | 17.75 | 16.27 | 18.35 | 6.56 |
| G1O1thompson | 19.18 | 17.73 | 19.77 | 8.22 |

Dev prevalence is high (Siraj validation), so absolute levels are not
comparable to Stage 10 test; paired pp differences are the readout.

## Effects (paired, cluster bootstrap over 34 clusters, pp)

- **F1 genome main effect +1.32 CI [+0.83,+1.80]: PASS.**
- **F2 online main effect −3.12 CI [−3.73,−2.54]: FAIL (harmful).**
- **F3 Thompson−greedy +1.18 CI [+0.89,+1.51]: positive.** Earlier
  stages compared Thompson-with-plain-P(hit) against genome-greedy and
  Thompson lost; factorially, operator allocation and genome score are
  additive-ish gains, and their combination is the best cell.
- Interactions: G×O +1.57 CI [+0.84,+2.27] (online harms less when
  genome present — prior centre is better); G×S −0.55 CI [−0.83,−0.27]
  (Thompson gain smaller with genome: partial redundancy, both exploit
  locality); O×S +1.13 CI [+0.84,+1.45] (Thompson buffers online harm).
- Contrasts: v2−Greedy-P +0.76 CI [+0.02,+1.55] (cluster-wtd +1.20;
  dev echo of Stage 10's +1.08); **genome+Thompson − v2 +0.38 CI
  [+0.07,+0.69]**; online-default − v2 −2.85 CI [−3.60,−2.17];
  online+Thompson − v2 −1.43 CI [−1.98,−0.89].

## Online-from-v2 grid + nested grouped CV

Grid tau∈{2,10,50} × eta∈{0.25,0.5,1.0} (G1 greedy), cluster-weighted
pp vs frozen v2: tau2: −4.36/−4.63/−4.92; tau10: −2.61/−2.99/−3.22;
tau50: −0.12/−0.13/−0.22. Monotone in shrinkage: less online = less
harm, no interior optimum. Nested 5-fold grouped CV (inner selection
always tau50, eta 0.25–0.5): outer estimate **−0.17 pp CI
[−0.57,+0.19]**, wins 13/34 clusters — **O1 FAIL** (point <0, far from
+0.30 pp bar). All-dev selected candidate tau50/eta0.25 is therefore
**not frozen for a kill-test**; freezing it would be selecting the
least-harmful online variant, not a promising RSI.

Mechanism diagnosis: mean final theta (default online) [0.96, −0.40,
0.26, 0.72] vs frozen [1, 0.47, 0.38, 0.41]. Inheritance flips sign.
Within the queried set, high-inheritance points are disproportionately
queried after nearby hits and during local depletion, so associational
logistic fit on queried points learns anti-inheritance. Adoption gate
(held-out-half loglik on queried points, adoptions 7.4/18 batches)
validates prediction on the biased distribution, not acquisition
utility. Prediction ≠ counterfactual ranking value — same family of
failure as Stage 3 winner's curse, now measured factorially.

Redesign directions if online RSI is pursued (not run here):
sign-constrained theta (w_inh,w_nov ≥ 0); adapt only scalar
sharpness/redundancy; fit only on randomised exploration points with
logged propensities + off-policy evaluation; or meta-learn the online
update rule across campaigns (v2-style) instead of within-campaign
associational fitting. Each needs its own preregistration + fresh data
for any claim.

## Fresh saturation dataset audit (future kill-test)

Searched 2026-12-20; no labels downloaded/inspected.
- **GSE328309** "Functional evolution, modification, and derivatization
  of mammalian developmental enhancers" (GEO, public 2026-04-20):
  5 mouse parietal-endoderm enhancers, >35,000 variants incl.
  multi-hit saturation library, RAW tar 144.1 Mb TXT.
  https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=gse328309
  Only 5 independent elements — below the ≥20-cluster floor for a
  confirmatory kill-test alone; single-substitution subset and delta
  definition would need audit. Usable as small external sanity check.
- **Melnikov et al. 2012**: >27,000 variants of 2 inducible enhancers
  (synthetic CRE + IFNB). 2 clusters — sanity only.
  https://compbio.mit.edu/publications/Melnikov_NatureBiotechnology_12.pdf
- Kircher 2019 / Siraj 2026 remain the only many-element saturation
  MPRA sets found; both already used (test sets sealed/seen).
- Siraj 14 excluded diplotype CREs exist in the already-downloaded
  archive — not untouched, secondary use only with disclosure.
Conclusion: **no adequate fresh confirmatory dataset currently
identified.** Next kill-test must either wait for new data, combine
small sets with honest power limits, or pre-register a new arena.
Frozen candidate awaiting such data: **genome + Thompson selector**
(G1O0thompson exactly as implemented here), selected on dev —
selection disclosed, effect +0.38 pp dev is an upper-bound estimate.

## Verification
Ledger recomputation exact: 5,664 campaigns, budgets exact 200,
duplicates 0, max hit-rate diff 0.0, init identical across arms 100%.
Theta trajectories/adoption counts logged per campaign
(`results/full.json`). Code `code/stage11.py`,
`code/analyse_verify.py`; summary `results/summary_full.json`;
figure `results/stage11_figure.png`.

## Next ranked
1. Manuscript: add factorial attribution (genome + Thompson additive,
   online harmful) to Stages 5–10 amendment; terminology unchanged —
   still no online-RSI win anywhere.
2. Fresh-dataset watch / small-set sanity design for genome+Thompson
   candidate; do not re-test on sealed sets for decisions.
3. If online RSI pursued: sign-constrained / propensity-logged redesign
   above, preregistered, dev-first.
4. Explain-back before submission claims.
