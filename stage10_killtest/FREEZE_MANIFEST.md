# Stage 10 freeze manifest — written before downloading Siraj labels

Date: 2026-12-20. External labels not yet downloaded/inspected at freeze time.
Only public bibliographic/Zenodo metadata inspected: Siraj et al., Nature
2026, DOI 10.1038/s41586-026-10121-6; Zenodo 15297965, CC BY-NC 4.0,
`data_satmut.zip` 93,320,206 bytes, MD5 0043848d7658ac5cf402634b9685102e.
Paper text: 128 CREs, 136 TARVs, 200-bp elements, every substitution on
ref/alt backgrounds, K562+HepG2, >170,000 substitutions, 284 backgrounds.

## Frozen genome / hybrid / Thompson
Original v2 genome (Stage 6/7, not Stage 8 tuned, not Stage 9 shrunk):
sharp=0.40, w_inh=0.47, r_inh=15, w_nov=0.38, r_nov=50, w_red=0.41,
r_red=10. Score = P_sharp(sigma*sharp)+w_inh*exp(-d_hit/r_inh)
+w_nov*min(1,d_rev/r_nov)-w_red*sum_batch exp(-|pos-bp|/r_red);
d_hit to revealed hits, fallback top-10 revealed positions (Stage 7 form).
Hybrid = Stage 7 exactly: alternating slots operator_local
(hotspot<=15bp OR top-revealed-position pool, generation universe,
genome score) / global (measured pool, genome score), starting operator.
Thompson = original Stage 6/7: strength 20, mix0 [.6,.2,.1,.05,.05],
hit reward, gamma 1, alpha0=1+20*mix0, beta0=1+20*(1-mix0)*0.2,
operators O1 surrogate-top/O2 hotspot/O3 position/O4 window/O5 random,
pick argmax P(hit) in operator pool.
Greedy-P = measured-pool argmax P(Value>=0.30).

SHA-256 of source implementations/config at freeze:
- stage6_saturation/code/stage6.py
  b8d1fe9ed75e8094f2f56ce9fa84e389f515d0599705c038873d9484bf2aff7f
- stage7_hybrid/code/stage7.py
  25e1800be58634af3f2da76fe679e31d41fcb053c59aefc0815940782114c2db
- stage9_shrinkage/results/frozen_configs.json (orig_genome cross-check)
  bd228962ce4b3c44f78f666d9a47b143668749ef2e2ede92a5ed31791ffc6c12

## Frozen endpoint / protocol
Endpoint: hit = delta log2 activity of single substitution vs its own
parent background >= +0.30 (same threshold/scale as Kircher Value>=0.30).
If archive gives delta directly use it; else mutant activity minus parent
activity within same CRE/background/cell/replicate-summary. No threshold
recalibration after seeing labels. Budget 200 queries/campaign, INIT=20
shared random measured initial mutants, batch=10, seeds 0,1,2.
Surrogate: Stage 6 features (ref/alt one-hot 12, +/-7bp 3-mer delta 64,
GC window, relative position, intercept; 79 dims), ridge lambda=10,
prior = ALL Kircher SNVs frozen (no Siraj labels in prior), revealed
campaign labels weight x20 in refit each batch, sigma = Kircher prior
residual SD (subsample rule as Stage 6, seed 1). Pool arms rank measured
mutants only; generation/operator arms may propose any single mutant of
parent, unmeasured proposal wastes query, no invented fitness.
Campaign RNG crc32(unit_id|seed), identical init across arms.
