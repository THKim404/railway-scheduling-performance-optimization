import argparse

from experiments.benchmark import (
    run_experiment,
    save_results,
)


CONFIGURATIONS = {
    "baseline": {
        "beam_width": 3,
        "min_update_s": 15,
    },
    "width_only": {
        "beam_width": 2,
        "min_update_s": 15,
    },
    "interval_only": {
        "beam_width": 3,
        "min_update_s": 30,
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


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--config",
        choices=[*CONFIGURATIONS.keys(), "all"],
        default="joint",
    )

    args = parser.parse_args()

    if args.config == "all":
        selected = list(CONFIGURATIONS.keys())
    else:
        selected = [args.config]

    rows = []

    for name in selected:
        overrides = {
            **COMMON_CONFIG,
            **CONFIGURATIONS[name],
        }

        print("\n" + "=" * 60)
        print(f"Configuration: {name}")
        print(f"Parameters: {overrides}")
        print("=" * 60)

        result = run_experiment(
            name=f"joint_{name}",
            overrides=overrides,
            policy="beam",
        )

        rows.extend(result)

    filename = f"joint_optimization_{args.config}"

    save_results(rows, filename)

    print("\nExperiment completed.")


if __name__ == "__main__":
    main()