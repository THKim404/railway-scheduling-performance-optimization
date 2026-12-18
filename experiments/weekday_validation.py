import argparse
from dataclasses import replace

from rail_dispatch.config import load_config
from rail_dispatch.io import load_timetable
from rail_dispatch.cli import run

from experiments.benchmark import (
    ROOT,
    RUNS,
    save_results,
)


TIMETABLE = ROOT / "weekday_timetable.csv"


CONFIGURATIONS = {
    "baseline": {
        "beam_width": 3,
        "min_update_s": 15,
    },
    "joint": {
        "beam_width": 2,
        "min_update_s": 30,
    },
}


COMMON_CONFIG = {
    "lookahead_s": 300,
    "max_update_s": 30,
    "allow_reorder": True,
}


def run_weekday(name):
    overrides = {
        **COMMON_CONFIG,
        **CONFIGURATIONS[name],
    }

    config, vehicles = load_config()

    config = replace(config, **overrides)
    config.validate()

    services = load_timetable(
        TIMETABLE,
        vehicles,
        config,
    )

    services = [
        replace(service, departure_delay_s=0)
        for service in services
    ]

    if len(services) != 134:
        raise ValueError(
            f"Expected 134 trains, "
            f"but loaded {len(services)}"
        )

    output = RUNS / "weekday_validation" / name

    print("\n" + "=" * 60, flush=True)
    print(f"Configuration: {name}", flush=True)
    print(f"Parameters: {overrides}", flush=True)
    print(f"Train count: {len(services)}", flush=True)
    print(f"Output: {output}", flush=True)
    print("=" * 60, flush=True)

    world, scheduler, totals = run(
        services,
        config,
        [],
        output,
        policy="beam",
        display="quiet",
        speed=0,
    )

    row = {
        "experiment": f"weekday_{name}",
        "condition": "normal",
        "beam_width": config.beam_width,
        "lookahead_s": config.lookahead_s,
        "min_update_s": config.min_update_s,
        "max_update_s": config.max_update_s,
        "allow_reorder": config.allow_reorder,
    }

    row.update(totals)

    wall = row["wall_s"]

    row["search_time_percent"] = (
        100 * row["search_wall_s"] / wall
        if wall > 0 else 0
    )

    row["rollouts_per_search"] = (
        row["rollouts"] / row["searches"]
        if row["searches"] > 0 else 0
    )

    row["validation_passed"] = (
        row["completed"] == len(services)
        and row["safety_violations"] == 0
    )

    print("\nFINISHED", flush=True)

    for key in (
        "train_count",
        "completed",
        "weighted_time_deviation",
        "unweighted_time_deviation_s",
        "total_arrival_lateness_s",
        "searches",
        "rollouts",
        "rejected_rollouts",
        "search_wall_s",
        "wall_s",
        "safety_violations",
        "validation_passed",
    ):
        print(f"{key}: {row[key]}", flush=True)

    save_results(
        [row],
        f"weekday_validation_{name}",
    )

    return row


def print_comparison(baseline, optimized):
    metrics = (
        "weighted_time_deviation",
        "unweighted_time_deviation_s",
        "total_arrival_lateness_s",
        "searches",
        "rollouts",
        "rollouts_per_search",
        "search_wall_s",
        "wall_s",
    )

    print("\n" + "=" * 80)
    print("WEEKDAY VALIDATION COMPARISON")
    print("=" * 80)

    print(
        f"{'Metric':<34}"
        f"{'Baseline':>14}"
        f"{'Joint':>14}"
        f"{'Reduction':>14}"
    )

    for metric in metrics:
        before = baseline[metric]
        after = optimized[metric]

        reduction = (
            100 * (before - after) / before
            if before != 0 else None
        )

        reduction_text = (
            f"{reduction:.2f}%"
            if reduction is not None
            else "N/A"
        )

        print(
            f"{metric:<34}"
            f"{before:>14.2f}"
            f"{after:>14.2f}"
            f"{reduction_text:>14}"
        )

    print("\nValidation")

    for row in (baseline, optimized):
        print(
            f"{row['experiment']}: "
            f"completed={row['completed']}/"
            f"{row['train_count']}, "
            f"safety_violations="
            f"{row['safety_violations']}, "
            f"passed={row['validation_passed']}"
        )

    if optimized["wall_s"] > 0:
        speedup = (
            baseline["wall_s"]
            / optimized["wall_s"]
        )

        print(f"\nRuntime speedup: {speedup:.3f}x")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--config",
        choices=["baseline", "joint", "all"],
        default="all",
    )

    args = parser.parse_args()

    if args.config == "all":
        selected = ["baseline", "joint"]
    else:
        selected = [args.config]

    rows = []

    for name in selected:
        row = run_weekday(name)
        rows.append(row)

    if args.config == "all":
        save_results(
            rows,
            "weekday_validation_all",
        )

        print_comparison(rows[0], rows[1])

    print("\nWeekday validation completed.")


if __name__ == "__main__":
    main()