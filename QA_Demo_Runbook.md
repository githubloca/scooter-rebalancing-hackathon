# QA, benchmark measurements and defense

Verified solver revision: `6dc34c113af8c04a199ef3bad4e6ed732b296261`. The QA commit adds evidence without changing the solver. Runs used Python 3.14.2 and the [shared benchmarks v2 release](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-workflow).

## Reproduce the checks

Extract the shared archive to `.local/benchmarks_v2` and run the following from the repository root. The commands create local solution, reroute and evaluator JSON files for every case.

```sh
python3 kickoff.py smoke
python3 -m compileall -q contracts.py kickoff.py dispatch.py routing.py simulation.py checks

for case_name in edge_closure_detour edge_closure_at_junction \
  edge_closure_during_traversal easy_morning_s11 medium_morning_s11 hard_morning_s11
do
  case_path=".local/benchmarks_v2/cases/$case_name.json"
  python3 kickoff.py solve "$case_path" --output "outputs/$case_name.json" &&
  python3 kickoff.py check "$case_path" "outputs/$case_name.json" \
    --metrics "outputs/$case_name.metrics.json"
  python3 -c 'import json,sys; print("Logged reroutes:", len(json.load(open(sys.argv[1]))["reroutes"]))' \
    "outputs/$case_name.reroutes.json"
done
```

The syntax check passed. The published smoke control uses the release's reference solution and reports `Complete: True`, remaining deficit 0, makespan 8.00 min, distance 4.90 km and one automatic reroute.

## Integrated solver results

| Team case | Complete | Unmet target | Makespan (min) | Distance (km) | Solver reroutes |
|---|---|---:|---:|---:|---:|
| edge_closure_detour | true | 0 | 8.00 | 4.90 | 1 |
| edge_closure_at_junction | true | 0 | 8.00 | 3.40 | 1 |
| edge_closure_during_traversal | true | 0 | 4.00 | 2.00 | 0 |
| easy_morning_s11 | true | 0 | 27.83 | 19.39 | 0 |
| medium_morning_s11 | true | 0 | 53.63 | 55.19 | 0 |
| hard_morning_s11 | true | 0 | 91.25 | 149.81 | 0 |

All six solve and check pairs passed. The table counts solver events from the separate reroute logs. The evaluator's `reroute_count` measures automatic routing and reports zero on the successful closure solution because it receives the explicit detour. The other periods, seeds and scenarios in the shared suite were outside this run.

## Replay the closure in SOS

The [closure evidence](qa/closure/) includes the team solution, solver reroute log and evaluator metrics from this run.

Open `demo-assets/vizualizator.html` from the [English QA kit](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-en).

1. Load `.local/benchmarks_v2/cases/edge_closure_detour.json` as Case and `.local/benchmarks_v2/results/example_solution.json` as Solution. The reference replay shows complete at 8.00 min with 4.90 km, zero unmet target and one automatic reroute.
2. Keep the same case and load `outputs/edge_closure_detour.json` as Solution and `outputs/edge_closure_detour.reroutes.json` as Reroute log. The same completion and totals appear, with one reroute from the imported log.
3. Start playback. `v0` departs `A` at minute 0. `X_D` closes at minute 1. At minute 2, `v0` reaches `X` and replaces the remaining leg `X_D` with `X_C`, `C_D`. The explicit delivery path preserves `A_X`, followed by `X_C` and `C_D`. The van reaches `D` at minute 8.
4. Safari verified the control and team inputs using the original SOS file handlers with a local test fixture. The test matched completion, deficit, duration, distance, reroute count, node, timestamp and the traversed edges. The team run also matched the original and replacement edge lists in the solver log.

Credit the shared benchmarks v2 evaluator and the SOS Scooter Rebalancing Visualizer from the QA kit during the live demo.

## Defense outline

| Slide | Content |
|---|---|
| Problem | Move scooters from surplus to deficit stations using capacity-limited vans on a directed road network with closures. |
| Team contributions | Integration connected the common CLI and evaluator. Dispatch assigns pickup and delivery pairs. Routing finds the fastest available directed paths. Simulation executes van plans and logs changes. QA reproduced the benchmarks and replayed the detour in SOS. |
| Algorithms | Dispatch greedily selects the feasible trip with the earliest estimated finish. Routing uses Dijkstra with period-specific travel times. Simulation processes arrivals in time order and replans from the next node when a remaining edge closes. |
| Benchmarks | Present the four required team cases and their observed completion, deficit, makespan, kilometres and solver reroutes from the table above. |
| Live demo | Show the closure at minute 1 and the route change at `X` at minute 2. Show that the resulting delivery path retains `A_X`. |
| Strengths and limits | Explicit paths and event logs make the replay auditable. Greedy allocation gives no global optimality guarantee and the initial allocation uses static route estimates. |
| Future work | Compare dispatch against a stronger optimization baseline, incorporate closure forecasts into allocation and expand coverage across periods and seeds. |
| Sources | [Team repository](https://github.com/githubloca/scooter-rebalancing-hackathon), shared benchmarks v2, and the SOS visualizer from the English QA kit. |

Confirm the final defense PDF, source-link visibility, submission format and Moodle deadline with the captain before submitting.
