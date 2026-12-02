"""Assign scooter pickups and deliveries to vans."""

from functools import cache

from contracts import Case, Stop, StopPlan
from routing import Router


def build_stop_plan(case: Case, router: Router) -> StopPlan:
    """Reserve reachable pickup-delivery pairs for initially empty vans."""
    station_nodes = {}
    surplus = {}
    deficit = {}
    for station in case["stations"]:
        station_id = station["id"]
        station_nodes[station_id] = station["node_id"]
        balance = station["available"] - station["target"]
        if balance > 0:
            surplus[station_id] = balance
        elif balance < 0:
            deficit[station_id] = -balance

    trucks = sorted(case["trucks"], key=lambda truck: truck["id"])
    plan: StopPlan = {truck["id"]: [] for truck in trucks}
    capacities = {truck["id"]: truck["capacity"] for truck in trucks}
    truck_state = {
        truck["id"]: (truck["start_node_id"], 0.0) for truck in trucks
    }
    find_path = cache(router.find)

    while surplus and deficit:
        best_trip: tuple[float, float, str, str, str] | None = None
        for truck_id, (current_node, ready_at) in truck_state.items():
            if capacities[truck_id] <= 0:
                continue
            for pickup_id in surplus:
                pickup_node = station_nodes[pickup_id]
                to_pickup = find_path(current_node, pickup_node)
                if to_pickup is None:
                    continue
                for drop_id in deficit:
                    to_drop = find_path(pickup_node, station_nodes[drop_id])
                    if to_drop is None:
                        continue
                    trip = (
                        ready_at + to_pickup.minutes + to_drop.minutes,
                        to_pickup.distance_km + to_drop.distance_km,
                        truck_id,
                        pickup_id,
                        drop_id,
                    )
                    if best_trip is None or trip < best_trip:
                        best_trip = trip

        if best_trip is None:
            break

        finish_at, _, truck_id, pickup_id, drop_id = best_trip
        quantity = min(capacities[truck_id], surplus[pickup_id], deficit[drop_id])
        plan[truck_id].extend(
            [Stop(pickup_id, pickup=quantity), Stop(drop_id, drop=quantity)]
        )
        truck_state[truck_id] = (station_nodes[drop_id], finish_at)

        surplus[pickup_id] -= quantity
        deficit[drop_id] -= quantity
        if surplus[pickup_id] == 0:
            del surplus[pickup_id]
        if deficit[drop_id] == 0:
            del deficit[drop_id]

    return plan
