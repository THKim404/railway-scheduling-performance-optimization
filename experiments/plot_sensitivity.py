"""Generate parameter sensitivity analysis figures."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"

GROUPS = {
    "width": ("beam_width", "Beam Width"),
    "horizon": ("lookahead_s", "Prediction Horizon (s)"),
    "interval": ("min_update_s", "Minimum Update Interval (s)"),
    "periodic": ("max_update_s", "Maximum Update Interval (s)"),
    "reorder": ("allow_reorder", "Entry Reordering"),
}

METRICS = {
    "weighted_time_deviation": "Weighted Timetable Deviation",
    "rollouts": "Candidate Rollouts",
    "searches": "Search Calls",
    "wall_s": "Measured Execution Time (s)",
}

COLORS = {
    "normal": "#2563eb",
    "disrupted": "#dc2626",
}

PROPAGATION = "propagated_arrival_delay_other_trains_s"


def load_rows(filename):
    path = RESULTS / filename

    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_figure(fig, filename):
    FIGURES.mkdir(parents=True, exist_ok=True)

    path = FIGURES / filename

    fig.tight_layout()
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved: {path}")


def sorted_rows(rows, group, condition):
    field, _ = GROUPS[group]

    subset = [
        r for r in rows
        if r["condition"] == condition
    ]

    if group == "reorder":
        subset.sort(
            key=lambda r: r[field].lower() == "true"
        )

        labels = [
            "ON" if r[field].lower() == "true"
            else "OFF"
            for r in subset
        ]
    else:
        subset.sort(key=lambda r: float(r[field]))

        labels = [
            f"{float(r[field]):g}"
            for r in subset
        ]

    return subset, labels


def plot_sensitivity(group, rows):
    _, xlabel = GROUPS[group]

    for metric, ylabel in METRICS.items():
        fig, ax = plt.subplots(figsize=(7, 4.5))

        for condition in ("normal", "disrupted"):
            subset, labels = sorted_rows(
                rows, group, condition
            )

            values = [
                float(r[metric])
                for r in subset
            ]

            ax.plot(
                labels,
                values,
                marker="o",
                linewidth=2,
                label=condition.capitalize(),
                color=COLORS[condition],
            )

        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(f"{xlabel} vs. {ylabel}")
        ax.grid(alpha=0.25)
        ax.legend()

        if metric == "wall_s":
            ax.set_title(
                f"{xlabel} vs. Runtime\n"
                "(Concurrent-run measurements)"
            )

        save_figure(
            fig, f"{group}_{metric}.png"
        )


def plot_propagation(group, rows):
    _, xlabel = GROUPS[group]

    subset, labels = sorted_rows(
        rows, group, "disrupted"
    )

    values = [
        float(r[PROPAGATION])
        for r in subset
    ]

    fig, ax = plt.subplots(figsize=(7, 4.5))

    bars = ax.bar(
        labels, values, color="#0d9488"
    )

    ax.bar_label(bars, fmt="%.0f")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Propagated Arrival Delay (s)")
    ax.set_title(f"{xlabel} vs. Cascading Delay")
    ax.set_ylim(0, max(values) * 1.2 + 1)
    ax.grid(axis="y", alpha=0.25)

    save_figure(
        fig, f"{group}_propagated_delay.png"
    )




def main():
    for group in GROUPS:
        rows = load_rows(f"sensitivity_{group}.csv")
        plot_sensitivity(group, rows)
        plot_propagation(group, rows)


if __name__ == "__main__":
    main()
