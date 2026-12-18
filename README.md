# Railway Scheduling Performance Optimization

Computational efficiency analysis and joint parameter optimization of an event-driven rolling-horizon railway scheduling algorithm using beam search.

**Wangsimni–Cheongnyangni Railway Corridor | Track 1**

---

## 1. Project Overview

This repository presents an experimental performance optimization study of the Track 1 railway scheduling simulator developed for the Wangsimni–Cheongnyangni corridor.

The original scheduling system combines a discrete-time physical railway simulator, event-driven replanning, rolling-horizon optimization, and beam search.

The objective of this supplementary study is to reduce computational effort while preserving scheduling quality and satisfying the safety constraints implemented in the simulator.

Rather than introducing a new scheduling algorithm or modifying the underlying physical model, this study investigates how scheduling parameters affect computational efficiency and solution quality.

The selected configuration combines a narrower beam width with a longer minimum replanning interval.

The experimental results demonstrate substantial computational savings in both small-scale test scenarios and a weekday timetable containing 134 trains.

## 2. Main Contributions

- Development of a reusable experimental benchmarking framework.
- Sensitivity analysis of five scheduling parameter groups.
- Joint optimization of beam width and minimum replanning interval.
- Comparative evaluation under normal and disrupted operating conditions.
- Larger-scale validation using a weekday timetable containing 134 trains.
- Quantitative analysis of computational efficiency, scheduling quality, and delay propagation.
- Structured experimental results in CSV and JSON formats.
- Reproducible generation of 33 experimental figures.
- Documentation of the scheduling architecture, experimental methodology, and research limitations.

## 3. Main Experimental Results

The final evaluation consists of 40 simulation runs across three experimental stages.

| Experimental Stage | Description | Runs |
|---|---|---:|
| Parameter Sensitivity Analysis | Five scheduling parameter groups | 30 |
| Joint Parameter Optimization | Four configurations under normal and disrupted conditions | 8 |
| Weekday Timetable Validation | Baseline and optimized configurations with 134 trains | 2 |
| **Total** | | **40** |

The run count includes repeated baseline configurations and does not represent 40 distinct parameter settings.

### 3.1. Optimized Configuration

| Parameter | Original Baseline | Optimized Configuration |
|---|---:|---:|
| Beam Width | 3 | 2 |
| Minimum Update Interval | 15 s | 30 s |
| Maximum Update Interval | 30 s | 30 s |
| Lookahead Horizon | 300 s | 300 s |
| Entry Reordering | Enabled | Enabled |

The physical simulation model, vehicle characteristics, train-specific weights, and safety constraints remain unchanged.

The optimized configuration is applied through experimental parameter overrides. The original simulator defaults are preserved.

### 3.2. Overall Performance

| Metric | 8 Trains: Normal | 8 Trains: Disrupted | 134 Trains: Normal |
|---|---:|---:|---:|
| Rollout Reduction | 55.71% | 61.49% | 23.75% |
| Runtime Reduction | 54.43% | 61.23% | 23.51% |
| Runtime Speedup | 2.19x | 2.58x | 1.31x |
| Weighted Cost Increase | 0.34% | 0.41% | 0.00% |
| Completed Trains | 8/8 | 8/8 | 134/134 |
| Recorded Safety Violations | 0 | 0 | 0 |

![Computational Efficiency Improvement](results/figures/final/06_final_efficiency_summary.png)

![Scheduling Quality Preservation](results/figures/final/07_final_quality_summary.png)

The optimized configuration reduces candidate rollouts by up to 61.49% in the eight-train experiments, with less than 0.5% increase in the weighted scheduling objective.

In the 134-train weekday validation, computational effort is reduced without degradation in the reported scheduling quality metrics.

## 4. Experimental Methodology

### 4.1. Computational Bottleneck

The scheduler repeatedly evaluates candidate scheduling decisions through forward simulation.

Each candidate rollout predicts future railway operations over a limited lookahead horizon.

The total number of rollouts can be expressed as:

```text
Total Rollouts = Number of Searches × Average Rollouts per Search
```

Computational effort can therefore be reduced through two complementary approaches:

- Reducing the number of candidate plans evaluated during each search.
- Reducing the frequency of scheduling optimization.

Beam width primarily affects the breadth of candidate exploration, while the minimum update interval affects the frequency of eligible replanning operations.

### 4.2. Parameter Sensitivity Analysis

Five parameter groups are evaluated independently.

| Parameter | Evaluated Values |
|---|---|
| Beam Width | 1, 2, 3, 5 |
| Lookahead Horizon | 120, 180, 300 s |
| Minimum Update Interval | 5, 15, 30 s |
| Maximum Update Interval | 15, 30, 60 s |
| Entry Reordering | Enabled, Disabled |

Each configuration is evaluated under normal and disrupted operating conditions.

The main evaluation metrics include:

- Weighted timetable deviation.
- Unweighted timetable deviation.
- Total arrival lateness.
- Propagated arrival delay.
- Number of scheduling searches.
- Number of candidate rollouts.
- Measured execution time.
- Completed trains.
- Recorded safety violations.

Reducing beam width from three to two preserves the weighted objective in both tested operating conditions while reducing candidate rollouts by approximately 29.5%.

![Beam Width Sensitivity](results/figures/width_rollouts.png)

Increasing the minimum update interval from 15 to 30 seconds reduces disrupted-scenario rollouts by 45.69%, with nearly unchanged weighted cost.

![Minimum Update Interval Sensitivity](results/figures/interval_rollouts.png)

These findings motivate the subsequent joint optimization experiment.

The sensitivity experiments include concurrent executions. Their runtime measurements may therefore be affected by computational resource contention. Candidate rollout counts are used as the primary computational comparison metric.

### 4.3. Joint Parameter Optimization

Four configurations are evaluated to distinguish the individual and combined effects of the selected parameters.

| Configuration | Beam Width | Minimum Update Interval |
|---|---:|---:|
| Baseline | 3 | 15 s |
| Width Only | 2 | 15 s |
| Interval Only | 3 | 30 s |
| Joint | 2 | 30 s |

All configurations retain a 300-second lookahead horizon, a 30-second maximum update interval, and enabled entry reordering.

The four configurations are evaluated sequentially under normal and disrupted operating conditions.

#### Normal Operation

| Configuration | Weighted Cost | Rollouts | Runtime |
|---|---:|---:|---:|
| Baseline | 1702.53 | 3303 | 109.91 s |
| Width Only | 1702.53 | 2330 | 82.86 s |
| Interval Only | 1708.35 | 2091 | 69.05 s |
| Joint | 1708.35 | 1463 | 50.09 s |

The joint configuration achieves:

- 55.71% fewer candidate rollouts.
- 54.43% lower measured runtime.
- 0.34% increase in weighted scheduling cost.

#### Disrupted Operation

| Configuration | Weighted Cost | Rollouts | Runtime |
|---|---:|---:|---:|
| Baseline | 2526.99 | 3552 | 129.56 s |
| Width Only | 2526.99 | 2503 | 101.55 s |
| Interval Only | 2525.79 | 1929 | 72.44 s |
| Joint | 2537.37 | 1368 | 50.23 s |

The joint configuration achieves:

- 61.49% fewer candidate rollouts.
- 61.23% lower measured runtime.
- Approximately 2.58x runtime speedup.
- 0.41% increase in weighted scheduling cost.

![Joint Rollout Comparison](results/figures/final/01_joint_rollouts.png)

![Joint Runtime Comparison](results/figures/final/02_joint_runtime.png)

![Computational Cost and Scheduling Quality Trade-off](results/figures/final/04_joint_tradeoff.png)

The optimized configuration represents an efficiency-oriented trade-off rather than an unconditional improvement in every scheduling metric.

For example, under disrupted conditions, total arrival lateness increases from 1364 to 1373 seconds, while measured propagated arrival delay increases from 155 to 170 seconds.

These changes should be considered alongside the substantial reduction in computational effort.

### 4.4. Weekday Timetable Validation

The selected configuration is additionally evaluated using a weekday timetable containing 134 trains.

| Metric | Baseline | Joint Optimization |
|---|---:|---:|
| Weighted Time Deviation | 2216.621715 | 2216.621715 |
| Unweighted Time Deviation | 1353.383534 | 1353.383534 |
| Total Arrival Lateness | 0 s | 0 s |
| Search Operations | 2441 | 2304 |
| Candidate Rollouts | 26631 | 20306 |
| Rollouts per Search | 10.91 | 8.81 |
| Search Runtime | 495.44 s | 377.01 s |
| Total Runtime | 503.42 s | 385.07 s |
| Simulation Steps | 69182 | 69182 |
| Safety Checks | 37773 | 37773 |
| Completed Trains | 134/134 | 134/134 |
| Recorded Safety Violations | 0 | 0 |

The optimized configuration achieves:

- 23.75% fewer candidate rollouts.
- 23.51% lower measured runtime.
- 1.307x runtime speedup.
- Identical weighted and unweighted scheduling objectives.
- Identical train entry order.
- Zero recorded safety violations.

![Weekday Timetable Validation](results/figures/final/05_weekday_validation.png)

The percentage reduction is smaller than in the eight-train experiments.

The baseline weekday workload requires only 10.91 rollouts per search, compared with approximately 79–81 rollouts per search in the eight-train experiments.

This suggests that the weekday workload provides fewer opportunities for reducing candidate exploration within individual scheduling decisions.

A larger total number of trains does not necessarily imply greater complexity at every local scheduling decision.

Further event-level analysis would be required to establish the precise causes of this difference.

### 4.5. Entry Reordering

The sensitivity analysis also evaluates the effect of allowing trains from different approach tracks to change their entry order.

| Metric | Reordering Disabled | Reordering Enabled |
|---|---:|---:|
| Disrupted Weighted Cost | 2870.30 | 2526.99 |
| Measured Propagated Arrival Delay | 276 s | 155 s |

Entry reordering reduces measured propagated arrival delay by 43.84% in the tested disrupted scenario.

![Entry Reordering Evaluation](results/figures/final/08_entry_reordering.png)

The propagation metric is calculated relative to each configuration's own normal operation. This distinction should be considered when interpreting the comparison.

## 5. Installation

The original railway simulator requires Python 3.10 or later and uses only the Python standard library.

The supplementary visualization scripts require additional Python packages.

The experiments were conducted using Python 3.12.3. The recorded Python package dependencies are provided in `requirements.txt`, and the Python version is recorded in `.python-version`.

### Linux / WSL

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Verify the installed dependencies:

```bash
python -m pip check
```

A clean-environment installation using the recorded dependency versions has not been independently verified.

## 6. Reproducing the Experiments

All commands should be executed from the repository root.

### 6.1. Unit Tests

```bash
python -m unittest discover -s tests -v
```

### 6.2. Benchmark Framework

```bash
python -m experiments.benchmark
```

This command provides a basic execution check of the reusable benchmarking framework.

### 6.3. Parameter Sensitivity Analysis

```bash
python -u -m experiments.parameter_sweep --group width
python -u -m experiments.parameter_sweep --group horizon
python -u -m experiments.parameter_sweep --group interval
python -u -m experiments.parameter_sweep --group periodic
python -u -m experiments.parameter_sweep --group reorder
```

Sequential execution is recommended when comparing measured runtime.

### 6.4. Joint Parameter Optimization

Evaluate all four configurations:

```bash
python -u -m experiments.joint_optimization --config all
```

Evaluate only the optimized configuration:

```bash
python -u -m experiments.joint_optimization --config joint
```

### 6.5. Weekday Timetable Validation

```bash
python -u -m experiments.weekday_validation --config all
```

Individual configurations can also be evaluated separately:

```bash
python -u -m experiments.weekday_validation --config baseline
python -u -m experiments.weekday_validation --config joint
```

The weekday experiments may require several minutes depending on the execution environment.

### 6.6. Reproducing All Experimental Figures

Generate all 33 experimental figures:

```bash
python -m experiments.plot_sensitivity
python -m experiments.plot_final_results
```

These commands read the existing experimental CSV files and do not require the simulations to be executed again.

The generated figures consist of:

| Figure Group | Number of Figures |
|---|---:|
| Beam Width Sensitivity | 5 |
| Lookahead Horizon Sensitivity | 5 |
| Minimum Update Interval Sensitivity | 5 |
| Maximum Update Interval Sensitivity | 5 |
| Entry Reordering Sensitivity | 5 |
| Final Optimization and Validation | 8 |
| **Total** | **33** |

Experimental summaries are saved in `results/`.

Detailed simulation logs are generated locally in `runs/` and are excluded from version control.

Re-executing the experiments may overwrite existing result files. Preserve a separate copy of the recorded results when comparing different execution environments.

## 7. Repository Structure

```text
railway-scheduling-performance-optimization/
│
├── README.md
├── VALIDATION.md
├── requirements.txt
├── .python-version
├── .gitignore
│
├── simulate.py
├── replay.py
│
├── rail_dispatch/
│   ├── __init__.py
│   ├── config.py
│   ├── io.py
│   ├── physics.py
│   ├── search.py
│   ├── output.py
│   └── cli.py
│
├── experiments/
│   ├── __init__.py
│   ├── benchmark.py
│   ├── parameter_sweep.py
│   ├── joint_optimization.py
│   ├── weekday_validation.py
│   ├── plot_sensitivity.py
│   └── plot_final_results.py
│
├── results/
│   ├── sensitivity_width.csv
│   ├── sensitivity_horizon.csv
│   ├── sensitivity_interval.csv
│   ├── sensitivity_periodic.csv
│   ├── sensitivity_reorder.csv
│   ├── joint_optimization_all.csv
│   ├── weekday_validation_all.csv
│   ├── ...
│   └── figures/
│       └── final/
│
├── docs/
│   ├── ALGORITHM_ANALYSIS.md
│   └── ARCHITECTURE.md
│
├── tests/
│   └── test_simulator.py
│
├── test_timetable.csv
├── test_scenario.json
└── weekday_timetable.csv
```

### Experimental Modules

| Module | Responsibility |
|---|---|
| `experiments/benchmark.py` | Reusable experimental benchmarking framework |
| `experiments/parameter_sweep.py` | Parameter sensitivity analysis |
| `experiments/joint_optimization.py` | Individual and joint parameter evaluation |
| `experiments/weekday_validation.py` | Validation using the 134-train weekday timetable |
| `experiments/plot_sensitivity.py` | Parameter sensitivity visualization |
| `experiments/plot_final_results.py` | Final optimization and validation visualization |
| `requirements.txt` | Recorded Python package dependencies |

### Technical Documentation

- [Algorithm Analysis](docs/ALGORITHM_ANALYSIS.md)
- [Scheduling Architecture](docs/ARCHITECTURE.md)

---

## 8. Original Railway Scheduling Simulator

The following sections document the underlying simulator and scheduling architecture on which the performance optimization study is based.

The simulator separates the physical railway simulation from event-driven beam search, following the original project pseudocode and subsequent feedback.

The eight-train test timetable is intended for controlled experimental evaluation. It should not be interpreted as an actual railway operating timetable.

### 8.1. Quick Start

Run the simulator with the test timetable:

```bash
python simulate.py run --timetable test_timetable.csv --display live --speed 20
```

The simulation clock pauses while the scheduler evaluates candidate plans.

The terminal displays the current search stage and cumulative number of evaluated candidates.

The `--speed 20` option specifies an upper bound on playback speed, excluding optimization computation time. It does not imply that scheduling optimization is completed in real time.

Run the simulator using a custom timetable:

```bash
python simulate.py run --timetable my_timetable.csv --out runs/my_schedule --display live
```

An optional JSON configuration file can be supplied through the `--config` argument.

Display simulation states without clearing the terminal:

```bash
python simulate.py run --timetable test_timetable.csv --display log --out runs/log_demo
```

Compare FCFS and beam search under normal and disrupted conditions:

```bash
python simulate.py compare --timetable test_timetable.csv --scenario test_scenario.json --display quiet --out runs/comparison
```

The comparison command executes four simulations and therefore requires more computation than an individual simulation run.

It is recommended to begin parameter evaluation using a short timetable.

Replay previously recorded results:

```bash
python replay.py runs/my_schedule --speed 20
```

Replay does not repeat the scheduling optimization and can be used for repeated demonstrations.

The replay interface displays recorded train positions, speeds, block occupancy, and the most recent scheduling decisions.

Reservation information can be inspected through the original simulation display and event logs.

## 9. Railway Model and Assumptions

| Component | Model Specification |
|---|---|
| Direction | One directional track from Wangsimni to Cheongnyangni |
| Main Track | 2400 m |
| Block Length | 200 m |
| Main-track Blocks | 12 |
| Intermediate Stations | Intermediate stops omitted |
| Wangsimni | Train-specific stopping or passing operation |
| Cheongnyangni | All trains stop |
| Approach Tracks | `suin` for Suin–Bundang services and `main` for other services by default |
| Entry Reordering | Allowed only between different approach tracks |
| Same-track Ordering | Original timetable order preserved |
| After Merging | No overtaking or order changes |
| Base Operating Speed | 80 km/h |
| Recovery Speed Limit | Up to 90 km/h |
| Train Priority | KTX: 3, ITX: 2, Gyeongui–Jungang and Suin–Bundang: 1 |

The 2.4 km corridor, 200 m blocks, 90 km/h speed limit, and two approach tracks are modeling assumptions used in this study.

The model does not reproduce verified real-world block boundaries, switch layouts, platform assignments, or railway interlocking systems.

The approach tracks are separated based on the project assumption that Suin–Bundang services use a separate platform at Wangsimni.

Actual route conflicts within the station are not explicitly validated.

After arriving at Cheongnyangni, trains remain stationary for a default duration of 30 seconds and then proceed through a virtual exit section at a speed not exceeding 40 km/h.

The final block is released only after the rear of the train clears the main track.

The virtual exit section represents rear-end clearance and resource release timing rather than the actual platform capacity of Cheongnyangni Station.

This assumption can influence arrival-side congestion and experimental results.

## 10. Timetable Input Format

The simulator accepts UTF-8 or UTF-8 BOM CSV files.

The number of trains is not fixed.

### 10.1. Required Columns

| Column | Description | Example |
|---|---|---|
| `train_id` | Unique train identifier | `K001` |
| `train_type` | Train category | `KTX` |
| `scheduled_departure` | Scheduled departure or passing time at Wangsimni | `08:01:15` |
| `scheduled_arrival` | Scheduled arrival time at Cheongnyangni | `08:03:25` |
| `stops_wangsimni` | Whether the train stops at Wangsimni | `1` or `0` |

### 10.2. Optional Columns

| Column | Description |
|---|---|
| `approach_track` | Approach track identifier; defaults to `suin` for Suin–Bundang services and `main` otherwise |
| `length_m` | Overrides the default vehicle length |
| `weight` | Overrides the default train priority weight |
| `pass_speed_kmh` | Initial speed in the virtual approach section; defaults to 80 km/h |
| `departure_delay_s` | Initial departure or approach delay; defaults to zero |

Supported train categories are:

- `GYEONGUI`
- `SUIN`
- `KTX`
- `ITX`

The simulator also recognizes the corresponding Korean railway service names.

Time values can be represented using `HH:MM`, `HH:MM:SS`, or seconds elapsed since midnight.

Operations after midnight must be explicitly represented using values such as `24:05:00`.

An arrival time earlier than the departure time is not automatically interpreted as an operation on the following day.

Trains are not permitted to depart before their scheduled departure time.

Both early and late arrivals contribute to the scheduling objective.

Physically infeasible timetable targets are evaluated through simulation, and their resulting deviations are reported.

Empty timetables, duplicate train identifiers, invalid train categories, and negative delay values are treated as input errors.

## 11. Scheduling Architecture

The scheduling system consists of three interacting components:

1. Physical railway simulation.
2. Event-driven scheduling and replanning.
3. Rolling-horizon beam search.

The physical simulator maintains the current railway state and enforces movement and safety constraints.

The scheduling layer evaluates candidate entry decisions and speed policies through forward simulation.

The rolling-horizon framework limits the future interval considered during each scheduling decision.

Only selected immediate decisions are applied before the system observes subsequent railway states and performs additional optimization.

## 12. Beam Search Implementation

The original beam search follows an incremental expansion process.

1. Copy the current railway state and include active trains and trains scheduled to depart within the next 300 seconds. Trains already waiting due to delays remain within the evaluation scope.

2. Expand departure authorization times for the first train that has not entered the main track. The default candidate offsets are 0, 5, 10, 15, and 20 seconds after the earliest feasible time. The existing plan is also retained as a candidate.

3. Generate entry reordering candidates when the leading trains from different approach tracks have scheduled departure times within 120 seconds of each other. A train cannot bypass its predecessor on the same approach track.

4. Evaluate each candidate through forward simulation over the lookahead horizon. Retain the best B feasible candidates according to the scheduling objective. The original default beam width is three.

5. Process active trains in order of proximity to Cheongnyangni. Expand their speed policies, evaluate the resulting plans through forward simulation, and retain the best B candidates. Speed policies for the departure candidate associated with the current stage are also evaluated.

6. Repeat the expansion process for subsequent scheduled departures within the lookahead horizon. Departure decisions and speed policies are therefore evaluated incrementally rather than generating every departure combination before considering speed policies.

7. Compare the best remaining candidate against the existing plan and apply the selected plan. Replanning is performed from the newly observed railway state when subsequent scheduling events occur.

### 12.1. Merge Commitment

An approach train with an already committed merge authorization is protected by a `token`.

The scheduler cannot move that train behind another train or postpone its authorization in a way that creates an unexpected braking-distance violation.

After a train enters the main track, its physical order is fixed by `entry_sequence`.

### 12.2. Speed Policies

Speed candidates are dynamic policies rather than fixed numerical speeds.

Each policy is evaluated again during every physical simulation step.

| Policy | Description |
|---|---|
| `base` | Base operation at 80 km/h |
| `recover` | Delay-dependent recovery speed limit between 80 and 90 km/h |
| `timetable` | Speed calculated from remaining distance and time until scheduled arrival, subject to the recovery limit |
| `follow` | Speed adjusted according to the preceding train and estimated block release time |

The recovery speed limit is defined as:

```text
v_recovery = 80 + 10 × min(1, max(0, predicted_delay) / 60)
```

The resulting speed is expressed in km/h.

Vehicle-specific maximum speed limits are applied separately.

The block release prediction used by `follow` and the remaining-time calculation used by `timetable` are heuristic estimates.

Actual movement remains constrained by physical resource availability and braking requirements.

Consequently, a train using the `base` policy may decelerate or stop when the track ahead is unavailable.

Similarly, selecting the `recover` policy does not guarantee continuous operation at 90 km/h.

### 12.3. Candidate Evaluation

Each partial candidate is evaluated by predicting the future state of the relevant active and scheduled trains rather than evaluating only the train whose decision is being modified.

Repeated evaluations of identical plans are cached within an individual search operation.

Beam search does not guarantee a globally optimal solution.

Scheduling quality and computational effort depend on beam width, candidate expansion intervals, and the lookahead horizon.

## 13. Event-driven Replanning

The physical simulation advances in discrete time steps of one second by default.

Replanning requests are generated under the following conditions:

- A newly scheduled train enters the 300-second prediction window.
- A train appears in an approach section.
- A departure authorization time is reached.
- A block is released while a train is waiting to enter.
- Another train's occupancy, reservation, or merge priority begins to restrict movement.
- A previously detected movement restriction remains resolved for three consecutive seconds.
- An external operating disruption begins or ends.
- A train arrives at Cheongnyangni.
- The difference between a short-term position prediction and the actual position exceeds half a block.
- The maximum update interval has elapsed.

Under the original configuration, similar consecutive events are grouped within a minimum update interval of 15 seconds.

New in-service disruptions trigger immediate replanning regardless of this interval.

Setting `min_update_s=0` allows event-driven replanning without the minimum interval restriction.

Physical safety control is performed at every simulation step independently of the scheduling update interval.

The optimized configuration increases the minimum update interval from 15 to 30 seconds while preserving the existing event logic and physical safety controls.

### 13.1. Following-constraint Detection

Following constraints are detected by comparing the actual permitted movement with a hypothetical movement in which resource restrictions imposed by other trains are removed.

The comparison preserves the same speed policy, acceleration and braking limits, station stopping conditions, and departure authorization time.

Normal departure acceleration, scheduled station braking, and deceleration caused by a train's own disruption do not independently trigger following-constraint events.

Replanning is not performed after all trains have arrived and are only clearing the virtual exit section.

## 14. Physical Simulation and Safety Model

### 14.1. Block Occupancy

Let x represent the front position of a train and l represent its length.

The train occupies every block overlapping the interval:

```text
[x - l, x)
```

Negative-position blocks in approach sections are separate resources for each approach track.

Blocks beyond Wangsimni are shared main-track resources.

A block and the corresponding reservations behind the train are released immediately after the physical update confirms that the train's rear has cleared the block.

No additional block release waiting time is imposed.

### 14.2. Braking-distance Constraint

The required stopping distance is calculated as:

```text
d_stop = v × reaction_time + v² / (2 × braking_rate) + safety_margin
```

Where:

- `v` is the train speed in m/s.
- `braking_rate` is the service braking rate in m/s².
- `reaction_time` defaults to one second.
- `safety_margin` defaults to ten meters.

The reaction time contributes additional distance to the braking feasibility calculation.

It does not represent a separate mechanism that delays the execution of control commands.

### 14.3. Movement Authority

At each simulation step, resources ahead of trains are reserved beginning with the leading train.

The end of the reserved resources defines the train's movement authority.

The simulator checks whether the train can stop within this authority from its proposed next-step position and speed.

Candidates that cannot satisfy the constraint even under maximum service braking are rejected.

When a train reaches its target speed during a simulation step, movement distance is integrated separately over the acceleration or deceleration interval and the constant-speed interval.

### 14.4. Safety Validation

Independent safety checks detect:

- Overlapping block occupancy.
- Block boundary entry without reservation.
- Main-track overtaking.
- Speed-limit violations.
- Acceleration-limit violations.
- Braking-limit violations.
- Insufficient stopping distance.

If a violation is detected during actual simulation execution, the simulator records failure information and terminates the run.

Arrival is recognized when the train's front position is within two centimeters of the target position and its speed is below 0.05 m/s.

### 14.5. Approach-track Simulation

Passing trains are initialized with physical positions and speeds within a virtual approach section of 800 meters by default.

If entry is delayed, passing trains decelerate within the approach section and stop or restart when necessary.

Their speed is not instantaneously reset to zero at main-track entry.

Stopping trains are initialized at the Wangsimni stopping position with zero speed when departure preparation is complete.

The preceding station stopping process outside the modeled corridor is omitted.

## 15. Scheduling Objective and Delay Propagation

### 15.1. Weighted Scheduling Objective

The timetable deviation objective is defined as:

```text
J = Σ w_i × (
    alpha × |d_i - d_i_scheduled|
    + beta × |a_i - a_i_scheduled|
)
```

Where:

- `d_i` is the actual departure or entry time of train i.
- `d_i_scheduled` is its scheduled departure time.
- `a_i` is its actual arrival time.
- `a_i_scheduled` is its scheduled arrival time.
- `w_i` is its priority weight.
- `alpha` and `beta` default to one.

Default train weights are:

| Train Type | Weight |
|---|---:|
| KTX | 3 |
| ITX | 2 |
| Gyeongui–Jungang | 1 |
| Suin–Bundang | 1 |

The `results.csv` output records signed timetable deviations.

The `summary.json` output separately records the absolute-deviation objective and the sum of positive arrival lateness.

Headway regularity is not included in the implemented objective.

Automatic generation of additional railway services is also outside the current implementation scope.

Additional service candidates can be evaluated by adding rows to the timetable CSV.

### 15.2. Terminal Cost Estimation

Trains that have not arrived by the end of the 300-second prediction horizon receive estimated arrival times.

These estimates account for remaining distance, acceleration and braking time, and remaining disruption-related stopping time.

Trains that have not entered the corridor are evaluated using planned entry time, current time, and readiness time.

A small auxiliary penalty is applied to accumulated stopping time for unfinished trains.

This terminal estimation reduces the tendency to postpone delay beyond the finite prediction horizon.

It is a heuristic approximation rather than an exact future cost.

### 15.3. Delay Propagation

The comparison framework pairs normal and disrupted executions of the same scheduling policy.

For trains that are not directly affected by injected disruptions, positive additional arrival delays are summed to obtain the propagated arrival delay metric.

The arrival deviation of a directly affected train may include disruption effects, reacceleration time, and interactions with other trains.

Subtracting the injected disruption duration from the total delay does not necessarily isolate pure propagated delay.

Scenarios containing multiple directly affected trains do not provide a causal decomposition of each individual disruption.

## 16. Disruption Modeling

Disruptions can be supplied through JSON scenario files.

Example:

```json
[
  {
    "train_id": "G001",
    "kind": "departure",
    "duration_s": 120
  },
  {
    "train_id": "K001",
    "kind": "stop",
    "at_position_m": 900,
    "duration_s": 60
  },
  {
    "train_id": "I001",
    "kind": "slow",
    "at_time": "08:03:00",
    "duration_s": 90,
    "speed_kmh": 30
  }
]
```

This example illustrates the supported scenario format. The recorded experiments use the scenario provided in `test_scenario.json`.

### 16.1. Departure Delay

The `departure` disruption postpones departure readiness or appearance in the approach section.

When combined with the CSV field `departure_delay_s`, the delays are added together.

The resulting readiness time is known to the scheduler from initialization.

### 16.2. Temporary Stop

The `stop` disruption initiates service braking when its triggering condition is reached during main-track operation.

After stopping, the train remains stationary for the specified duration and then accelerates again.

The resulting arrival delay may exceed `duration_s` because braking and acceleration require additional time.

The `at_position_m` field specifies the position at which braking begins rather than the final stopping position.

### 16.3. Temporary Speed Restriction

The `slow` disruption reduces the target speed limit for the specified duration.

Physical deceleration is required before the train reaches the reduced speed.

This represents a sudden operating instruction rather than a predefined restricted-speed track section that requires compliance before entering its boundary.

### 16.4. Disruption Visibility

In-service disruptions are not exposed to candidate predictions before their actual occurrence.

After a disruption begins, its remaining duration is included in subsequent predictions.

Disruptions whose triggering conditions are not reached before arrival or simulation termination are reported through `untriggered_incidents`.

Only one triggering condition, either position-based or time-based, should be specified for an individual in-service disruption.

### 16.5. Random Scenario Generation

Generate a reproducible random scenario:

```bash
python simulate.py random-scenario --timetable test_timetable.csv --seed 42 --count 3 --out runs/random42
```

Execute the generated scenario:

```bash
python simulate.py run --timetable test_timetable.csv --scenario runs/random42/scenario.json --out runs/random42/result --display live
```

## 17. Simulation Outputs

The simulator produces detailed execution records in addition to the supplementary experimental summaries.

| Output File | Description |
|---|---|
| `results.csv` | Scheduled and actual departure and arrival times, deviations, and stopping times |
| `trajectory.csv` | Recorded position, speed, acceleration, target speed, and movement authority |
| `events.jsonl` | Approach, merge commitment, entry, block release, disruption, arrival, and exit events |
| `search.jsonl` | Replanning reasons, candidate counts, pruning information, selected plans, and entry decisions |
| `summary.json` | Scheduling objective, arrival lateness, search counts, runtime, and safety statistics |
| `effective_config.json` | Effective simulation configuration |
| `effective_vehicles.json` | Effective vehicle characteristics, including train-specific length overrides |
| `failure.json` | Failure time and train states when a simulation violation occurs |
| `comparison.csv` | Comparative scheduling results and propagated delay |
| `comparison.json` | Structured comparison results |

Trajectory snapshots are recorded every five seconds by default.

The terminal interface displays block occupancy, reservations, train positions, speeds, planned times, actual times, search stages, and candidate evaluation counts.

The `stopped_time_s` metric includes stationary time in approach sections, on the main track, and at Cheongnyangni.

It should not be interpreted as pure scheduling waiting time.

### 17.1. Departure Decision Records

The `departure_decisions` field in `search.jsonl` records:

| Field | Description |
|---|---|
| `base_s` | Earliest reference time for the departure decision |
| `gate_s` | Selected departure authorization time |
| `offset_s` | Additional planned waiting time relative to the reference time |
| `gate_changed` | Whether the authorization time changed |
| `merge_committed` | Whether merge authorization has already been committed |

The reference time is calculated as:

```text
base_s = max(current_search_time, departure_readiness_time)
```

The additional planned waiting time is calculated as:

```text
offset_s = gate_s - base_s
```

When an already committed authorization is preserved, the offset may be negative.

The search log also records `entry_order_changed` and the pending train order before and after optimization.

Planned additional waiting time must be distinguished from actual entry delays caused by railway resource contention.

Future scheduling decisions may change during subsequent replanning operations.

## 18. Core Simulator Modules

| Module | Responsibility |
|---|---|
| `rail_dispatch/config.py` | Simulator parameters and vehicle characteristics |
| `rail_dispatch/io.py` | Timetable and scenario loading and validation |
| `rail_dispatch/physics.py` | Approach, main-track, and exit movement; resource management and safety checks |
| `rail_dispatch/search.py` | Event detection, incremental beam search, and scheduling objective |
| `rail_dispatch/output.py` | Terminal visualization and CSV/JSON recording |
| `rail_dispatch/cli.py` | Simulation execution, comparison, and random scenario commands |
| `simulate.py` | Simulator command-line entry point |
| `replay.py` | Playback of recorded simulation results |

The supplementary experiments operate through the existing simulator interfaces.

The benchmark framework loads the simulator configuration, applies experimental parameter overrides, executes the simulation, and records structured performance metrics.

This separation allows scheduling parameters to be evaluated without modifying the physical simulation model.

## 19. Validation

Run the simulator unit tests:

```bash
python -m unittest discover -s tests -v
```

The unit tests cover:

- Timetable and time-value interpretation.
- Train priority weights.
- Acceleration and braking integration.
- Rear-end block occupancy.
- Immediate block release.
- Forward braking feasibility.
- Approach-track deceleration.
- Disruption injection.
- Non-disclosure of future disruptions.
- Entry reordering constraints.
- Terminal cost estimation.
- Beam search behavior.
- Following-constraint event detection.

The original simulator validation also includes dense randomized timetables evaluated using an interval-overlap check separate from the simulator's block occupancy function.

The acceleration and braking test uses the configured vehicle-specific physical limits rather than an unrelated fixed threshold.

All trains completed their journeys in the reported optimization experiments, and no safety violations were recorded.

### 19.1. Release Validation

The reported experimental results were collected before release cleanup, with adaptive search disabled.

The release restores the original fixed-width scheduler and removes the exploratory adaptive-search implementation from the final study.

The restored simulator passes the unit tests.

Full simulation experiments were not repeated after release cleanup.

The original experimental CSV and JSON files are preserved without modifying their recorded metrics or historical configuration fields.

Consequently, the experimental results and the post-cleanup unit test verification represent distinct validation stages.

## 20. Experimental and Modeling Limitations

### 20.1. Experimental Limitations

- The eight-train experiments evaluate a limited set of operating conditions and disruptions.
- The larger-scale validation uses one weekday timetable containing 134 trains.
- The weekday validation does not include artificially injected disruptions.
- Some timetable entries are estimated from available railway timetable information.
- Runtime measurements are individual measurements rather than averages across repeated trials.
- Earlier sensitivity experiments may have been affected by concurrent execution.
- Candidate rollout counts do not capture every component of computational cost.
- The optimized configuration is empirically selected and is not proven globally optimal.
- Full simulation experiments were not repeated after release cleanup.
- Zero recorded safety violations demonstrate successful simulation-based validation under the tested conditions rather than a formal railway safety guarantee.

### 20.2. Physical Modeling Limitations

The simulator uses constant acceleration and constant service braking rates.

The following physical and infrastructure characteristics are simplified or omitted:

- Reduced traction performance at high speeds.
- Jerk constraints.
- Track gradients.
- Track curvature.
- Signal-aspect-specific speed restrictions.
- Actual station route conflicts.
- Verified railway interlocking behavior.
- Detailed platform capacity.
- Real-world block boundaries.

The virtual approach and exit sections are modeling abstractions.

The simulator should therefore be interpreted as an experimental scheduling environment rather than a production railway control system.

## 21. Conclusion

This study demonstrates that substantial computational savings can be achieved through empirical parameter optimization of an existing rolling-horizon railway scheduling algorithm.

The selected configuration combines a beam width of two with a minimum replanning interval of 30 seconds.

The eight-train experiments achieve:

- 55.71–61.49% fewer candidate rollouts.
- Up to 2.58x measured runtime speedup.
- Less than 0.5% increase in the weighted scheduling objective.

The 134-train weekday timetable validation achieves:

- 23.75% fewer candidate rollouts.
- 23.51% lower measured runtime.
- Identical reported scheduling quality metrics.
- Identical train entry order.
- Completion of all 134 train operations.
- Zero recorded safety violations.

These results support the use of parameter sensitivity analysis, joint configuration evaluation, and workload-based validation when optimizing the computational efficiency of railway scheduling systems.

## 22. Project Attribution

This repository is a supplementary experimental study based on the original collaborative railway scheduling project.

Original team project:

https://github.com/THKim404/railway-scheduling-optimization

The underlying railway simulator and scheduling architecture were developed collaboratively as part of the team project.

The supplementary work presented in this repository focuses on:

- Experimental benchmarking.
- Computational efficiency analysis.
- Scheduling parameter sensitivity evaluation.
- Joint parameter optimization.
- Weekday timetable validation.
- Experimental result visualization.
- Technical analysis and documentation.

The repository preserves the original scheduling architecture while providing a focused evaluation of its computational performance.

The optimized configuration is presented as an experimentally supported parameter recommendation rather than a replacement for the original team scheduling algorithm.