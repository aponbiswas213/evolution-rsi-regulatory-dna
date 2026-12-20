# Reproducibility — Stages 1–3

## Environment
Python 3 with NumPy/SciPy only for campaign code (Stage 3 preregistration:
no CNN available in the VM; surrogate refits every batch). Manuscript
figures additionally used Matplotlib. [Author to record exact Python/package
versions from the run environment before release.]

## Data (download yourself; not redistributed)
1. **DREAM** — Zenodo 7395397, DOI 10.5281/zenodo.7395397,
   `train_sequences.txt` (805,369,640 bytes),
   MD5 `dc3cee8766bd157a000ea501edc0a5e1` (verified locally 2026-12-20).
   Place at `data/train_sequences.txt`. Licence CC BY per OpenAIRE record;
   confirm on record page before reuse/release.
2. **Vaishnav** — Zenodo 4436477. Files used (MD5 verified against record):
   - `complex_media_training_data_Glu.txt` MD5 `4983ec724b503f06e5f466a6c3aaea45`
   - `defined_media_training_data_SC_Ura.txt` MD5 `bd94100c15d7575e265c002cf6e84712`
   - `complex_media_expression.h5` MD5 `0f642b543000d4a1adee35bdaadcf1e8`
   - `defined_media_expression.h5` MD5 `9534956b7e63ff69ae96db37010b7c07`
   Place under `data/vaishnav/`. Licence not displayed on record page —
   confirm before any redistribution/release.

## Rerun commands (from project root)
```bash
python3 code/stage1.py --smoke          # smoke first
python3 code/stage1.py                  # full: 10 seeds, budget 10000 (~618 s reported)
python3 code/analyse_stage1.py
python3 code/stage1b.py --smoke
python3 code/stage1b.py                 # full (~180 s reported)
python3 code/stage2.py --smoke
python3 code/stage2.py                  # full (~554 s reported)
python3 code/analyse_stage2.py
python3 code/benchmark_stage3.py
python3 code/stage3.py --smoke
python3 code/stage3.py                  # full (~5,149 s reported)
python3 code/analyse_stage3.py
```
Defaults: `--seeds 10 --budget 10000`; campaign seeds 1000–1009; split seed
20261220. **Warning:** rerunning overwrites `results/` outputs — copy the
original results aside first if exact comparison is needed.

## Key outputs
- Summaries: `results/summary_full.json`, `summary_stage1b_full.json`,
  `summary_stage2_full.json`, `summary_stage3_full.json`,
  `surrogate_benchmark_stage3.json`
- Logs: `results/query_log*.csv`, `results/policy_log*.json`,
  `results/metrics*.json`, split manifests in `results/`
- Preregistrations: `PREREGISTRATION_STAGE1.md`, `..._STAGE1B.md`,
  `..._STAGE2.md`, `..._STAGE3.md` (written before each run)
- Reports: `STAGE1_REPORT.md`, `STAGE1B_REPORT.md`, `STAGE2_REPORT.md`,
  `STAGE3_REPORT.md`; novelty audit `NOVELTY_AUDIT.md`

## File manifest (SHA-256, 2026-12-20)
```
68b38b2076bf849d19d0df7f25121425845dd4d56c8e6421db8f2a6edf4a3c21  code/analyse_stage1.py
60cf08cc2b56ca8bc29c2146c28c8c96a81804c3903ab3d9d3cdf4c0ef18067e  code/analyse_stage2.py
647f1fb87e358c431ff3209480530b2d981ef78d5e47bfd03c98c0512413e763  code/analyse_stage3.py
cd9e1b308f79f725a42def689abcaa1cea3f1a71a1f9cb464d43b6db9751f8a4  code/benchmark_stage3.py
484eeb46b13427f823bbfa8f9ec46e70fb2cd782b2348e3d6f053a4cf2cd1dc2  code/stage1.py
ebde2a112a5483fb2dc5605f56afb0c3c1fd3a9a739a7f426637a314e549084d  code/stage1b.py
86a9f19d6809e99f410ee213bac7d4f07f3734a71c315a21c6acb5d0015044e0  code/stage2.py
fa35ac29418cf453ac080619148b513d6c0de10b00198201d440d55732535a34  code/stage3.py
dae74fcc440384f488879e535dd036bbfce8047314618ed6be718f404f7958cc  results/summary_full.json
11d3e9e0affb05b3f8accf580b192bea511c30f0f5ed78ad748e277a7a519caa  results/summary_stage1b_full.json
80409420871eaaed8578580107416399a591b1fed7b435765c667b7b515c241f  results/summary_stage2_full.json
be8775e729638e81a44eb47d2aa9b1626c6119308aa5a96d75fb6948f07cf9cd  results/summary_stage3_full.json
a94d9c6a876dd641b86e659888c7ed02221396a4f79f7175700adc9a3decad4b  results/surrogate_benchmark_stage3.json
09a2c70d336defee6ee4b2e3f1d019ff537ae94b194ba67605694c0cdb38519c  PREREGISTRATION_STAGE1.md
a616b6d9866ad9415bde32d61094ef37575da8937d47f496b0e0e701bdab4a1e  PREREGISTRATION_STAGE1B.md
243bdffdd8088b3fe7311ef3c75ee586832cb51e6aa196d444e681c4b4be9dbe  PREREGISTRATION_STAGE2.md
ee0e8b34a308dba1bd788703de004d04eef54647f8695291267b23c7781b0e39  PREREGISTRATION_STAGE3.md
0e912d30caa83153f115bdb09e18728e1ef5c4a1989660aceebbf749d7238df7  NOVELTY_AUDIT.md
```
Manuscript figure hashes are regenerated with the figures; recompute with
`sha256sum manuscript/figures/*.png` at release time.

## Verification performed for manuscript
Every table number was checked against the summary/benchmark JSON files
(not only stage reports) on 2026-12-20. One rounding difference was found
and corrected (Stage 3 RSI in-band @2,000: 5.63% from JSON vs 5.62% in
report text).
