# sgnipt_analysis

Charts for inspecting the RH_AMPLIFICATION_NOR ("NOR") of failed RH controls.

## Data

- `data/rh_failed_controls_clean_summary.csv` — one row per failed control (ssid) with its `RH_AMPLIFICATION_NOR` and `nor_bucket`.
- `data/rh_failed_runs_clean_summary.csv` — one row per run with `nor_min` / `nor_max` / `nor_mean` across its controls.

## Generate charts

```bash
pip install -r requirements.txt
python plot_nor.py
```

Outputs to `charts/`:

- `nor_per_control_over_time.png` — NOR of each failed control over time, colored by bucket (log scale).
- `nor_range_per_run.png` — per-run NOR min–max range with the mean marker (log scale).
- `nor_bucket_distribution.png` — count of failed controls per NOR bucket.

NOR spans several orders of magnitude (~21 to ~4.7M), so a log scale is used wherever raw NOR is plotted.
