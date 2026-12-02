# Course methods in the scooter prototype

| Step | Implementation | Course connection |
|---|---|---|
| Allocate stock to vans | `dispatch.py` chooses a reachable pickup and delivery pair by earliest projected finish. It reserves surplus and deficit and caps the quantity at van capacity. | A greedy initializer builds feasible candidate trips for the search. The team uses it as its baseline. |
| Improve the visit order | `course_planner.py` evolves a permutation of trips for each van. A gene identifies a complete pickup and delivery pair. The original order seeds the population. Tournament selection picks parents, partially mapped crossover (PMX) preserves a permutation, swap mutation explores new orders, and elitism preserves the best order. | Week 9, slides 14–15 and 23, and Week 10, slides 19–28. The path-planning lab also uses a population to compare candidate routes and selection strategies. |
| Find the path for each leg | `routing.py` expands the road node with the smallest accumulated travel time using a priority queue and reconstructs the route from predecessors. Only open directed edges are available. Travel time depends on the scenario period. | Uniform-cost graph search, implemented as Dijkstra's algorithm. It optimizes time on the graph visible at the start of that search. |
| Execute the plan and replan | `simulation.py` advances to the next van arrival in simulation time. It updates the closed roads, vehicle load and station stock. When a closure blocks the remaining path, it searches again from the next available graph node and logs the new route. | Tutorial 11 and Lab Week 12 motivate the initial-state, action, precondition, effect and goal model. The Python event simulator executes that model and handles timed road closures. |

## State and actions

The state includes the time, station stock, van positions and loads, and closed roads. The initial state comes from the benchmark case. The target state has each station balanced and every van empty by the deadline.

| Action | Preconditions | Effects |
|---|---|---|
| Drive | The van is at the origin of a directed road and may enter before that road closes. | The van reaches the destination after the period-specific travel time. A van already on a road finishes that edge. |
| Pick up | The van is at the station, there is enough stock, and the load fits. | Decrease station stock and increase the van load. |
| Drop off | The van is at the station with enough scooters on board. | Increase station stock and decrease the van load. |

The GA first compares orders on deadline excess, distance and travel time using the current traffic weights. The simulator replays the greedy and evolved orders with the actual closures. The solver ranks those replays by final imbalance, unfinished visits, remaining van load, total distance and makespan. This keeps the greedy replay available if the evolved order performs worse. Assignments stay with the van chosen by dispatch, so whole-fleet optimality is unproven. A future search could move trips between vans and evaluate more candidates under closure scenarios.

## Reproduce the comparison

Run from the project root with the shared v2 suite under `.local/benchmarks_v2`.

```powershell
python kickoff.py solve .local/benchmarks_v2/cases/hard_morning_s11.json --planner greedy --output outputs/hard-greedy.json
python kickoff.py solve .local/benchmarks_v2/cases/hard_morning_s11.json --planner genetic --output outputs/hard-genetic.json
python kickoff.py check .local/benchmarks_v2/cases/hard_morning_s11.json outputs/hard-genetic.json --metrics outputs/hard-genetic.metrics.json
```

The shared evaluator's metrics JSON includes final makespan, distance and route details. For the SOS demo, solve `edge_closure_detour` using the default planner, evaluate it, then load the case, solution and its separate reroute log. The observed van `v0` reroutes at node `X` at minute 2 via `X_C` and `C_D`.

## Measured results

Both modes completed all 1,000 shared v2 scenarios. The GA reduced distance on 760 cases. Aggregate distance decreased from 78747.36 km to 75485.18 km (4.14%). These are sums across separate benchmark runs.

| Case | Greedy makespan (min) | GA makespan (min) | Greedy distance (km) | GA distance (km) |
|---|---:|---:|---:|---:|
| edge_closure_detour | 8.00 | 8.00 | 4.90 | 4.90 |
| easy_morning_s11 | 27.83 | 27.79 | 19.39 | 15.39 |
| medium_morning_s11 | 53.63 | 52.86 | 55.19 | 53.55 |
| hard_morning_s11 | 91.25 | 91.25 | 149.81 | 149.41 |

The shared benchmarks and updated SOS visualizer are credited external team contributions. The defense should describe the real contribution of each participant and include both benchmark metrics, the reroute demo, limitations, future work and the source link, as required by Week 14, slides 17–24.
