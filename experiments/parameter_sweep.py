import argparse

from experiments.benchmark import (
    run_experiment,
    save_results,
)


GROUPS = {
    "width": [
        ("width_1", {"beam_width": 1}),
        ("width_2", {"beam_width": 2}),
        ("width_3", {"beam_width": 3}),
        ("width_5", {"beam_width": 5}),
    ],

    "horizon": [
        ("horizon_120", {"lookahead_s": 120.0}),
        ("horizon_180", {"lookahead_s": 180.0}),
        ("horizon_300", {"lookahead_s": 300.0}),
    ],

    "interval": [
        (
            "interval_5",
            {"min_update_s": 5.0}
        ),
        (
            "interval_15",
            {"min_update_s": 15.0}
        ),
        (
            "interval_30",
            {"min_update_s": 30.0}
        ),
    ],

    "periodic": [
        (
            "periodic_15",
            {"max_update_s": 15.0}
        ),
        (
            "periodic_30",
            {"max_update_s": 30.0}
        ),
        (
            "periodic_60",
            {"max_update_s": 60.0}
        ),
    ],

    "reorder": [
        (
            "reorder_enabled",
            {"allow_reorder": True}
        ),
        (
            "reorder_disabled",
            {"allow_reorder": False}
        ),
    ],
}


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--group",
        choices=[*GROUPS, "all"],
        default="width",
    )

    args = parser.parse_args()

    groups = (
        list(GROUPS)
        if args.group == "all"
        else [args.group]
    )

    for group in groups:
        rows = []

        for name, overrides in GROUPS[group]:
            result = run_experiment(
                name,
                overrides=overrides,
                policy="beam",
            )

            rows.extend(result)

            # Save intermediate results
            # after each completed experiment.
            save_results(
                rows,
                f"sensitivity_{group}",
            )


if __name__ == "__main__":
    main()