"""Improve each van's trip order with the course permutation GA."""

from functools import cache
from math import inf
from random import Random

from contracts import Case, SimulationResult, StopPlan
from routing import Router
from simulation import execute_plan


def partially_mapped_crossover(first, second, start, end):
    """Copy a segment and resolve duplicate genes using its mappings."""
    segment = first[start:end]
    mapping = dict(zip(segment, second[start:end]))
    child = list(second)
    child[start:end] = segment
    for index in range(len(child)):
        if start <= index < end:
            continue
        gene = child[index]
        while gene in mapping:
            gene = mapping[gene]
        child[index] = gene
    return tuple(child)


def evolve_order(size, score, rng):
    """Preserve the best order and breed from tournament winners."""
    original = tuple(range(size))
    population = [original]
    population.extend(tuple(rng.sample(original, size)) for _ in range(11))

    def select():
        return min(rng.sample(population, 3), key=score)

    for _ in range(18):
        next_generation = [min(population, key=score)]
        while len(next_generation) < len(population):
            start, last = sorted(rng.sample(range(size), 2))
            child = partially_mapped_crossover(select(), select(), start, last + 1)
            if rng.random() < 0.25:
                left, right = rng.sample(range(size), 2)
                child = list(child)
                child[left], child[right] = child[right], child[left]
                child = tuple(child)
            next_generation.append(child)
        population = next_generation
    return min(population, key=score)


def optimize_trip_order(case: Case, plan: StopPlan, router: Router) -> StopPlan:
    """Keep pickup/drop pairs and van assignments intact while reordering."""
    station_nodes = {station["id"]: station["node_id"] for station in case["stations"]}
    start_nodes = {truck["id"]: truck["start_node_id"] for truck in case["trucks"]}
    find_path = cache(router.find)
    rng = Random(23)
    improved = {}

    for truck_id, stops in plan.items():
        if len(stops) <= 2:
            improved[truck_id] = stops
            continue

        trips = list(zip(stops[::2], stops[1::2]))

        @cache
        def score(order):
            node = start_nodes[truck_id]
            minutes = distance = 0.0
            for trip_id in order:
                for stop in trips[trip_id]:
                    target = station_nodes[stop.station_id]
                    path = find_path(node, target)
                    if path is None:
                        return inf, inf, inf
                    minutes += path.minutes
                    distance += path.distance_km
                    node = target
            return max(0.0, minutes - case["deadline_minutes"]), distance, minutes

        order = evolve_order(len(trips), score, rng)
        improved[truck_id] = [stop for trip_id in order for stop in trips[trip_id]]
    return improved


def replay_score(case: Case, result: SimulationResult, plan: StopPlan):
    """Rank replays by goal satisfaction, then by distance and makespan."""
    inventory = {s["id"]: s["available"] for s in case["stations"]}
    loads = {truck["id"]: truck["initial_load"] for truck in case["trucks"]}
    roads = {road["id"]: road for road in case["edges"]}
    missing = sum(map(len, plan.values()))
    distance = makespan = 0.0
    for route in result.solution["routes"]:
        truck_id = route["truck_id"]
        minutes = 0.0
        for stop in route["stops"]:
            transfer = stop["pickup"] - stop["drop"]
            inventory[stop["station_id"]] -= transfer
            loads[truck_id] += transfer
            missing -= 1
            for edge_id in stop["edge_ids"]:
                road = roads[edge_id]
                minutes += road["travel_minutes"][case["period"]]
                distance += road["distance_km"]
        makespan = max(makespan, minutes)
    imbalance = sum(abs(s["target"] - inventory[s["id"]]) for s in case["stations"])
    return imbalance, missing, sum(loads.values()), round(distance, 9), round(makespan, 9)


def simulate_with_course_planner(case: Case, plan: StopPlan, router: Router) -> SimulationResult:
    """Keep the baseline when the evolved order does not improve its replay."""
    baseline = execute_plan(case, plan, router)
    improved_plan = optimize_trip_order(case, plan, router)
    if improved_plan == plan:
        return baseline
    candidate = execute_plan(case, improved_plan, router)
    if replay_score(case, candidate, plan) < replay_score(case, baseline, plan):
        return candidate
    return baseline
