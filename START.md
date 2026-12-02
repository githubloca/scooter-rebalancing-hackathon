# Project setup and component contracts

The solver reads a shared benchmarks_v2 case, assigns scooter moves to vans, routes them over the road network and reroutes around closures. It writes the actual routes, a separate reroute log and common evaluator results. Use the updated SOS visualizer with its **Reroute log** input for the demo.

## Run the workflow

Use Python 3.10 or newer. Download the [shared benchmark suite](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/download/team-workflow/benchmarks_v2.zip) and extract it so that the evaluator is at .local/benchmarks_v2/benchmark.py. Run these commands from the repository root.

~~~powershell
python kickoff.py smoke
python kickoff.py solve .local/benchmarks_v2/cases/edge_closure_detour.json --output outputs/closure.json
python kickoff.py check .local/benchmarks_v2/cases/edge_closure_detour.json outputs/closure.json --metrics outputs/closure.metrics.json
~~~

Smoke checks the published reference answer: Complete: True, zero unmet target, 8.00 min, 4.90 km, one reroute. Team results come from the team's solve and check commands after integration. Open the SOS HTML and load the same Case JSON, then closure.json and closure.reroutes.json. Verify that the reported reroute was performed by the team solver.

## Shared Python interface

contracts.py defines Case (the input JSON dictionary), Stop, StopPlan, PathResult and SimulationResult. Stops refer to station IDs; route searches use the stations' node_id values.

~~~python
# routing.py
class Router:
    def __init__(self, case: Case): ...

    def find(self, start: str, goal: str,
             closed_ids: frozenset[str] = frozenset()) -> PathResult | None: ...

# dispatch.py
def build_stop_plan(case: Case, router: Router) -> StopPlan: ...

# simulation.py
def execute_plan(case: Case, stop_plan: StopPlan, router: Router) -> SimulationResult: ...
~~~

- **Routing.** Use directed edges weighted by travel_minutes for case["period"]. When start equals goal, return an empty route with zero time and distance. Return None when unreachable. Exclude closed_ids supplied by the caller. Compute distance from the traversed edges.
- **Dispatch.** A StopPlan maps a van to ordered stops, for example {"v0": [Stop("a", pickup=6), Stop("d", drop=6)]}. Reserve shared surplus and deficit across vans. Split loads into trips as needed. Dispatch uses route estimates; simulation accounts for closure times.
- **Simulation.** Vans run in parallel. A closure at or before entry blocks that edge. A van already on the edge can finish it and recalculate the remaining path at the next node. Drop before pickup. If unreachable, over capacity, or over deadline, report a useful error with the van or station ID. The shared evaluator verifies visits, target inventories and empty vans.
- **Solution.** SimulationResult.solution contains routes with truck_id and stops. Each stop contains station_id, pickup, drop and edge_ids in actual traversal order from the prior stop or starting node. Include the roads already traveled before a reroute and the detour roads. Use [] for a stop already at the current node.
- **Reroutes.** SimulationResult.reroutes contains at_minute, truck_id, node_id, station_id, closed_edge_ids, old_edge_ids and new_edge_ids for real route changes. Old and new paths describe the remaining leg from the reroute node. kickoff.py writes this separately as {"reroutes": [...]}.
