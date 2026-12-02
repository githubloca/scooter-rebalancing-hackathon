"""Execute assigned stops and react to closures as the vans move."""

from collections import deque
from dataclasses import dataclass, field
from heapq import heappop, heappush

from contracts import Case, SimulationResult, StopPlan
from routing import Router


_TIME_TOLERANCE = 1e-9


@dataclass
class _Van:
    node: str
    load: int
    capacity: int
    stop_index: int = 0
    remaining: deque[str] | None = None
    leg: list[str] = field(default_factory=list)
    visits: list[dict] = field(default_factory=list)


def execute_plan(case: Case, stop_plan: StopPlan, router: Router) -> SimulationResult:
    """Replay plans and return completed stops and a separate replanning log.

    A van ends its route if no open path reaches its next stop by the deadline.
    At each visit, transfer as many scooters as its plan, load and stock allow.
    """
    stations = {station["id"]: station["node_id"] for station in case["stations"]}
    stock = {station["id"]: station["available"] for station in case["stations"]}
    roads = {road["id"]: road for road in case["edges"]}
    vans = {
        truck["id"]: _Van(truck["start_node_id"], truck["initial_load"], truck["capacity"])
        for truck in case["trucks"]
    }
    period = case["period"]
    deadline = case["deadline_minutes"]
    closures = deque(sorted(case["events"], key=lambda event: event["at_minute"]))
    closed = frozenset()
    reroutes = []
    # Truck IDs break simultaneous arrival ties in the same order as the evaluator.
    arrivals = [(0.0, truck_id) for truck_id in sorted(vans)]

    while arrivals:
        minute, truck_id = heappop(arrivals)
        while closures and closures[0]["at_minute"] <= minute + _TIME_TOLERANCE:
            closed = closed.union(closures.popleft()["edge_ids"])

        van = vans[truck_id]
        stops = stop_plan.get(truck_id, [])
        while van.stop_index < len(stops):
            stop = stops[van.stop_index]
            goal = stations[stop.station_id]
            remaining = van.remaining
            blocked = closed.intersection(remaining) if remaining is not None else frozenset()

            if remaining is None or blocked:
                path = router.find(van.node, goal, closed)
                if path is None or minute + path.minutes > deadline + _TIME_TOLERANCE:
                    break
                van.remaining = deque(path.edge_ids)
                if blocked:
                    reroutes.append({
                        "at_minute": minute,
                        "truck_id": truck_id,
                        "node_id": van.node,
                        "station_id": stop.station_id,
                        "closed_edge_ids": sorted(blocked),
                        "old_edge_ids": list(remaining),
                        "new_edge_ids": list(path.edge_ids),
                    })

            if van.remaining:
                edge_id = van.remaining.popleft()
                road = roads[edge_id]
                van.leg.append(edge_id)
                van.node = road["to"]
                heappush(arrivals, (minute + road["travel_minutes"][period], truck_id))
                break

            drop = min(stop.drop, van.load)
            pickup = min(stop.pickup, stock[stop.station_id] + drop, van.capacity - van.load + drop)
            stock[stop.station_id] += drop - pickup
            van.load += pickup - drop
            van.visits.append({
                "station_id": stop.station_id,
                "pickup": pickup,
                "drop": drop,
                "edge_ids": van.leg,
            })
            van.stop_index += 1
            van.remaining = None
            van.leg = []

    routes = [{"truck_id": truck_id, "stops": van.visits} for truck_id, van in vans.items()]
    return SimulationResult({"routes": routes}, reroutes)
