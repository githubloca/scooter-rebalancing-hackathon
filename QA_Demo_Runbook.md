# QA, benchmark measurements and defense

Verified solver revision: `1a0b3e42136262aa42d89400dcd9bfb04d58f767`. This revision includes the genetic planner from PR #10. Runs used Python 3.14.2 and the [shared benchmarks v2 release](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-workflow).

## Reproduce the checks

Extract the shared archive to `.local/benchmarks_v2` and run the following from the repository root. The commands create local solution, reroute and evaluator JSON files for every case.

```sh
set -e
python3 kickoff.py smoke
python3 -m compileall -q contracts.py kickoff.py dispatch.py routing.py simulation.py course_planner.py checks

for mode in greedy genetic
do
  for case_name in edge_closure_detour edge_closure_at_junction \
    edge_closure_during_traversal easy_morning_s11 medium_morning_s11 hard_morning_s11
  do
    case_path=".local/benchmarks_v2/cases/$case_name.json"
    output="outputs/qa-$mode/$case_name"
    python3 kickoff.py solve "$case_path" --planner "$mode" --output "$output.json"
    python3 kickoff.py check "$case_path" "$output.json" --metrics "$output.metrics.json"
    python3 -c 'import json,sys; print("Logged reroutes:", len(json.load(open(sys.argv[1]))["reroutes"]))' \
      "$output.reroutes.json"
  done
done

for case_name in edge_closure_detour easy_morning_s11 medium_morning_s11 hard_morning_s11
do
  case_path=".local/benchmarks_v2/cases/$case_name.json"
  output="outputs/qa-default/$case_name"
  python3 kickoff.py solve "$case_path" --output "$output.json"
  python3 kickoff.py check "$case_path" "$output.json" --metrics "$output.metrics.json"
  for suffix in json metrics.json reroutes.json
  do
    cmp "$output.$suffix" "outputs/qa-genetic/$case_name.$suffix"
  done
done
```

The syntax check passed. The published smoke control uses the release's reference solution and reports `Complete: True`, remaining deficit 0, makespan 8.00 min, distance 4.90 km and one automatic reroute.

## Integrated solver results

| Team case | Complete in both modes | Unmet target in both modes | Greedy makespan (min) | GA makespan (min) | Greedy distance (km) | GA distance (km) | Solver reroutes in both modes |
|---|---|---:|---:|---:|---:|---:|---:|
| edge_closure_detour | true | 0 | 8.00 | 8.00 | 4.90 | 4.90 | 1 |
| edge_closure_at_junction | true | 0 | 8.00 | 8.00 | 3.40 | 3.40 | 1 |
| edge_closure_during_traversal | true | 0 | 4.00 | 4.00 | 2.00 | 2.00 | 0 |
| easy_morning_s11 | true | 0 | 27.83 | 27.79 | 19.39 | 15.39 | 0 |
| medium_morning_s11 | true | 0 | 53.63 | 52.86 | 55.19 | 53.55 | 0 |
| hard_morning_s11 | true | 0 | 91.25 | 91.25 | 149.81 | 149.41 | 0 |

All 12 explicit-mode solve and check pairs passed. Each of the four default-mode reruns passed and produced the same solution, metrics and reroute files as explicit genetic mode. The table counts solver events from the separate logs. The evaluator's `reroute_count` measures automatic routing and reports zero on the successful closure solution because it receives the explicit detour. The other periods, seeds and scenarios in the shared suite were outside this QA run. [Course Methods](COURSE_METHODS.md) records the captain's full-suite comparison.

## Replay the closure in SOS

The [closure evidence](qa/closure/) contains the team solution, solver reroute log and evaluator metrics. The latest genetic run reproduced all three files byte for byte.

Open `demo-assets/vizualizator.html` from the [English QA kit](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-en).

1. Load `.local/benchmarks_v2/cases/edge_closure_detour.json` as Case and `.local/benchmarks_v2/results/example_solution.json` as Solution. The reference replay shows complete at 8.00 min with 4.90 km, zero unmet target and one automatic reroute.
2. Keep the same case and load `outputs/qa-genetic/edge_closure_detour.json` as Solution and `outputs/qa-genetic/edge_closure_detour.reroutes.json` as Reroute log. The same completion and totals appear, with one reroute from the imported log.
3. Start playback. `v0` departs `A` at minute 0. `X_D` closes at minute 1. At minute 2, `v0` reaches `X` and replaces the remaining leg `X_D` with `X_C`, `C_D`. The explicit delivery path preserves `A_X`, followed by `X_C` and `C_D`. The van reaches `D` at minute 8.
4. Safari verified the control and the byte-identical team inputs using the original SOS file handlers with a local test fixture. The test matched completion, deficit, duration, distance, reroute count, node, timestamp and the traversed edges. The team run also matched the original and replacement edge lists in the solver log.

Credit the shared benchmarks v2 evaluator and the SOS Scooter Rebalancing Visualizer from the QA kit during the live demo.

## Defense and submission

The [English defense slides](qa/Scooter_Rebalancing_Defense.pdf) give each contributor's role, explain the course methods and benchmark results, and credit the shared v2 evaluator and the SOS visualizer. Show the SOS reroute live during the defense.

Week 14 lecture slides 15–18 specify one `TeamName.PDF` submission to Moodle by **3 December 2026 at 08:50**, a source link in the PDF, and at most 10 minutes for the defense plus 5 minutes for questions. The lecture specifies GitLab and keeping the source private until the deadline. The PDF links to the team's current private GitHub repository. The captain still needs to confirm the final team filename, whether the course accepts this GitHub link or needs a GitLab mirror, and the current Moodle instructions.
