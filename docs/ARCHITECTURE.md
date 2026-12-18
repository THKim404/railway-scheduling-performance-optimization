# Track 1: Dynamic Railway Scheduling Architecture

## 1. System Overview

Track 1 models railway operations between Wangsimni and Cheongnyangni.

The scheduling architecture combines physically constrained train movement with rolling-horizon optimization.

The primary objective is to minimize priority-weighted timetable deviation while maintaining feasible train movement and reducing disruption propagation.

The modeled corridor consists of a 2,400-meter railway segment divided into nominal 200-meter blocks, with an additional approach region.

Overtaking is not permitted within the modeled single-direction corridor.

## 2. Architecture

The system consists of five major components:

1. Timetable and configuration loading.
2. Physical railway simulation.
3. Event-driven scheduling.
4. Rolling-horizon candidate evaluation.
5. Output recording and experimental analysis.

    Timetable / Vehicle Parameters / Incidents
                        |
                        v
                 Simulation World
                        |
                        v
                  Event Detection
                        |
                        v
                Scheduling Decision
                        |
                        v
              Candidate Plan Generation
                        |
                        v
              Rolling-Horizon Rollouts
                        |
                        v
               Beam Search and Pruning
                        |
                        v
                 Selected Feasible Plan
                        |
                        v
                 Physical Simulation
                        |
                        +----> Next Scheduling Event

## 3. Physical Simulation Layer

The physical simulation maintains the state of individual trains and railway resources.

Train characteristics include:

- Train length.
- Maximum speed.
- Acceleration.
- Braking capability.
- Scheduled departure and arrival times.
- Current position and velocity.
- Entry and completion status.

Train movement is simulated using discrete time steps.

The physical model incorporates block occupancy, train length, braking behavior, reaction time, and safety margins.

The scheduler proposes decisions, while the physical simulation determines whether those decisions can be executed under the modeled constraints.

This separation prevents optimization logic from directly overriding physical feasibility.

## 4. Event-Driven Scheduling

The scheduler does not necessarily perform a complete optimization at every physical simulation step.

Instead, scheduling searches are triggered by relevant changes in the operating state and configured update intervals.

The minimum update interval limits unnecessary repeated searches, while the maximum update interval provides periodic opportunities for reconsideration.

The existing baseline configuration uses:

- Minimum update interval: 15 seconds.
- Maximum update interval: 30 seconds.
- Prediction horizon: 300 seconds.
- Beam width: 3.

The sensitivity analysis evaluates the computational and scheduling consequences of changing these values.

## 5. Scheduling Decision Variables

The scheduling design considers three major categories of decisions.

### 5.1. Entry Time

The scheduler determines whether an eligible train should enter the modeled corridor immediately or after a controlled delay.

### 5.2. Entry Order

The scheduler evaluates alternative entry sequences when reordering is permitted and physically feasible.

Entry-order optimization must occur before irreversible corridor entry decisions.

### 5.3. Target Speed

The scheduler considers alternative target speeds to coordinate train movement and reduce unnecessary delay.

Candidate speeds remain subject to vehicle characteristics and railway constraints.

## 6. Rolling-Horizon Evaluation

Each candidate plan is evaluated through a forward simulation of the railway state.

The prediction horizon limits the future interval considered during candidate evaluation.

The simulator estimates the consequences of a candidate plan on train movement, timetable deviation, and feasibility.

Only the selected near-term decisions are applied to the actual simulation state.

The system subsequently reoptimizes when another scheduling event occurs.

This architecture allows decisions to adapt to newly observed operating conditions.

## 7. Beam Search

Exhaustively evaluating all combinations of entry times, entry orders, and target speeds would create a large search space.

Beam search limits this growth by retaining only a bounded number of promising partial plans during candidate expansion.

Candidate evaluation uses rolling-horizon simulation and the scheduling objective.

Infeasible candidate plans are excluded from further consideration.

The beam width controls the trade-off between search breadth and computational cost.

## 8. Adaptive Beam Search

The adaptive extension introduces a state-dependent beam-width selection policy.

Before a scheduling search, the policy measures:

- Active trains.
- Upcoming trains.
- Blocked trains.
- Observed disruptions.

A pressure score determines the effective search width.

The unrestricted policy selects among widths 1, 3, and 5.

The capped policy selects between widths 1 and 3.

The selected width is used during the corresponding search without changing the physical simulation model.

The original fixed-width behavior remains the default.

Experimental results indicate that the current adaptive heuristic requires further refinement, particularly in identifying important entry-order decisions before congestion develops.

## 9. Objective Function

The current evaluation prioritizes weighted timetable deviation.

Train categories may receive different scheduling weights to reflect operational priorities.

Candidate evaluation also considers unfinished waiting through a configured penalty.

Additional objectives, such as commuter headway regularity and explicit delay-propagation penalties, are potential extensions of the scheduling design.

They should not be treated as fully implemented objective terms without corresponding implementation and validation.

## 10. Computational Complexity

Let:

- B denote beam width.
- D denote the number of candidate expansion stages.
- K denote the maximum number of generated alternatives per retained plan.
- H denote prediction horizon.
- dt denote simulation time step.
- C_step denote the computational cost of one simulated time step.

A simplified upper-bound model for candidate evaluation is:

    O(D * B * K * (H / dt) * C_step)

This model assumes bounded branching at each expansion stage.

Actual runtime depends on candidate generation, caching, pruning, early termination, and the evolving railway state.

The total computational cost also depends on the number of scheduling searches performed during a simulation.

The adaptive pressure calculation requires a linear scan over the relevant train states, introducing approximately O(N) additional work per search.

The experimental results demonstrate that reducing beam width or search frequency can substantially reduce candidate rollout counts.

## 11. Module Responsibilities

| Module | Responsibility |
|---|---|
| config.py | Configuration and vehicle parameters |
| io.py | Timetable and incident loading |
| physics.py | Physical simulation and feasibility constraints |
| search.py | Scheduling decisions and candidate search |
| adaptive_search.py | State-dependent beam-width selection |
| cli.py | Simulation execution and experiment entry points |
| output.py | Simulation and search output recording |
| experiments/benchmark.py | Reproducible experimental execution |
| experiments/parameter_sweep.py | Parameter sensitivity analysis |
| experiments/ablation_study.py | Adaptive-policy comparison |
| experiments/analyze_decisions.py | Adaptive decision-log analysis |
| experiments/plot_results.py | Experimental visualization |
| experiments/plot_sensitivity.py | Parameter sensitivity visualization |

## 12. Validation

The adaptive policy is validated through unit tests and simulation experiments.

The sensitivity and adaptive evaluation consists of 34 completed simulation runs using the eight-train test timetable.

All runs complete all trains without recorded safety violations.

Further validation using larger timetables and more diverse disruptions is required before making general scalability or operational safety claims.

## 13. Extension Direction

The architecture separates physical simulation, scheduling decisions, and experimental evaluation.

This separation provides a foundation for extending the modeled corridor to multiple railway segments and shared infrastructure resources.

The proposed Track 2 extension is described in TRACK2_EXTENSION.md.