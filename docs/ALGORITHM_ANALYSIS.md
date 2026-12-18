# Computational Efficiency Analysis and Adaptive Beam Search

## 1. Research Objective

The existing dynamic railway scheduling algorithm combines rolling-horizon simulation, event-driven reoptimization, beam search, and physically constrained train movement.

Although the algorithm improves weighted timetable deviation and delay propagation compared with FCFS scheduling, search operations account for more than 99% of the measured execution time in the evaluated eight-train beam-search experiments.

This study investigates opportunities to reduce computational cost without substantially degrading scheduling quality.

The main contributions are:

- A reproducible experimental benchmark framework.
- Sensitivity analysis of five scheduling parameters.
- Implementation of state-dependent adaptive beam-width scheduling.
- Comparative evaluation against fixed-width alternatives.
- Decision-log analysis to identify limitations of the adaptive heuristic.

## 2. Experimental Methodology

Five scheduling parameters were independently evaluated.

| Parameter | Tested Values | Baseline |
|---|---|---|
| Beam width | 1, 2, 3, 5 | 3 |
| Prediction horizon | 120, 180, 300 s | 300 s |
| Minimum update interval | 5, 15, 30 s | 15 s |
| Maximum update interval | 15, 30, 60 s | 30 s |
| Entry reordering | Enabled, Disabled | Enabled |

Each parameter setting was evaluated under normal and disrupted operating conditions using the same eight-train timetable.

The sensitivity analysis consists of 30 simulation runs across 15 experimental settings, including repeated baseline configurations.

Four additional simulations evaluate the two adaptive policies under both operating conditions.

The evaluation metrics include:

- Weighted timetable deviation.
- Unweighted timetable deviation.
- Total arrival lateness.
- Propagated arrival delay among unaffected trains.
- Number of search calls.
- Number of candidate rollouts.
- Measured execution time.
- Train completion and safety violations.

Candidate rollout counts are used as the primary indicator of search effort when the prediction horizon is fixed.

## 3. Beam Width Sensitivity

| Width | Normal Cost | Disrupted Cost | Normal Rollouts | Disrupted Rollouts |
|---|---:|---:|---:|---:|
| 1 | 1770.41 | 2530.99 | 1397 | 1405 |
| 2 | 1702.53 | 2526.99 | 2330 | 2503 |
| 3 | 1702.53 | 2526.99 | 3303 | 3552 |
| 5 | 1677.53 | 2526.99 | 5116 | 5515 |

Increasing beam width exhibits diminishing returns.

Beam width 2 achieves the same weighted objective as beam width 3 under both operating conditions while reducing candidate rollouts by approximately 29.5%.

Under disrupted conditions, increasing beam width beyond 2 provides no additional improvement in the weighted objective.

These results motivate more selective allocation of search effort.

![Beam Width Sensitivity](../results/figures/width_weighted_time_deviation.png)

![Beam Width Computational Cost](../results/figures/width_rollouts.png)

## 4. Prediction Horizon Sensitivity

| Horizon | Normal Cost | Disrupted Cost | Normal Rollouts | Disrupted Rollouts |
|---|---:|---:|---:|---:|
| 120 s | 1949.13 | 2637.81 | 2357 | 2604 |
| 180 s | 1760.97 | 2560.62 | 2858 | 3429 |
| 300 s | 1702.53 | 2526.99 | 3303 | 3552 |

The 300-second horizon reduces weighted timetable deviation by approximately 12.65% under normal conditions and 4.20% under disrupted conditions compared with the 120-second horizon.

Longer prediction horizons improve the observed weighted objective but increase the duration of individual candidate simulations.

The 180-second horizon represents a possible computational trade-off, while the existing 300-second horizon achieves the best weighted objective among the tested values.

![Prediction Horizon Sensitivity](../results/figures/horizon_weighted_time_deviation.png)

## 5. Minimum Update Interval Sensitivity

| Interval | Normal Cost | Disrupted Cost | Normal Rollouts | Disrupted Rollouts |
|---|---:|---:|---:|---:|
| 5 s | 1682.59 | 2510.99 | 5400 | 7177 |
| 15 s | 1702.53 | 2526.99 | 3303 | 3552 |
| 30 s | 1708.35 | 2525.79 | 2091 | 1929 |

Increasing the minimum update interval from 15 to 30 seconds reduces candidate rollouts by 36.69% under normal conditions and 45.69% under disrupted conditions.

The weighted objective remains nearly unchanged.

However, propagated delay increases from 155 to 166 seconds under disrupted conditions.

Frequent reoptimization therefore does not necessarily produce proportional improvements in scheduling quality.

![Minimum Update Interval](../results/figures/interval_rollouts.png)

## 6. Maximum Update Interval Sensitivity

| Interval | Normal Cost | Disrupted Cost | Propagated Delay |
|---|---:|---:|---:|
| 15 s | 1702.30 | 2526.99 | 164 s |
| 30 s | 1702.53 | 2526.99 | 155 s |
| 60 s | 1673.53 | 2526.99 | 172 s |

The disrupted weighted objective is insensitive to the tested maximum update intervals.

The existing 30-second setting produces the lowest measured propagated arrival delay.

These observations suggest that periodic updates alone do not determine scheduling quality. A separate trigger-policy ablation is required to isolate the contribution of event-driven reoptimization.

![Maximum Update Interval](../results/figures/periodic_propagated_delay.png)

## 7. Entry Reordering Ablation

| Metric | Disabled | Enabled |
|---|---:|---:|
| Normal weighted deviation | 1833.11 | 1702.53 |
| Disrupted weighted deviation | 2870.30 | 2526.99 |
| Disrupted arrival lateness | 1486 s | 1364 s |
| Propagated arrival delay | 276 s | 155 s |
| Disrupted rollouts | 3214 | 3552 |

Entry reordering reduces weighted timetable deviation by 7.12% under normal conditions and 11.96% under disrupted conditions.

Measured propagated arrival delay decreases by 43.84%, at the cost of approximately 10.52% additional candidate rollouts under disrupted conditions.

The normal unweighted deviation increases when reordering is enabled. Therefore, improvements should be interpreted with respect to the priority-weighted objective rather than as universal improvements for all trains.

![Entry Reordering](../results/figures/presentation_reordering.png)

## 8. Adaptive Beam Search Implementation

### 8.1. Scheduling Pressure

The adaptive policy estimates scheduling pressure using four observable features:

- A: number of active trains.
- U: number of upcoming trains within the configured observation window.
- C: number of blocked trains.
- D: presence of an observed disruption.

The pressure score is defined as:

P = I(A >= 2) + I(U >= 2) + 2I(C > 0) + 2I(D)

where I denotes an indicator function.

The default observation window is 120 seconds.

### 8.2. Beam Width Selection

| Pressure Score | Adaptive | Adaptive Capped |
|---|---:|---:|
| 0–1 | 1 | 1 |
| 2–3 | 3 | 3 |
| 4–6 | 5 | 3 |

The selected width remains fixed during the corresponding scheduling search.

The policy modifies search breadth without changing the underlying train movement model or physical feasibility constraints.

Adaptive scheduling is disabled by default to preserve the original fixed-width behavior.

## 9. Adaptive Search Evaluation

### 9.1. Normal Operation

| Policy | Weighted Cost | Rollouts |
|---|---:|---:|
| Fixed B=1 | 1770.41 | 1397 |
| Fixed B=2 | 1702.53 | 2330 |
| Fixed B=3 | 1702.53 | 3303 |
| Fixed B=5 | 1677.53 | 5116 |
| Adaptive | 1770.41 | 3668 |
| Adaptive Capped | 1770.41 | 3032 |

Both adaptive variants achieve the same weighted objective as Fixed B=1.

Compared with Fixed B=3, Adaptive Capped reduces rollouts by 8.20%, but increases weighted timetable deviation by 3.99%.

The unrestricted adaptive policy increases both weighted deviation and candidate rollouts.

Consequently, neither adaptive variant provides a superior quality-cost trade-off under the evaluated normal conditions.

![Normal Quality-Cost Trade-off](../results/figures/tradeoff_normal.png)

### 9.2. Disrupted Operation

| Policy | Weighted Cost | Rollouts | Propagated Delay |
|---|---:|---:|---:|
| Fixed B=1 | 2530.99 | 1405 | 144 s |
| Fixed B=2 | 2526.99 | 2503 | 155 s |
| Fixed B=3 | 2526.99 | 3552 | 155 s |
| Fixed B=5 | 2526.99 | 5515 | 168 s |
| Adaptive | 2526.99 | 4389 | 142 s |
| Adaptive Capped | 2526.99 | 3187 | 142 s |

Adaptive Capped achieves the same weighted objective as Fixed B=3 while reducing candidate rollouts by 10.28%.

Both adaptive variants report a propagated delay of 142 seconds.

However, propagated delay is calculated relative to each policy's own normal schedule. The difference cannot be attributed solely to improved disrupted operation.

Fixed B=2 remains more computationally efficient than either adaptive policy at the same weighted objective.

![Disrupted Quality-Cost Trade-off](../results/figures/tradeoff_disrupted.png)

## 10. Adaptive Decision Log Analysis

| Policy | Condition | B=1 | B=3 | B=5 | Mean Width |
|---|---|---:|---:|---:|---:|
| Adaptive | Normal | 15 | 21 | 8 | 2.68 |
| Adaptive | Disrupted | 15 | 16 | 14 | 2.96 |
| Adaptive Capped | Normal | 15 | 29 | 0 | 2.32 |
| Adaptive Capped | Disrupted | 15 | 30 | 0 | 2.33 |

![Adaptive Width Distribution](../results/figures/adaptive_width_distribution.png)

### 10.1. Initial Decision Quality

Both adaptive variants select beam width 1 during the first three normal scheduling searches.

The initial state contains three upcoming trains but no active trains, producing a pressure score of 1.

This state may nevertheless represent an important opportunity for entry-order optimization.

Both adaptive variants produce the same final entry order and weighted objective as Fixed B=1.

These observations suggest that physical congestion and decision importance are not necessarily equivalent. A controlled experiment modifying only the initial beam width is required to establish causality.

### 10.2. Excessive Beam Expansion

The unrestricted adaptive policy selects beam width 5 in 18.18% of normal searches and 31.11% of disrupted searches.

Restricting the maximum width to 3 reduces candidate rollouts by 17.34% under normal conditions and 27.39% under disrupted conditions relative to the unrestricted adaptive policy.

Both variants achieve identical final weighted objectives.

The evaluated scenarios therefore provide no evidence that expansion to width 5 improves the final objective.

### 10.3. Computational Implications

The unrestricted adaptive policy maintains a mean width below 3 but performs more rollouts than Fixed B=3.

Average beam width alone is therefore insufficient to characterize computational cost.

Search effort also depends on branching factors, the number of scheduling decisions, and the states in which wider beams are selected.

Future adaptive policies should incorporate decision uncertainty and the marginal value of additional candidate exploration.

## 11. Safety and Completion

All 34 sensitivity and adaptive evaluation runs completed all eight trains without recorded safety violations.

No configured incidents remained untriggered.

These results provide empirical evidence that the evaluated policies preserve the simulator's safety constraints. They do not constitute a formal proof of railway safety.

## 12. Recommended Parameter Candidates

| Parameter | Existing | Candidate |
|---|---|---|
| Beam width | 3 | 2 |
| Prediction horizon | 300 s | 300 s |
| Minimum update interval | 15 s | 30 s |
| Maximum update interval | 30 s | 30 s |
| Entry reordering | Enabled | Enabled |

These candidates are derived from independent parameter experiments.

Their combined performance has not been evaluated. Consequently, the existing default configuration remains unchanged.

![Computational Efficiency Summary](../results/figures/presentation_efficiency.png)

## 13. Limitations and Future Work

The current evaluation uses a single eight-train timetable and one disruption scenario.

Execution-time measurements may be affected by concurrent experiment execution.

Rollout counts are useful indicators of computational effort at a fixed horizon, but comparisons across different horizons must also consider rollout duration.

The sensitivity experiments vary one parameter at a time and do not establish interactions between parameters.

Future work includes:

- Joint parameter optimization.
- Evaluation on full weekday timetables.
- Multiple disruption scenarios and severity levels.
- Controlled runtime measurements.
- Decision-uncertainty-aware adaptive beam expansion.
- Minimum search width for critical entry-order decisions.
- Cost-gap-based candidate exploration.
- Multi-segment railway scheduling.

## 14. Reproduction

From the repository root, run:

    python -m experiments.parameter_sweep --group all
    python -m experiments.ablation_study --variant adaptive
    python -m experiments.ablation_study --variant adaptive_capped
    python -m experiments.analyze_decisions
    python -m experiments.plot_results

The CSV and JSON summaries are stored in results/.

Detailed simulation and search logs are generated under runs/experiments/.

## 15. Conclusion

The sensitivity analysis identifies substantial opportunities to reduce computational cost without proportionally degrading the weighted scheduling objective.

Fixed beam width 2 and longer minimum update intervals are particularly promising alternatives.

Adaptive beam-width scheduling has been implemented and experimentally evaluated, but the current pressure-based heuristic does not consistently outperform fixed-width policies.

The decision-log analysis identifies a potential mismatch between physical congestion and decision importance.

These findings provide an empirical foundation for more selective and scalable railway scheduling algorithms.