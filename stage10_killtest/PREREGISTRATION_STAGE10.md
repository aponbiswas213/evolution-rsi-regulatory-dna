# Stage 10 Preregistration — External Confirmation Kill-Test (Siraj SatMut)

Sealed 2026-12-20 before downloading/inspecting Siraj labels; genome,
hybrid, Thompson, endpoint, surrogate and protocol frozen in
FREEZE_MANIFEST.md. Nothing published. Data licence CC BY-NC 4.0
(Zenodo 15297965): research use, cite, do not redistribute raw data.

## Question
Stages 6-9 (Kircher, adaptively reused test set): original v2 genome
8.45% @200 vs Greedy-P 6.63% (+27% relative), Thompson beats Greedy-P
but never v2. Does this survive on a fresh external saturation dataset
never used for any design/tuning decision?

## Dataset audit (before any outcome analysis)
Verify: archive MD5 vs Zenodo record; file inventory/schema; CRE count,
backgrounds, cell types, element length, substitutions/element, coverage
of all 3*L single mutants, duplicates, missing labels; parent sequence
reconstruction; delta-activity definition. Overlap with Kircher: genomic
interval overlap (same chromosome, intervals intersect or centres within
1 kb) and/or parent-sequence identity >=90% over aligned length; any
overlapping CRE is excluded from BOTH validation and test (count reported).
Also check overlap with Gosai elements if coordinates permit (reporting).
If <46 eligible CREs remain, or delta endpoint cannot be constructed, or
coverage <50%: STOP, report audit + ranked alternatives, no run, no fake.

## Split (IDs only, before label inspection)
Eligible CREs sorted by sha256('stage10|'+CRE_id): first 28 = validation
(pilot only), next 100 = sealed test (if fewer eligible, test = all beyond
28 provided >=46; validation shrinks to keep test >=46 if needed).
Cluster = CRE. Campaign unit = CRE x background x cell type, restricted to
primary backgrounds: reference background for every CRE, plus alternative
background where present, cells K562 and HepG2 where present. Diplotype
pair backgrounds (14 pairs) excluded from primary (non-independent,
double-variant backgrounds), reported in audit. All units of a CRE stay in
its split. No Siraj label enters prior/surrogate except revealed campaign
labels; validation labels never used for tuning (no parameter changes
permitted after pilot; pilot can only stop the run via gates below).

## Pilot (validation CREs only)
Yield = fraction generated proposals measured; coverage; hit prevalence;
ICC: one-way random-effects ICC of campaign hit rate across CREs
(arms/seeds/units nested) and of unit hit prevalence; Greedy-P vs random
sanity if random arm added in pilot only. Pilot gates to proceed:
coverage >=50%, yield >=50%, validation hit prevalence >0.2% and <30%,
>=46 test CREs. ICC reported for design interpretation, not a gate.
No tuning from pilot; any protocol bug fix disclosed as amendment with
pilot rerun, test still sealed.

## Sealed test arms (equal budget/prior/init, budget 200, seeds 0-2)
1. greedyP  2. v2_frozen  3. hybrid_frozen  4. thompson_original
Primary endpoint: hit rate @200 (delta>=0.30), paired by unit x seed.

## Inference (cluster-robust)
Primary: cluster bootstrap over CREs (10,000 resamples, seed 10):
resample CREs with replacement, keep all their units/seeds/arms, compute
paired mean diff (pp) and relative lift = mean(arm)/mean(greedyP)-1.
Report percentile 95% CI. Secondary: CRE-level mean paired diff,
cluster-robust (CR0 sandwich / t with G-1 df) CI; per-cell and
per-background breakdowns; seed consistency. Naive campaign-level CI
reported only to show clustering effect, never for gates.

## Gates (kill-test)
- K1 CONFIRMATION PASS: v2_frozen relative lift vs Greedy-P >= +20%
  AND cluster-bootstrap 95% CI lower bound for paired diff > 0.
  (Hybrid same criterion reported as K1b, secondary.)
- K2 RSI CLAIM: Thompson beats frozen v2: paired diff >0 with
  cluster-bootstrap CI lower bound >0, AND Thompson itself meets
  >=+20% relative vs Greedy-P with CI LB>0. Anything less = no RSI claim,
  regardless of Thompson vs Greedy-P alone.
- KILL outcomes: K1 fail = Kircher v2 advantage does not externally
  confirm at preregistered bar; report effect size honestly, recommend
  manuscript downgrade. K2 fail = terminology stays meta-learned
  acquisition / operator-bandit, not powerful RSI.
Secondary: hybrid-v2, Thompson-Greedy-P, mean delta, best delta,
generation yield, operator mix, prevalence-normalised lift.

## Verification
Independent ledger recomputation: campaigns, budgets exact, duplicates 0,
init identical across arms, hit rates recomputed from ledger + label table
(max diff), frozen parameters match FREEZE_MANIFEST, split manifest hash,
overlap exclusions applied. Nulls as-is.
