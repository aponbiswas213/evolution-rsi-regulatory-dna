# Stage 2 Preregistration — Vaishnav Medium Transfer + Stronger RSI Proposer

**Written:** 2026-12-20, before any Stage 2 campaign was run. Marginal label
distributions (only) were inspected to choose the band; no arm outcomes were
seen. Apon chose Stage 2 (Vaishnav complex→defined transfer + stronger RSI
proposer) on 2026-12-20. The explain-back checkpoint (13 questions in
`STAGE1B_REPORT.md`) remains open and visible; Apon chose to run Stage 2
without delaying for it.

## 1. Question
Does a search policy (and surrogate prior) developed in **complex medium**
transfer to **defined medium** for narrow-band target-seeking, and does a
stronger RSI proposer — operator-level credit assignment with diverse
proposals — produce a policy that transfers better than the fixed policy?
Stage 1b diagnosis being tested: rollback worked, proposer was too weak
(2 distinct variants, 0/40 adopted).

## 2. Data
Vaishnav et al., *Nature* 2022, Zenodo record 4436477
(https://zenodo.org/records/4436477), *S. cerevisiae* random 80 bp promoters
(110 bp with constant flanks) driving YFP, expression label = fluorescence
sorting-bin weighted mean, scale 0–17 in both media.
Files used (only these):
- `complex_media_expression.h5` (250.8 MB, MD5
  `0f642b543000d4a1adee35bdaadcf1e8` — verified against record) and
  `defined_media_expression.h5` (168.3 MB, MD5
  `9534956b7e63ff69ae96db37010b7c07` — verified). NOTE: the .h5 files contain
  **expression values only, no sequences** (checked 2026-12-20), so sequences
  must come from the training text files:
- `complex_media_training_data_Glu.txt` (3.6 GB, record MD5
  `4983ec724b503f06e5f466a6c3aaea45`) and
  `defined_media_training_data_SC_Ura.txt` (2.5 GB, record MD5
  `bd94100c15d7575e265c002cf6e84712`) — MD5 verified after download before
  use; if verification fails, the run does not proceed on those files.
- Small README/test files for format checking only (MD5s verified).
Licence: **not displayed on the Zenodo record page** (checked 2026-12-20);
record is open access, data generated for the paper, GEO GSE163045/GSE163866.
Use here is non-commercial research with citation; data will not be
redistributed. This uncertainty is flagged, not hidden.

Label marginals (full .h5 arrays): complex n=31,349,363, mean 9.53,
median 10, 77.7% exact integers; defined n=21,037,407, mean 8.98, median 10,
69.7% exact integers.

## 3. Objective and band
Same narrow band as Stage 1b, both media: **expression in [13.25, 13.75]**
(13.5 ± 0.25). Prevalence from full marginals: complex **1.25%**, defined
**2.14%** — rare enough to demand precision, common enough to hit, and the
same absolute band in both media makes transfer drop interpretable.
Quantisation artifact (integer label mass) disclosed as in Stage 1b;
continuous secondary metric (mean |label − 13.5|) reported alongside.

**Primary metric (non-saturating): in-band hit rate at 10,000 queries in the
defined-medium transfer campaign**, real revealed labels only.
Secondary: mean |label−13.5|, queries to 50/100 in-band, in-band rate at
500/2,000, within-complex frozen-eval in-band rate, transfer drop
(complex-eval rate − defined rate, per arm/seed), surrogate Spearman on
defined test pool (predictions vs real), duplicate queries, proposals
generated/adopted and their diversity (distinct policy vectors).

**Success criterion (fixed now):** RSI arm's defined-medium in-band hit rate
(mean over 10 seeds) exceeds **both** fixed-evolution and greedy means, with
paired per-seed RSI−evolution difference > 0. Anything else is a null on
this criterion, reported as such. Beating random is not the bar.

## 4. Transfer design and leakage guards (exact)
Sequence-disjoint pools, sampled with fixed seed 20261220 from the training
files after exact/reverse-complement dedup within each sampled set:
- `complex_dev` 100,000 — complex labels; development campaigns.
- `complex_val` 25,000 — complex labels; RSI proposal validation ONLY.
- `complex_eval` 100,000 — complex labels; frozen-policy within-medium eval.
- `defined_campaign` 100,000 — defined labels; transfer campaigns.
- `defined_test` 25,000 — defined labels; final surrogate Spearman only.
Guards:
1. **No sequence appears in more than one pool** (canonical exact/RC hash
   disjointness enforced across all five pools; overlaps dropped from the
   later pool and counted). This is stricter than a paired same-sequence
   design: no candidate's complex label is ever known when it is queried in
   defined medium, and vice versa.
2. Near-duplicate guard as Stage 1: any val/eval/campaign/test sequence
   sharing an exact 27 bp segment (of the 80 bp variable region, same third)
   with a `complex_dev` sequence is removed and counted.
3. **No defined-medium label is used in development or in RSI adoption.**
   RSI adapts only during the complex development campaign; proposals are
   validated only on `complex_val`. The policy is then **frozen** for both
   frozen evaluations (complex_eval and defined_campaign). Defined labels
   are revealed only by querying in the transfer campaign (and defined_test
   is touched once, for reporting Spearman).
4. Hidden-label oracle: arms see a label only after querying that sequence;
   every query logged (arm, seed, phase, index, revealed real label, source
   operator, policy version). Surrogate outputs are predictions, never
   measurements. Unmeasured/invented sequences get no fitness; evolution
   remains pool-constrained (Stage 1 limitation, unchanged).
5. Identical seed set (200 random sequences, counted in budget) and batch
   size 500 for every arm/seed/phase; budgets 500/2,000 checkpoints,
   **10,000 primary**, 10 matched seeds (1000–1009) — as Stage 1/1b.

## 5. Arms and phases
Guided arms (greedy, evolution, RSI) each run, per seed:
- **Phase D (development, complex_dev, 10,000 queries):** band objective in
  complex medium. RSI may update its policy at 2,000-query segment
  boundaries (§6); evolution policy fixed; greedy has no policy.
- **Phase W (within-medium frozen eval, complex_eval, 10,000 queries):**
  policy frozen at end of Phase D; surrogate training set = Phase-D revealed
  complex labels (prior, 10,000) + labels revealed so far in Phase W.
- **Phase T (transfer, defined_campaign, 10,000 queries):** same frozen
  policy; surrogate training set = Phase-D complex prior + defined labels
  revealed so far in Phase T. This prior is the transfer vehicle for the
  surrogate; it is identical in procedure across guided arms (each arm's own
  Phase-D revealed set).
Random arm: Phase T only (no prior, by definition), plus Phase W for a
prevalence reference. Random is a baseline, not a transfer method.
Surrogate: same 6-mer ridge as Stage 1/1b (λ=10, predictions labelled).
No surrogate upgrade this stage — one change at a time (proposer + transfer).

## 6. Stronger RSI proposer (the preregistered change)
Policy is now an **operator mixture**. Operators (choice sources):
1. `inherit` — score = z(closeness) + w_inherit·z(similarity to in-band
   parents), as Stage 1b exploit.
2. `greedy` — pure predicted closeness to target.
3. `explore` — noisy score (noise scale = policy parameter).
4. `diverse` — predicted closeness penalised by similarity to already
   queried sequences (maximin-style diversity).
Policy parameters: mixture weights (4, simplex, each ≥0.02 so every
operator keeps generating credit data), `w_inherit`, `noise`, `top_parents`.
Default (fixed evolution + RSI start): weights inherit .55 / greedy .20 /
explore .15 / diverse .10, w_inherit 0.5, noise 0.30, top_parents 50.
Each batch of 500 is allocated across operators in proportion to weights.
**Operator credit assignment:** per operator, EMA (decay 0.5 per segment) of
in-band rate and mean |label−13.5| over queries that operator chose, in the
current campaign. Credit score = in-band rate − 0.02·mean error.
**Diverse proposal generation:** at each segment boundary, generate **8
distinct candidate policies**: (a) 3 credit-reweighted mixtures (softmax over
credit at temperatures 0.01/0.03/0.10, blended 50% with current weights),
(b) 2 single-operator boosts (best-credit operator +0.20 renormalised;
worst-credit operator halved renormalised), (c) 2 random Dirichlet
perturbations of current weights (concentration 20, seeded RNG),
(d) 1 parameter jitter (w_inherit/noise/top_parents moved one step in the
direction implied by inherit-vs-explore credit). Duplicates of current or
each other are regenerated once then dropped; distinct count logged.
**Adoption:** each candidate and the current policy run equal-budget
validation campaigns on `complex_val` (2,000 queries × 3 seeds, in-band hit
rate — non-saturating). Adopt the best candidate **only if** its mean beats
current mean by more than the between-seed SD of current; otherwise
**rollback** (keep current). Every proposal, its validation scores, credit
table, and decision are logged. Validation label access is disclosed as
extra complex-medium measurements spent on policy selection; it is not
counted in campaign budgets (as Stage 1/1b) and uses no defined labels.
Fixed evolution uses the default mixture throughout, all phases.

## 7. Reverse direction
Defined→complex is **secondary and optional**: only if the primary run
completes and compute allows, 5 seeds, same design with media swapped and
pools re-drawn disjointly. If not run, the report says so plainly.

## 8. Reporting commitments
STAGE2_REPORT.md with: per-arm mean±SD for all phases, transfer drop,
RSI vs fixed evolution (paired), proposals generated/distinct/adopted,
operator credit tables, failure cases, limitations, figure (cumulative
in-band hits in defined phase + transfer-drop bars), explain-back questions
(previous 13 plus transfer-specific), next decision (Gosai human cell-type
transfer vs proposer iteration vs surrogate upgrade). Nulls reported as-is.
No novelty or "ideal model" claim. Nothing published/posted.
