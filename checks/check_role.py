"""Small acceptance checks that can run before the other team modules exist."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from contracts import PathResult, Stop


def fixture(name):
    return json.loads((ROOT / "fixtures" / f"{name}.json").read_text(encoding="utf-8"))


class PlanningRouter:
    def find(self, start, goal, closed_ids=frozenset()):
        return PathResult((), 0, 0) if start == goal else PathResult(("test_road",), 1, 1)


def check_dispatch():
    from dispatch import build_stop_plan

    case = fixture("edge_capacity_multiple_trips")
    capacities = {t["id"]: t["capacity"] for t in case["trucks"]}
    stations = {s["id"]: s for s in case["stations"]}
    plan = build_stop_plan(case, PlanningRouter())
    pickups, drops = Counter(), Counter()
    for truck_id, stops in plan.items():
        cargo = 0
        for stop in stops:
            assert stop.station_id in stations, stop
            assert 0 <= stop.drop <= cargo, stop
            assert stop.pickup >= 0, stop
            cargo += stop.pickup - stop.drop
            assert 0 <= cargo <= capacities[truck_id], (truck_id, cargo)
            pickups[stop.station_id] += stop.pickup
            drops[stop.station_id] += stop.drop
        assert cargo == 0, truck_id
    for sid, station in stations.items():
        delta = station["available"] - station["target"]
        assert pickups[sid] == max(0, delta), (sid, pickups[sid], delta)
        assert drops[sid] == max(0, -delta), (sid, drops[sid], delta)
    assert sum(bool(stop.pickup) for stops in plan.values() for stop in stops) >= 2
    print("Dispatch passed: every deficit is served with multiple pickups and legal loads.")


def check_routing():
    from routing import Router

    router = Router(fixture("edge_closure_detour"))
    direct = router.find("X", "D")
    assert direct is not None and direct.edge_ids == ("X_D",), direct
    assert math.isclose(direct.minutes, 2) and math.isclose(direct.distance_km, 1), direct
    detour = router.find("X", "D", frozenset({"X_D"}))
    assert detour is not None and detour.edge_ids == ("X_C", "C_D"), detour
    assert math.isclose(detour.minutes, 6) and math.isclose(detour.distance_km, 2.4), detour
    assert router.find("X", "X") == PathResult((), 0, 0)
    assert router.find("X", "D", frozenset({"X_A", "X_C", "X_D"})) is None
    print("Routing passed: direct path 2 min; detour 6 min; same-node and no-path handled.")


class ClosureFixtureRouter:
    """Known paths for the tiny fixture, independent of routing.py."""

    def find(self, start, goal, closed_ids=frozenset()):
        if start == goal:
            return PathResult((), 0, 0)
        if goal != "D":
            return None
        paths = {
            "A": (PathResult(("A_X", "X_D"), 4, 2), PathResult(("A_X", "X_C", "C_D"), 8, 3.4)),
            "X": (PathResult(("X_D",), 2, 1), PathResult(("X_C", "C_D"), 6, 2.4)),
            "B": (PathResult(("B_D",), 3, 1.5),),
            "C": (PathResult(("C_D",), 3, 1.2),),
        }
        return next(
            (path for path in paths.get(start, ()) if closed_ids.isdisjoint(path.edge_ids)),
            None,
        )


def check_simulation():
    from simulation import execute_plan

    case = fixture("edge_closure_detour")
    plan = {
        "v0": [Stop("a", pickup=6), Stop("d", drop=6)],
        "v1": [Stop("b", pickup=6), Stop("d", drop=6)],
    }
    result = execute_plan(case, plan, ClosureFixtureRouter())
    assert set(result.solution) == {"routes"}
    routes = {r["truck_id"]: r["stops"] for r in result.solution["routes"]}
    assert routes["v0"][0]["edge_ids"] == []
    assert routes["v0"][1]["edge_ids"] == ["A_X", "X_C", "C_D"]
    assert routes["v1"][1]["edge_ids"] == ["B_D"]
    assert len(result.reroutes) == 1, result.reroutes
    event = result.reroutes[0]
    assert event["truck_id"] == "v0" and event["node_id"] == "X"
    assert math.isclose(event["at_minute"], 2)
    assert event["old_edge_ids"] == ["X_D"]
    assert event["new_edge_ids"] == ["X_C", "C_D"]
    print("Simulation passed: v0 rerouted at minute 2 and explicit paths contain the full legs.")


def main():
    checks = {"dispatch": check_dispatch, "routing": check_routing, "simulation": check_simulation}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=checks)
    args = parser.parse_args()
    checks[args.role]()


if __name__ == "__main__":
    main()
