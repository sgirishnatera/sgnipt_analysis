#!/usr/bin/env python3
"""Visualize RH_AMPLIFICATION_NOR values for failed RH controls.

Reads the two cleaned summary CSVs and produces charts so the NOR
(RH_AMPLIFICATION_NOR) for each failed control / run can be inspected
at a glance. NOR spans several orders of magnitude, so a log scale is
used wherever raw NOR is plotted.

Usage:
    python plot_nor.py
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless backend
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

# Ordered NOR buckets (low -> high) with a stable color per bucket.
BUCKET_ORDER = ["very_low", "low", "mid", "high", "very_high"]
BUCKET_COLORS = {
    "very_low": "#3b6fb5",
    "low": "#4ca6a6",
    "mid": "#6fb03b",
    "high": "#e0a020",
    "very_high": "#c0392b",
}


def load_data(data_dir: Path):
    controls = pd.read_csv(data_dir / "rh_failed_controls_clean_summary.csv")
    runs = pd.read_csv(data_dir / "rh_failed_runs_clean_summary.csv")
    controls["run_date"] = pd.to_datetime(controls["run_date"])
    runs["run_date"] = pd.to_datetime(runs["run_date"])
    return controls, runs


def plot_nor_per_control(controls: pd.DataFrame, out_path: Path) -> None:
    """Scatter of NOR per failed control over time, colored by bucket (log y)."""
    fig, ax = plt.subplots(figsize=(11, 6))

    for bucket in BUCKET_ORDER:
        sub = controls[controls["nor_bucket"] == bucket]
        if sub.empty:
            continue
        ax.scatter(
            sub["run_date"],
            sub["RH_AMPLIFICATION_NOR"],
            s=90,
            color=BUCKET_COLORS[bucket],
            edgecolor="black",
            linewidth=0.5,
            alpha=0.9,
            label=bucket,
            zorder=3,
        )

    ax.set_yscale("log")
    ax.set_ylabel("RH_AMPLIFICATION_NOR (log scale)")
    ax.set_xlabel("Run date")
    ax.set_title("NOR of failed RH controls over time")
    ax.grid(True, which="both", axis="y", alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate()
    ax.legend(title="NOR bucket", loc="upper left", framealpha=0.9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_nor_range_per_run(runs: pd.DataFrame, out_path: Path) -> None:
    """Per-run NOR min/max range with the mean marker (log y)."""
    runs = runs.sort_values("run_date").reset_index(drop=True)
    x = range(len(runs))
    labels = [
        f"{d:%m-%d}\n{nv}" for d, nv in zip(runs["run_date"], runs["nv_id"])
    ]

    fig, ax = plt.subplots(figsize=(12, 6))

    lower = runs["nor_mean"] - runs["nor_min"]
    upper = runs["nor_max"] - runs["nor_mean"]
    ax.errorbar(
        list(x),
        runs["nor_mean"],
        yerr=[lower, upper],
        fmt="o",
        color="#c0392b",
        ecolor="#888888",
        elinewidth=2,
        capsize=5,
        markersize=7,
        label="mean (bars = min-max)",
        zorder=3,
    )

    ax.set_yscale("log")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=0, fontsize=8)
    ax.set_ylabel("RH_AMPLIFICATION_NOR (log scale)")
    ax.set_xlabel("Run (date / NV id)")
    ax.set_title("NOR min-max range and mean per failed run")
    ax.grid(True, which="both", axis="y", alpha=0.3)
    ax.legend(loc="upper left", framealpha=0.9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_bucket_distribution(controls: pd.DataFrame, out_path: Path) -> None:
    """Count of failed controls per NOR bucket."""
    counts = (
        controls["nor_bucket"].value_counts().reindex(BUCKET_ORDER).fillna(0).astype(int)
    )

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.bar(
        counts.index,
        counts.values,
        color=[BUCKET_COLORS[b] for b in counts.index],
        edgecolor="black",
        linewidth=0.5,
    )
    for bar, val in zip(bars, counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.05,
            str(val),
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    ax.set_ylabel("Number of failed controls")
    ax.set_xlabel("NOR bucket (low -> high)")
    ax.set_title("Failed RH controls by NOR bucket")
    ax.margins(y=0.15)
    ax.grid(True, axis="y", alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data", type=Path)
    parser.add_argument("--out-dir", default="charts", type=Path)
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    controls, runs = load_data(args.data_dir)

    plot_nor_per_control(controls, args.out_dir / "nor_per_control_over_time.png")
    plot_nor_range_per_run(runs, args.out_dir / "nor_range_per_run.png")
    plot_bucket_distribution(controls, args.out_dir / "nor_bucket_distribution.png")

    print(f"Wrote 3 charts to {args.out_dir}/")


if __name__ == "__main__":
    main()
