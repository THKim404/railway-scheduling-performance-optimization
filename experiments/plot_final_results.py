import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures" / "final"

FIGURES.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

BASELINE_COLOR = "#94A3B8"
WIDTH_COLOR = "#7DA0C4"
INTERVAL_COLOR = "#4477AA"
JOINT_COLOR = "#16877A"

COLORS = [
    BASELINE_COLOR,
    WIDTH_COLOR,
    INTERVAL_COLOR,
    JOINT_COLOR,
]

LABELS = [
    "Baseline",
    "Width Only",
    "Interval Only",
    "Joint",
]

NAMES = [
    "joint_baseline",
    "joint_width_only",
    "joint_interval_only",
    "joint_joint",
]


def load_csv(filename):
    with (RESULTS / filename).open(
        encoding="utf-8-sig",
        newline="",
    ) as stream:
        return list(csv.DictReader(stream))


def save(fig, filename):
    path = FIGURES / filename

    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved: {path}")


def reduction(before, after):
    return 100 * (before - after) / before


def get_joint_rows(rows, condition):
    selected = {
        row["experiment"]: row
        for row in rows
        if row["condition"] == condition
    }

    return [selected[name] for name in NAMES]


def annotate_bars(ax, bars, decimals=0):
    for bar in bars:
        value = bar.get_height()

        ax.annotate(
            f"{value:,.{decimals}f}",
            (
                bar.get_x() + bar.get_width() / 2,
                value,
            ),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
        )


def plot_joint_metric(rows, metric, ylabel, filename):
    fig, axes = plt.subplots(
        1, 2,
        figsize=(12, 5),
    )

    for ax, condition in zip(
        axes,
        ["normal", "disrupted"],
    ):
        selected = get_joint_rows(
            rows, condition
        )

        values = [
            float(row[metric])
            for row in selected
        ]

        bars = ax.bar(
            LABELS,
            values,
            color=COLORS,
        )

        decimals = (
            0 if metric == "rollouts"
            else 2
        )

        annotate_bars(
            ax, bars, decimals
        )

        ax.set_title(condition.capitalize())
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, max(values) * 1.18)
        ax.grid(axis="y", alpha=0.2)

        ax.tick_params(
            axis="x",
            labelrotation=15,
        )

    save(fig, filename)


def plot_tradeoff(rows):
    fig, axes = plt.subplots(
        1, 2,
        figsize=(12, 5),
    )

    for ax, condition in zip(
        axes,
        ["normal", "disrupted"],
    ):
        selected = get_joint_rows(
            rows, condition
        )

        for label, color, row in zip(
            LABELS, COLORS, selected
        ):
            x = float(row["rollouts"])
            y = float(
                row["weighted_time_deviation"]
            )

            ax.scatter(
                x, y,
                s=100,
                color=color,
                label=label,
            )

            ax.annotate(
                label,
                (x, y),
                xytext=(0, 9),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )

        ax.set_title(condition.capitalize())
        ax.set_xlabel("Candidate Rollouts")
        ax.set_ylabel("Weighted Time Deviation")
        ax.grid(alpha=0.2)
        ax.margins(x=0.18, y=0.30)

    save(fig, "04_joint_tradeoff.png")


def plot_weekday(rows):
    baseline = next(
        r for r in rows
        if r["experiment"] == "weekday_baseline"
    )

    joint = next(
        r for r in rows
        if r["experiment"] == "weekday_joint"
    )

    metrics = [
        ("rollouts", "Candidate Rollouts"),
        ("wall_s", "Runtime (s)"),
        ("searches", "Search Operations"),
        (
            "weighted_time_deviation",
            "Weighted Time Deviation",
        ),
    ]

    fig, axes = plt.subplots(
        2, 2,
        figsize=(10, 8),
    )

    for ax, (metric, title) in zip(
        axes.flat, metrics
    ):
        a = float(baseline[metric])
        b = float(joint[metric])

        bars = ax.bar(
            ["Baseline", "Joint"],
            [a, b],
            color=[
                BASELINE_COLOR,
                JOINT_COLOR,
            ],
            width=0.55,
        )

        decimals = (
            0 if metric in (
                "rollouts", "searches"
            ) else 2
        )

        annotate_bars(
            ax, bars, decimals
        )

        change = reduction(a, b)

        ax.set_title(
            f"{title}\n"
            f"Reduction: {change:.2f}%"
        )

        ax.set_ylim(
            0, max(a, b) * 1.20
        )

        ax.grid(axis="y", alpha=0.2)

    fig.suptitle(
        "Full-scale Weekday Validation "
        "(134 Trains)",
        fontsize=16,
    )

    save(fig, "05_weekday_validation.png")


def plot_final_summary(joint_rows, weekday_rows):
    comparisons = []

    for condition in [
        "normal", "disrupted"
    ]:
        rows = get_joint_rows(
            joint_rows, condition
        )

        comparisons.append(
            (rows[0], rows[-1])
        )

    weekday_baseline = next(
        r for r in weekday_rows
        if r["experiment"] == "weekday_baseline"
    )

    weekday_joint = next(
        r for r in weekday_rows
        if r["experiment"] == "weekday_joint"
    )

    comparisons.append(
        (weekday_baseline, weekday_joint)
    )

    rollout_reductions = []
    runtime_reductions = []
    cost_increases = []

    for baseline, joint in comparisons:
        rollout_reductions.append(
            reduction(
                float(baseline["rollouts"]),
                float(joint["rollouts"]),
            )
        )

        runtime_reductions.append(
            reduction(
                float(baseline["wall_s"]),
                float(joint["wall_s"]),
            )
        )

        cost_increases.append(
            -reduction(
                float(
                    baseline[
                        "weighted_time_deviation"
                    ]
                ),
                float(
                    joint[
                        "weighted_time_deviation"
                    ]
                ),
            )
        )

    labels = [
        "8 Trains\nNormal",
        "8 Trains\nDisrupted",
        "134 Trains\nNormal",
    ]

    x = np.arange(len(labels))
    width = 0.34

    fig, ax = plt.subplots(
        figsize=(10, 5)
    )

    bars1 = ax.bar(
        x - width / 2,
        rollout_reductions,
        width,
        label="Rollout Reduction",
        color=INTERVAL_COLOR,
    )

    bars2 = ax.bar(
        x + width / 2,
        runtime_reductions,
        width,
        label="Runtime Reduction",
        color=JOINT_COLOR,
    )

    annotate_bars(ax, bars1, 2)
    annotate_bars(ax, bars2, 2)

    ax.set_xticks(x, labels)
    ax.set_ylabel("Reduction (%)")
    ax.set_ylim(0, 80)
    ax.set_title(
        "Computational Efficiency Improvement"
    )
    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    save(fig, "06_final_efficiency_summary.png")

    fig, ax = plt.subplots(
        figsize=(9, 4.5)
    )

    bars = ax.bar(
        labels,
        cost_increases,
        color=[
            INTERVAL_COLOR,
            INTERVAL_COLOR,
            JOINT_COLOR,
        ],
        width=0.5,
    )

    annotate_bars(ax, bars, 3)

    ax.set_ylabel(
        "Weighted Cost Increase (%)"
    )

    ax.set_title(
        "Scheduling Quality Preservation"
    )

    ax.set_ylim(0, 0.6)
    ax.grid(axis="y", alpha=0.2)

    save(fig, "07_final_quality_summary.png")


def plot_reordering():
    rows = load_csv(
        "sensitivity_reorder.csv"
    )

    selected = {
        row["allow_reorder"].lower(): row
        for row in rows
        if row["condition"] == "disrupted"
    }

    metric = (
        "propagated_arrival_delay_other_trains_s"
    )

    values = [
        float(selected["false"][metric]),
        float(selected["true"][metric]),
    ]

    fig, ax = plt.subplots(
        figsize=(7, 5)
    )

    bars = ax.bar(
        ["Reordering OFF", "Reordering ON"],
        values,
        color=[
            BASELINE_COLOR,
            JOINT_COLOR,
        ],
        width=0.5,
    )

    annotate_bars(ax, bars)

    change = reduction(
        values[0], values[1]
    )

    ax.set_title(
        "Impact of Entry Reordering\n"
        f"Measured Propagation Reduction: "
        f"{change:.2f}%"
    )

    ax.set_ylabel(
        "Propagated Arrival Delay (s)"
    )

    ax.set_ylim(
        0, max(values) * 1.2
    )

    ax.grid(axis="y", alpha=0.2)

    save(fig, "08_entry_reordering.png")


def main():
    joint_rows = load_csv(
        "joint_optimization_all.csv"
    )

    weekday_rows = load_csv(
        "weekday_validation_all.csv"
    )

    plot_joint_metric(
        joint_rows,
        "rollouts",
        "Candidate Rollouts",
        "01_joint_rollouts.png",
    )

    plot_joint_metric(
        joint_rows,
        "wall_s",
        "Runtime (s)",
        "02_joint_runtime.png",
    )

    plot_joint_metric(
        joint_rows,
        "weighted_time_deviation",
        "Weighted Time Deviation",
        "03_joint_weighted_cost.png",
    )

    plot_tradeoff(joint_rows)

    plot_weekday(weekday_rows)

    plot_final_summary(
        joint_rows,
        weekday_rows,
    )

    plot_reordering()

    print("\nAll final figures generated.")


if __name__ == "__main__":
    main()