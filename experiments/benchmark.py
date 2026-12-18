import csv
import json
from dataclasses import replace
from pathlib import Path

from rail_dispatch.config import load_config
from rail_dispatch.io import load_timetable, load_incidents
from rail_dispatch.cli import run


ROOT = Path(__file__).resolve().parents[1]

TIMETABLE = ROOT / "test_timetable.csv"
SCENARIO = ROOT / "test_scenario.json"
RESULTS = ROOT / "results"
RUNS = ROOT / "runs" / "experiments"


def run_experiment(
    name,
    overrides=None,
    policy="beam",
    timetable=TIMETABLE,
    scenario=SCENARIO,
):
    overrides = overrides or {}

    config, vehicles = load_config()
    config = replace(config, **overrides)
    config.validate()

    services = load_timetable(
        timetable, vehicles, config
    )

    incidents = load_incidents(
        scenario, services, config
    )

    normal_services = [
        replace(s, departure_delay_s=0)
        for s in services
    ]

    directly_affected = {
        i["train_id"] for i in incidents
    } | {
        s.id for s in services
        if s.departure_delay_s > 0
    }

    results = []

    worlds = {}

    for condition, selected, events in (
        ("normal", normal_services, []),
        ("disrupted", services, incidents),
    ):
        print(
            f"RUN {name}/{condition}",
            flush=True,
        )

        output = RUNS / name / condition

        world, scheduler, totals = run(
            selected,
            config,
            events,
            output,
            policy=policy,
            display="quiet",
        )

        worlds[condition] = world

        row = {
            "experiment": name,
            "condition": condition,
            "beam_width": config.beam_width,
            "lookahead_s": config.lookahead_s,
            "min_update_s": config.min_update_s,
            "max_update_s": config.max_update_s,
            "allow_reorder": config.allow_reorder,
        }

        row.update(totals)

        if condition == "disrupted":
            normal = worlds["normal"]

            propagated = sum(
                max(
                    0,
                    train.arrived
                    - normal.trains[ident].arrived
                )
                for ident, train
                in world.trains.items()
                if ident not in directly_affected
            )

            row[
                "propagated_arrival_delay_other_trains_s"
            ] = propagated

        else:
            row[
                "propagated_arrival_delay_other_trains_s"
            ] = 0.0

        wall = row["wall_s"]

        row["search_time_percent"] = (
            100 * row["search_wall_s"] / wall
            if wall > 0 else 0
        )

        row["rollouts_per_search"] = (
            row["rollouts"] / row["searches"]
            if row["searches"] > 0 else 0
        )

        results.append(row)

        print(
            f"FINISHED {name}/{condition}: "
            f"cost={row['weighted_time_deviation']:.2f}, "
            f"rollouts={row['rollouts']}, "
            f"runtime={wall:.2f}s",
            flush=True,
        )

    return results


def save_results(rows, filename):
    if not rows:
        return

    RESULTS.mkdir(parents=True, exist_ok=True)

    csv_path = RESULTS / f"{filename}.csv"
    json_path = RESULTS / f"{filename}.json"

    fields = list(dict.fromkeys(
        key
        for row in rows
        for key in row
    ))

    with csv_path.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(rows)

    with json_path.open(
        "w",
        encoding="utf-8"
    ) as stream:
        json.dump(
            rows,
            stream,
            indent=2,
            ensure_ascii=False,
        )

    print(f"Saved: {csv_path}", flush=True)


if __name__ == "__main__":
    rows = run_experiment(
        "fcfs_baseline",
        policy="fcfs",
    )

    save_results(rows, "benchmark_smoke")