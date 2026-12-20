# Arena dependence of evolved and self-improving search policies for regulatory DNA design

**Author:** Apon Biswas · **Status:** research package, manuscript draft not submitted

Can evolving a search policy — or letting it recursively improve itself
under equal measurement budget, with held-out-label validation and
rollback — beat greedy active learning for regulatory DNA design?
We tested this in preregistered retrospective campaigns on real MPRA
data (labels hidden, revealed only for queried sequences) across
three arenas, Stages 1–12.

## Conclusion

**Policy evolution's value is arena-dependent; online recursive
self-improvement never beat the frozen evolved policy.**

- **Pool selection** (DREAM yeast, Vaishnav medium transfer, Gosai
  human cell-type transfer): guided search beat random ~2–3× and
  transferred, but online RSI never beat greedy. A meta-learned
  policy genome stopped losing (6.12% vs greedy 6.11% in-band, tie);
  context-conditioning tied greedy and lost to the fixed genome,
  winning only under a weak surrogate.
- **Specificity / literal generation:** retrospective exact-match
  yield 0.13% — entry-gate underpowered. Greedy-P strongest (2.09%);
  RSI's sole win was learning to abandon generation.
- **Saturation mutagenesis** (Kircher et al. 2019, generated mutants
  carry real labels): evolved genome beat Greedy-P by **+1.48 to
  +1.82 percentage points** at 200 queries, clearing a preregistered
  +1 pp bar. Thompson RSI beat Greedy-P (+0.72 pp) but never the
  genome. Re-tuning on six validation elements overfit them.
- **External kill-test** (Siraj et al., 86 sealed CREs, frozen before
  label download): direction confirmed, gates failed — genome
  18.99% vs Greedy-P 17.91%, **+1.08 pp absolute** (cluster CI
  [+0.685, +1.480]), only +6.0% relative at ~14.5% prevalence,
  below the ≥20% bar. No RSI claim.
- **Factorial attribution (Stages 11–12):** genome terms +1.32 pp,
  Thompson selection +1.18 pp, online self-modification −3.12 pp
  unconstrained (learns anti-inheritance from selection-biased data),
  repaired only to a tie after sign-constrained/scalar redesigns.

The saturation winner is a meta-learned/evolved acquisition policy,
not online RSI. Effects are reported in absolute percentage points
with prevalence context.

## Layout

- `manuscript/` — draft manuscript (not submitted), tables, figures
- `code/`, `rsi_v2/`, `rsi_v4/`, `stage5_generation/` …
  `stage12_online_redesign/` — code, preregistrations, reports,
  result summaries and figures per stage
- `PREREGISTRATION_*.md`, `STAGE*_REPORT.md` — Stages 1–4
- `DATA.md` — dataset download routes, MD5s, licences (raw data
  **not** redistributed here)
- `REPRODUCIBILITY.md` — rerun commands
- `AI_DISCLOSURE.md` — AI assistance disclosure

## Licence

Code: MIT (see `LICENSE`). Documentation/manuscript text: CC BY 4.0
unless otherwise noted. Datasets are **not** included and remain
under their original licences — see `DATA.md`.

## Citation

See `CITATION.cff` (placeholder — update after any preprint DOI).

## Update 2026-12-21 — hybrid, EMG, cold-start search

See `FINDINGS_UPDATE_2026-12-21.md`. Stage H1 hybrid null
(LNP kill-check fail, toehold greedy wins); EMG ranking-flip
partial then closed at equal budget; cold-start criterion adopted
(RSI only where no frozen champion exists beforehand); CSH EMG
pilot closed at G0; DeepSeek ALE Stage-0-only verdict; EPA ozone
G0–G2 killed at G2 (online ridge wins 93.3% of blocks, oracle
headroom 0.23%). References verified separately
(`REFERENCES_VERIFIED.md`), manuscript not yet amended/submitted.
