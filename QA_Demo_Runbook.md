# QA, benchmark measurements and defense

1. Open the updated SOS visualizer from the QA kit. Load fixtures/edge_closure_detour.json as Case and fixtures/reference_solution.json as Solution. The published reference finishes in 8 min and 4.90 km with zero unmet target. X_D closes at minute 1. The first van reroutes at minute 2 from X.
2. After integration, run the team's solver and shared evaluator on the closure case and the team's easy, medium and hard scenarios. Load the team's Case, Solution and Reroute log into SOS. Match the reroute time, position and edge sequences to the simulator output and check that the actual traveled path is preserved.
3. Record only observed output. For an incomplete case, record the remaining deficit or error. Preserve evidence and commands for the defense.

| Team case | Complete | Unmet target | Makespan (min) | Total distance (km) | Reroutes | Command or result file |
|---|---|---|---|---|---|---|
| edge_closure_detour | | | | | | |
| easy_morning_s11 | | | | | | |
| Medium case (add ID) | | | | | | |
| Hard case (add ID) | | | | | | |

Cover the problem, team contributions, algorithms, measured results, strengths and limitations, future improvements and source link. Credit the shared benchmark and the SOS visualizer. In the demo, show the route before closure, the reroute event and the new route. Confirm the submission format and time against the lecture and Moodle. Keep the repository private through the deadline and follow the course instruction for visibility after the deadline.
