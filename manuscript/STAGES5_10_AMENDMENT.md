# Stages 5–10 + RSI v2/v4 Amendment — APPLIED 2026-12-20 (plus Stages 11–12)

**Status: APPLIED to `MANUSCRIPT.md`/`TABLES.md`/figures/checklist on
2026-12-20 at Apon's acceptance, title option A, v2/v4 included, with
Stages 11–12 factorial/online results integrated. Nothing submitted
or published.** Prepared 2026-12-20;
extended 2026-12-20 with the Stage 10 external kill-test and renamed from
`STAGES5_9_AMENDMENT.md` to `STAGES5_10_AMENDMENT.md` (references in
`SUBMISSION_CHECKLIST.md` updated to match). Every number below was
verified against the `summary_full.json` files of Stages 5–10, `rsi_v2/`,
and `rsi_v4/` (verification table at the end).

## 0. What changes, in one paragraph

The current manuscript (Stages 1–4) concludes: bounded RSI never beats
greedy. Stages 5–10 + RSI v2/v4 do not overturn that in the original
pool-selection arena — they **bound** it. The defensible claim becomes
**arena dependence**:

1. **Pool arena** (rich fixed candidate pool, strong surrogate, narrow
   band): online RSI loses (Stages 1–4), meta-learned policy genome ties
   greedy (v2: 6.12% vs 6.11%, +0.009 pp, CI includes 0), context
   conditioning ties greedy and loses to the fixed genome (v4: +0.010 pp
   vs greedy, −0.222 pp vs v2).
2. **Specificity/generation arena with exact-match credit** (Stage 5):
   generation is entry-gate underpowered retrospectively (0.13%
   exact-match yield); Greedy-P is the strongest arm (2.09%); RSI's only
   win is learning to abandon generation (+0.428 pp vs fixed generation,
   still −0.660 pp vs Greedy-P).
3. **Saturation-mutagenesis arena** (Stages 6–9, Kircher 2019, generated
   mutants have real labels, 99.6–99.7% yield): the evolved v2 policy
   genome beats Greedy-P by **+1.48 to +1.82 pp** at 200 queries across
   Stages 6–8 (+1 pp practical bar cleared); operator-bandit (Thompson)
   RSI beats Greedy-P by +0.72 pp (Stage 6) but never beats the genome;
   hybrid/operator restriction adds ~0; re-tuning the genome on 6
   validation elements overfits (+1.28 pp apparent, −0.18 pp sealed);
   shrinkage + leave-one-element-out CV repairs the damage (−0.03 pp,
   tie) but creates no gain.

4. **External saturation kill-test** (Stage 10, Siraj et al. SatMut,
   frozen arms/endpoint before label download, 86 sealed test CREs):
   **direction confirms, preregistered gates fail.** Frozen v2 beats
   Greedy-P by **+1.08 pp** absolute (18.99% vs 17.91% @200, CRE-cluster
   CI [+0.685,+1.480] pp, 58/86 CREs) — but at ~14.5% hit prevalence
   that is only **+6.0% relative**, far below the ≥20% K1 pass bar
   (K1/K1b fail). Thompson beats Greedy-P (+0.81 pp) but loses to v2
   (−0.27 pp, cluster CI includes 0; K2 fails): **no RSI claim.**
   Manuscript framing must therefore be **absolute pp + prevalence
   context everywhere**: the Kircher "+1.48 to +1.82 pp" stands, any
   "~27% relative" phrasing is deleted/not introduced, and the external
   effect is reported as ~+1.1 pp absolute, ~6% relative at 14.5%
   prevalence. Relative-lift bars do not transport across prevalences
   (+20% at this prevalence would demand ~+3.6 pp over Greedy-P).

Terminology discipline (must survive into the manuscript): the saturation
winner is a **meta-learned/evolved acquisition policy**, not online RSI;
Thompson allocation is the RSI mechanism and it is second. Do not write
"RSI beats greedy" without the arena qualifier and the mechanism
distinction.

## 1. Title options (Apon chooses; current title becomes inaccurate)

Current: *Bounded recursive self-improvement of an evolutionary search
policy does not beat greedy active learning under equal measurement budget
on real MPRA data* — now false as a blanket statement (saturation arena).

- **Option A (recommended, arena-dependence):** *Arena dependence of
  evolved and self-improving search policies for regulatory DNA design:
  ties with greedy in pool selection, gains over Greedy-P in saturation
  mutagenesis, under equal measurement budget on real MPRA data*
- **Option B (shorter):** *When does policy evolution beat greedy?
  Equal-budget retrospective campaigns on real MPRA data across pool,
  specificity, and saturation-mutagenesis arenas*
- **Option C (conservative, keeps negative framing):** *Bounded recursive
  self-improvement does not beat greedy in pool-based regulatory DNA
  search, but an evolved acquisition policy beats Greedy-P where local
  mutational structure is measurable*

## 2. Abstract — proposed replacement (exact text)

> Regulatory DNA design — choosing promoter or enhancer sequences that
> produce a desired gene-expression level — can be framed as search over
> sequence patterns (sequence → pattern → trait). We asked whether
> evolving the search policy itself, or letting it recursively improve
> itself under equal measurement budget with held-out-label validation
> and rollback, beats greedy active learning. We tested this in
> preregistered retrospective campaigns replaying measurement campaigns
> on real massively parallel reporter assay (MPRA) data, hiding labels
> and revealing them only for queried sequences, across three arenas.
> In **pool selection** (6,739,258 DREAM yeast promoters; Vaishnav yeast
> complex→defined medium transfer; Gosai human HepG2→K562/SK-N-SH
> transfer), guided search beat random ~2–3× and transferred across
> contexts, but online policy RSI never beat greedy (weak proposer:
> 0/40 proposals adopted, tie; strict validation: −0.209 pp vs greedy in
> transfer; loose validation after a surrogate upgrade, Spearman
> 0.599→0.741: −0.480 pp, winner's curse; human transfer: criterion
> failed in K562, nominal within-noise edge in SK-N-SH). A meta-learned
> policy genome evolved over inner campaigns stopped losing (6.12% vs
> greedy 6.11% in-band, paired +0.009 pp, CI [−0.053,+0.071], a tie;
> meta-learning ablation +0.86 pp, shrinkage/nested validation
> +0.19 pp), and context-conditioning that genome on campaign state
> tied greedy (+0.010 pp) while losing to the fixed genome (−0.222 pp),
> winning only under a weak surrogate. In a **specificity arena**
> (HepG2-high/K562-low/SK-N-SH-low, literal generation credited only on
> exact match to a measured sequence), retrospective generation was
> entry-gate underpowered (0.13% exact-match yield); probabilistic
> Greedy-P was strongest (2.09% vs greedy 1.69%), and RSI's sole win was
> learning to abandon generation. In a **saturation-mutagenesis arena**
> (Kircher et al. 2019; ~99.8% of single substitutions measured, so
> generated mutants carry real labels; 23 held-out elements), the
> evolved policy genome beat Greedy-P by +1.48 to +1.82 percentage
> points at 200 queries (8.19–8.45% vs 6.61–6.70% activating-mutant hit
> rate, clearing a preregistered +1 pp practical bar), because
> inheritance/novelty/redundancy terms exploit local hotspot structure
> the surrogate cannot predict; operator-bandit RSI also beat Greedy-P
> (+0.72 pp) but never the genome, operator restriction added nothing
> (−0.03 pp), and re-tuning the genome on six validation elements
> overfit them (+1.28 pp apparent, −0.18 pp sealed; shrinkage with
> leave-one-element-out cross-validation repaired this to a tie).
> An external kill-test on fresh saturation data (Siraj et al.; arms and
> endpoint frozen before label download; 86 sealed test CREs, 4,128
> campaigns) confirmed the direction but failed its preregistered gates:
> frozen genome 18.99% vs Greedy-P 17.91% @200, +1.08 pp absolute
> (CRE-cluster CI [+0.685,+1.480] pp), yet only +6.0% relative at ~14.5%
> hit prevalence, below the ≥20% confirmation bar; Thompson again beat
> Greedy-P (+0.81 pp) but not the genome (−0.27 pp), so no RSI claim is
> made. All saturation effects are therefore reported in absolute
> percentage points with prevalence context, not relative lift.
> Conclusion: policy evolution's value is arena-dependent — no gain
> where a rich pool and strong surrogate make greedy near-optimal, real
> gain where revealed labels expose local structure — and validation
> statistics (campaign noise, regime mixture, validation-element count, prevalence-dependent effect framing)
> are the binding constraint on self-improvement at every level tested.

Keywords add: *saturation mutagenesis; meta-learning; arena dependence;
Greedy-P; external validation*.

## 3. Introduction — exact changes

- Para 2 (related work): add Greedy-P/probabilistic acquisition as the
  strong baseline the later stages adopt; add saturation-mutagenesis
  MPRA (Kircher et al. 2019; Siraj et al. SatMut as the external
  confirmation dataset) as the arena where generated mutants have
  real labels; novelty-audit sentence updated: combination now includes
  cross-arena comparison; still no "first" claim.
- Para 3 (design choices): add third choice — **arena as an experimental
  variable**: same equal-budget discipline, three arenas differing in
  candidate access (pool / exact-match generation / measured mutants)
  and objective (band / specificity / activation).
- Para 4 (roadmap): replace "We report five stages…" with: Stages 1–4
  pool arena; RSI v2 meta-learned genome and v4 context conditioning;
  Stage 5 specificity+generation; Stages 6–9 saturation arena (hybrid,
  tuning, shrinkage); Stage 10 frozen external kill-test on Siraj SatMut.
  State up front that Stages 7–9 reuse the Stage 6 test elements
  (adaptive reuse disclosure, see §7), which is exactly why Stage 10
  used fresh elements with arms/endpoint frozen before label download.

## 4. Methods — exact additions

- **Datasets:** add Kircher et al. 2019 saturation MPRA (DOI
  10.1038/s41467-019-11526-w; processed table MPRA-MNIST Zenodo
  17453603, CC-BY-4.0, MD5 `eacbb118660a3bd39575d88b1a03f7a7` verified;
  SNVs only, ~99.8% of single substitutions measured per element;
  6 validation + 23 test elements; prior excludes same base element).
  Add Stage 5 Gosai specificity definition (HepG2 ≥1.0, K562 <0.5,
  SK-N-SH <0.5 log2FC; prevalence 0.84% pool; locus-disjoint
  prior/val/campaign; exact-match-only credit for generated sequences).
  Add Siraj et al. SatMut (DOI 10.1038/s41586-026-10121-6 [author to
  verify full citation]; Zenodo 15297965, **CC BY-NC 4.0** —
  non-commercial, cite, no raw redistribution; `data_satmut.zip` MD5
  `0043848d7658ac5cf402634b9685102e` verified; audit: 454,092 rows,
  final-128 subset 341,152, primary R/A non-diplotype subset 114 CREs /
  228 backgrounds / 273,988 rows, 14 diplotype-pair CREs excluded,
  coverage mean 99.98% / min 96.8% of 600 mutants per unit, 0 missing
  labels, 0 duplicates, delta = log2Skew identity verified, no Kircher
  overlap by coordinates ±1 kb or 31-mer parent share).
- **Arms:** add Greedy-P (P(in band / specificity) under calibrated
  surrogate), meta-learned genome (v2; champion parameters listed),
  context-conditioned genome (v4; state features listed, decision-time
  computable only), generation arms (fixed mix, best-fixed
  [0,0.5,0.3,0.1,0.1], Thompson operator bandit, hybrid and its two
  ablations), tuned/shrunk genomes (Stage 8/9 selection protocols).
- **Meta-learning protocol (v2/v4):** inner campaigns, nested validation,
  shrinkage adoption, sealed transfer/regimes; fairness ledger
  (meta-training labels/prior available to greedy arms; equal test
  budget); v4 regime matrix T1–T8 and shuffled/zero-state ablations.
- **Stage 5–9 protocols:** budgets (5,000 specificity; 200 primary /
  500 / 1,000 scaling saturation), seeds (8; 6×23 elements = 138 paired
  units), gates per stage, entry-gate yields, LOEO-CV shrinkage path,
  Thompson variants and consolidation freeze. Preregistration files
  cited per stage; amendments disclosed (Stage 5 Amendments 1–3 timing;
  Stage 7 Amendment 1; Stage 9 pre-run freeze amendment).
- **Stage 10 kill-test protocol:** genome/hybrid/Thompson/Greedy-P,
  endpoint (delta ≥ +0.30, same threshold as Kircher), surrogate
  (Kircher-SNV-only prior, n=39,170, sigma=0.355; no Siraj label in
  prior) and protocol frozen in `FREEZE_MANIFEST.md` **before**
  downloading Siraj labels; preregistered gates K1 (v2 relative lift
  ≥+20% vs Greedy-P AND cluster-CI lower bound >0), K1b (hybrid,
  secondary), K2 (Thompson beats v2 with CI lower bound >0 AND itself
  ≥+20% vs Greedy-P; anything less = no RSI claim). Split by
  sha256(CRE id): 28 validation CREs (pilot only, no tuning) / 86 sealed
  test CREs × 4 units (R/A background × HepG2/K562) × 3 seeds × 4 arms
  = 4,128 campaigns @200 queries, 825,600 ledger rows. Inference:
  CRE-cluster bootstrap (86 clusters, 10,000 resamples) primary — ICC
  ≈0.62–0.67, so effective sample is CREs, not campaigns; naive
  campaign CIs reported only to show the clustering effect, never for
  gates. Pilot (validation only): yield 99.93%, prevalence 16.4%,
  Greedy-P 20.68% > random 16.32%, all pilot gates passed, protocol
  unchanged.

## 5. Results — new subsections (exact headline numbers)

### 5.1 RSI v2: meta-learning ties greedy (pool arena)
6.12±0.04% vs greedy 6.11±0.05%, paired +0.009 pp CI [−0.053,+0.071];
beats UCB (+0.175), Greedy-P (5.85%), fixed evolution (5.54%), RSI v1
(5.61%), bandit v3 (5.64%), random (2.12%). Ablations: no-meta 5.26%
(meta +0.86 pp), no-shrinkage 5.93% (+0.19 pp), no-uncertainty 6.15%
(uncertainty not the active ingredient). Practical +1/+2 pp gates not
met. Absolute rates not comparable to Stage 3 (hashed surrogate).

### 5.2 RSI v4: conditioning is real, net gain ≈ 0
Pooled v4−greedy +0.010 pp CI [−0.078,+0.100]; v4−v2 −0.222 pp
CI [−0.310,−0.137]; v4−shuffled +1.127 pp; v4−zero +0.096 pp (NS).
Weak-surrogate regime win (5.456% vs greedy 5.143%, v2 5.120%, 8/8
seeds); greedy-favourable loss −0.350 pp. Gates G-A–G-D failed, G-E
passed. Diagnosis: sigma_scale saturating 0.4→2.5 late-campaign;
regime-mixture winner's curse (nested +0.841 pp → sealed tie).

### 5.3 Stage 5: specificity arena, generation entry-gate failure
Greedy-P 2.09±0.14% > greedy/pool-evo 1.69±0.12% > RSI v5 1.43±0.14% >
generation-fixed 1.01±0.09% > random 0.84±0.08% (@5,000, 8 seeds).
RSI v5 −Greedy-P −0.660 pp (0/8), −fixed-generation +0.428 pp (8/8) via
gen_frac 0.50→0.086 (win-by-abandoning). Exact-match yield 0.13%
(25/19,000); yeast 0/44,448. Gates vs greedy failed. Methods result:
retrospective exact-match credit understates wet-lab generation.

### 5.4 Stage 6: saturation arena, first wins over Greedy-P
@200, 23 elements×6 seeds: v2 genome 8.19±7.96%, best-fixed 7.75%,
Thompson RSI 7.42%, generation-fixed 7.07%, Greedy-P/greedy 6.70%,
random ~4.8–4.9%. Paired: RSI−Greedy-P +0.721 pp CI [+0.464,+0.982]
(G1 pass, +1 pp bar not met); RSI−v2 −0.761 pp (G2 fail);
v2−Greedy-P +1.482 pp CI [1.000,1.993]. Yield 99.65%. Local exploitation
is the signal; bandit allocation tax is the RSI deficit.

### 5.5 Stage 7: hybrid = genome; Thompson catches up to parity
Hybrid 8.13% vs Greedy-P 6.61%: +1.518 pp CI [0.920,2.181] (practical
bar pass; v2 alone +1.551 pp). Hybrid−v2 −0.033 pp (tie); operator
value ≈0 at all checkpoints; genome value +1.127 pp. Thompson−v2:
−0.922 @200 → −0.396 @500 → −0.129 @1000 (tie; depletion caveat,
55–74% of universes consumed; Greedy-P late incremental 4.92% > v2
4.63% in 501–1000).

### 5.6 Stage 8: tuning overfits validation elements
Tuned 8.27% vs original 8.45% @200 sealed: −0.178 pp CI [−0.598,+0.225]
(G1 fail), despite +1.28 pp on fresh validation seeds; tuned−Greedy-P
+1.641 pp but original +1.819 pp. Fast Thompson +0.101 pp @200 (CI
includes 0), behind original by @500/1000; parity gate failed.
Validation-element count, not seed count, is the binding constraint.

### 5.7 Stage 9: shrinkage repairs, creates nothing
LOEO λ*=0.125 (+0.299 pp, CI includes 0); shrunk 8.42% vs original
8.45%: −0.029 pp tie (G1 fail); shrunk−Greedy-P +1.790 pp (original
+1.819 pp). Consolidation +0.122 pp @500 vs fast, still −0.033/−0.131 pp
vs original Thompson. Recommendation: stop tuning on 6 elements.
Adaptive-reuse disclosure mandatory (see §7).

### 5.8 Stage 10: external kill-test — direction confirms, gates fail
@200 (delta ≥0.30), 86 CREs × 4 units × 3 seeds: hybrid_frozen
19.02±8.40%, v2_frozen 18.99±8.48%, thompson_original 18.71±8.39%,
Greedy-P 17.91±8.45%; init hit prevalence 14.46%; generation yield
99.95%. Paired, CRE-cluster bootstrap: **K1 v2−Greedy-P +1.080 pp
CI [+0.685,+1.480], relative +6.0% CI [+3.7%,+8.6%], 58/86 CREs —
FAIL** (CI excludes 0, relative lift <<20% bar); K1b hybrid−Greedy-P
+1.112 pp CI [+0.707,+1.532], +6.2% — FAIL same way; hybrid−v2
+0.032 pp CI [−0.093,+0.156], tie (operator restriction again adds
nothing); Thompson−Greedy-P +0.809 pp CI [+0.634,+0.992], +4.5%,
75/86 CREs (most consistent, smallest magnitude); **K2 Thompson−v2
−0.271 pp cluster CI [−0.584,+0.033] — FAIL** (naive campaign CI
[−0.455,−0.088] would wrongly call it significant; clustering with
ICC ≈0.64–0.67 correctly widens it — why cluster-robust inference was
preregistered). Ordering hybrid≈v2>Thompson>Greedy-P in all four
cell/background breakdowns. Mean delta favours Thompson (0.049) /
Greedy-P (0.045) over v2 (0.034) / hybrid (0.035): genome trades mean
for threshold hits, as in Kircher. Reporting-only prevalence framing:
v2 captures 1.08/(100−17.91) ≈1.3% of remaining headroom; lift vs
init prevalence 18.99/14.46 = 1.31×. Verification: 4,128 campaigns,
budgets exact, duplicates 0, max recomputed hit-rate diff 0.0, init
identical across arms. **Wording rule: absolute pp + prevalence
(14.5% here vs ~4.8% Kircher); no "~27% relative" claim; no RSI
claim — Thompson is second again on fresh data.**

## 6. Discussion / Limitations / Conclusions — exact changes

- Discussion: replace "bounded RSI did not beat greedy under any tested
  configuration" with arena-dependence framing (§0); three binding
  constraints unified: validation-campaign noise (Stage 3), regime
  mixture (v4), validation-element count (Stages 8–9) — same winner's-
  curse family at three levels. Add Stage 10: the local-structure
  advantage generalises externally in absolute terms (+1.08 pp vs
  +1.55 pp Kircher @200, same order, somewhat smaller — not pure
  test-set-reuse artefact), but relative-lift framing does not
  transport across prevalences; future confirmation bars should be
  absolute pp or prevalence-normalised (e.g. fraction of headroom),
  preregistered. Gates K1/K1b/K2 all failed and must be reported as
  failed, not re-barred post hoc. Mechanism ranking: score-embedded local
  structure (genome) > operator allocation learning (Thompson) > online
  policy proposal/adoption (v1) in saturation arena; all ≈ greedy in
  pool arena. Greedy-P as required baseline (Stage 5 +0.408 pp over
  margin greedy). Entry-gate yield as evaluation-design requirement for
  generation claims.
- Limitations: add (i) saturation objective is activation, not
  specificity/band; single-mutant neighbourhood only, no measured
  doubles; (ii) Stages 7–9 reuse Stage 6 test elements — pre-registered
  re-tests, not pristine confirmatory; Stage 8/9 validation elements
  reused from Stage 6 pilot; (iii) hashed surrogate in v2/v4, absolute
  rates not cross-comparable; (iv) Stage 5 exact-match credit
  understates real generation; (v) retrospective only — no wet-lab
  claim anywhere, saturation hits are measured mutants, not designed
  promoters; (vi) Stage 10 endpoint is the same activation threshold
  (delta ≥0.30) at much higher prevalence (14.5% vs ~4.8% Kircher), so
  cross-dataset comparisons are absolute-pp only; Siraj data are
  CC BY-NC 4.0 (no raw redistribution); validation + diplotype CREs are
  now seen, so another kill-test needs truly fresh data.
- Conclusions: arena-dependence conclusion, externally direction-
  confirmed but gate-failed (Stage 10) + recommendations (equal-
  budget Greedy-P controls, entry-gate yields, budget validation,
  shrinkage, validation-element count, absolute-pp + prevalence
  framing, cluster-robust inference, report nulls and failed gates).

## 7. Tables, figures, references, disclosures

- New Tables 8–13 in `TABLES.md`: v2 arms+ablations; v4 per-regime;
  Stage 5 specificity; Stages 6–7 saturation @200/500/1000; Stages 8–9
  tuning/shrinkage audit; Stage 10 kill-test (arms, paired cluster CIs,
  K1/K1b/K2 gate verdicts, prevalence). (Not yet drafted — draft on
  acceptance.)
- New Figures 5–9: copy `rsi_v2/results/rsi_v2_figure.png`,
  `rsi_v4/results/rsi_v4_figure.png`,
  `stage5_generation/results/stage5_figure.png`, one saturation
  figure (stage6/7/8/9 figures exist; pick/compose on acceptance —
  do not squeeze), and `stage10_killtest/results/stage10_figure.png`.
- References add: Kircher et al. 2019 *Nat Commun* DOI
  10.1038/s41467-019-11526-w [author to verify full author list];
  MPRA-MNIST Zenodo 17453603 CC-BY-4.0; Siraj et al. *Nature* 2026 DOI
  10.1038/s41586-026-10121-6 [author to verify full author list/title];
  SatMut Zenodo 15297965 CC BY-NC 4.0.
- Data availability add Kircher/Zenodo 17453603 and Siraj/Zenodo
  15297965 (CC BY-NC 4.0, no raw redistribution); code availability add
  stage5–10 + rsi_v2/v4 folders.
- AI-assistance disclosure: add ChatGPT and DeepSeek as auxiliary
  critique/design inputs under author's direction (reports saved in
  repo; external claims adopted only after local verification;
  DeepSeek's unverified external numbers not used). Author to confirm.
- Adaptive-reuse disclosure (Stages 7–9) must appear in Methods and
  Limitations, not only stage reports; Stage 10 is the pristine
  external counterpart (frozen before label download) and its failed
  gates must appear in abstract/results, not only limitations.

## 8. RSI v2/v4 inclusion decision package

**Recommendation: include both, as §5.1–5.2, in the same manuscript.**
Rationale: (1) v2 genome is the saturation-arena winner — Stages 6–9
are uninterpretable without its origin; excluding v2 while including
Stages 6–9 would hide provenance. (2) v2/v4 complete the pool-arena
arc (lose → tie → conditioning tie) that makes arena dependence a
finding rather than a post-hoc story. (3) Splitting into two papers
leaves the Stages 1–4 paper with a conclusion now known to be
arena-bounded.
**Cost:** manuscript grows ~4,450 → ~7,500 words (incl. Stage 10); explain-back grows
(see §9); hashed-surrogate non-comparability must be explained.
**Alternative if Apon prefers speed:** submit Stages 1–4+v2 (pool arena,
tie conclusion) first, saturation (incl. Stage 10) as second paper — but then title/
abstract must scope claims to pool arena explicitly.
Decision needed from Apon before applying this amendment.

## 9. Explain-back checkpoint — proposed expansion 26 → 41

New questions 27–41 (Apon must explain in own words):
27. Why does greedy become near-optimal in a rich pool with a strong
    surrogate, and what room is left for RSI there?
28. Meta-learned genome vs online RSI: what is frozen, what adapts?
29. Why did meta-learning (+0.86 pp) help where online adoption failed?
30. Context conditioning: shuffled-state vs zero-state ablation — which
    is the honest comparator and why?
31. Regime-mixture winner's curse (v4) vs validation winner's curse
    (Stage 3): same family, different level — explain.
32. Greedy-P vs margin greedy: why did probabilistic acquisition win
    the specificity arena?
33. Exact-match credit: why 0.13% yield understates wet-lab generation,
    and why invented fitness is still banned.
34. Saturation arena: why do generated mutants have real labels there,
    and what objective is actually tested (activation ≠ specificity)?
35. Why does the v2 genome beat Thompson RSI in saturation (score-
    embedded local structure vs allocation tax)?
36. Hybrid ablation logic: operator value ≈0, genome value +1.13 pp.
37. Tuning overfit: fresh seeds guard seed noise, not element
    overfitting; why shrinkage+LOEO repaired but created no gain.
38. Adaptive reuse: why Stages 7–9 are re-tests, not pristine
    confirmatory evidence, and what that limits.
39. Stage 10 prevalence: why +1.08 pp is +6.0% relative at 14.5%
    prevalence but would be ~27% at Kircher prevalence, and why the
    manuscript reports absolute pp + prevalence, never relative lift
    alone.
40. Cluster inference: ICC ≈0.65 means effective sample is 86 CREs, not
    4,128 campaigns; why the naive CI for Thompson−v2 is wrong for gates.
41. Kill-test logic: direction confirms yet K1/K2 fail — why gates are
    not re-barred post hoc, and why Thompson beating Greedy-P still
    licenses no RSI claim (must beat v2).

## 10. Verification (numbers vs summary JSONs, 2026-12-20)

| Claim | Source file | Verified value |
|---|---|---|
| Stage 5 Greedy-P 2.09, RSI v5 1.43, gen-fixed 1.01, random 0.84; paired −0.660/+0.428; yield 25/19,000 | stage5_generation/results/summary_full.json | 2.0925/1.4325/1.005/0.8375; −0.66/+0.4275; gen_match 25, gen_q 19000 ✓ |
| Stage 6 v2 8.19, Thompson 7.42, Greedy-P 6.70; RSI−Greedy-P +0.721, v2−Greedy-P +1.482; yield 99.65% | stage6_saturation/results/summary_full.json | 0.08185/0.07424/0.06703; +0.7210/+1.4819; gen_yield 0.99651 ✓ |
| Stage 7 hybrid 8.13, v2 8.16, Greedy-P 6.61; hybrid−Greedy-P +1.518, hybrid−v2 −0.033 | stage7_hybrid/results/summary_full.json | 8.1268/8.1594/6.6087; +1.5181/−0.0326 ✓ |
| Stage 8 original 8.45, tuned 8.27, Greedy-P 6.63; tuned−original −0.178 | stage8_tuning/results/summary_full.json | 8.4457/8.2681/6.6268; −0.1775 ✓ |
| Stage 9 shrunk 8.42, original 8.45; G1 −0.029, G2 +1.790, LOEO λ*=0.125 +0.299 | stage9_shrinkage/results/summary_full.json | 8.4167/8.4457; gates −0.0290/+1.7899/+0.2986 ✓ |
| RSI v2 6.12 vs greedy 6.11, Greedy-P 5.85, random 2.12 | rsi_v2/results/summary_full.json | 0.06120/0.06111/0.05851/0.02123 ✓ |
| RSI v4 T1 5.750 vs greedy 6.100, v2 6.126; T3 v4 5.456 vs greedy 5.143 | rsi_v4/results/summary_full.json | 5.75/6.10/6.1263; 5.4563/5.1425 ✓ |
| Stage 10 hybrid 19.02, v2 18.99, Thompson 18.71, Greedy-P 17.91; v2−Greedy-P +1.080 pp / +6.0% CI [+0.685,+1.480]; Thompson−v2 −0.271 CI [−0.584,+0.033]; prevalence 14.46%; gates K1/K1b/K2 fail; 4,128 campaigns, yield 99.95% | stage10_killtest/results/summary_full.json (+ audit.json, pilot_summary.json) | 0.19017/0.18985/0.18714/0.17906; +1.0799 pp, rel 0.0603, CI [0.6846,1.4797]; −0.2713, CI [−0.5838,+0.0329]; init_prevalence 0.14462; gates all false; campaigns 4128, gen_yield 0.99947, duplicates 0, max diff 0.0 ✓ |

Range "+1.48 to +1.82 pp" = Stage 6 v2−Greedy-P +1.482, Stage 7
+1.551, Stage 8 original +1.819 (Stage 9 shrunk +1.790); Stage 10
 external +1.080 pp reported separately with its 14.5% prevalence.
Absolute-pp framing throughout; no relative-lift headline.

## 11. Not applied / awaiting Apon

Title choice (A/B/C), v2/v4 inclusion (§8 recommendation: include),
abstract approval (incl. Stage 10 gate-failure sentences), Tables 8–13 +
Figures 5–9 drafting on acceptance, explain-back 27–41, Kircher and
Siraj reference verification, Siraj CC BY-NC data-availability wording,
AI-disclosure wording for ChatGPT/DeepSeek. Nothing applied to
`MANUSCRIPT.md`; nothing submitted.
