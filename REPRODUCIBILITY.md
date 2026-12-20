# Reproducibility

Environment: Python 3, NumPy/SciPy for campaign code; Matplotlib for
figures. Record exact versions in your environment before release.

Download data first (see `DATA.md`, verify MD5s). Smoke before full.
**Warning:** reruns overwrite `results/` outputs — copy originals aside.

```bash
# Stages 1-4
python3 code/stage1.py --smoke && python3 code/stage1.py && python3 code/analyse_stage1.py
python3 code/stage1b.py --smoke && python3 code/stage1b.py
python3 code/stage2.py --smoke && python3 code/stage2.py && python3 code/analyse_stage2.py
python3 code/benchmark_stage3.py
python3 code/stage3.py --smoke && python3 code/stage3.py && python3 code/analyse_stage3.py
python3 code/stage4.py --smoke && python3 code/stage4.py && python3 code/verify_stage4.py

# RSI v2 / v4
python3 rsi_v2/code/rsi_v2.py
python3 rsi_v4/code/rsi_v4.py && python3 rsi_v4/code/analyse_verify.py

# Stages 5-12 (each folder: preregistration, report, code, summaries)
python3 stage5_generation/code/stage5.py
python3 stage6_saturation/code/stage6.py
python3 stage7_hybrid/code/stage7.py
python3 stage8_tuning/code/stage8.py
python3 stage9_shrinkage/code/stage9.py
python3 stage10_killtest/code/audit.py && python3 stage10_killtest/code/stage10.py
python3 stage11_factorial/code/stage11.py
python3 stage12_online_redesign/code/stage12.py
# each stage also has code/analyse_verify.py where applicable
```

Defaults Stages 1–4: `--seeds 10 --budget 10000`, campaign seeds
1000–1009, split seed 20261220. Reported full runtimes: Stage 1
~618 s, Stage 2 ~554 s, Stage 3 ~5,149 s, Stage 4 ~5,479 s.
Headline numbers are in `results/summary*.json` and each stage's
`results/summary_full.json`; manuscript tables were verified against
those JSON files, not only report text.
