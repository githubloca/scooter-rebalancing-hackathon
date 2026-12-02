"""Find a directed driving path between two road nodes."""

from collections import defaultdict
from heapq import heappop, heappush
from math import fsum, inf

from contracts import Case, PathResult


class Router:
    def __init__(self, case: Case):
        self.case = case
        period = case["period"]
        self._outgoing: dict[str, list[tuple[str, str, float, float]]] = defaultdict(list)
        for edge in case["edges"]:
            self._outgoing[edge["from"]].append(
                (
                    edge["to"],
                    edge["id"],
                    edge["travel_minutes"][period],
                    edge["distance_km"],
                )
            )

    def find(
        self, start: str, goal: str, closed_ids: frozenset[str] = frozenset()
    ) -> PathResult | None:
        """Return the fastest open path for the case period, or None."""
        if start == goal:
            return PathResult((), 0, 0)

        best_minutes = {start: 0.0}
        previous: dict[str, tuple[str, str, float]] = {}
        pending = [(0.0, start)]
        while pending:
            minutes, node = heappop(pending)
            if minutes != best_minutes[node]:
                continue
            if node == goal:
                break

            for target, edge_id, travel_minutes, distance_km in self._outgoing.get(node) or ():
                if edge_id in closed_ids:
                    continue
                arrival = minutes + travel_minutes
                if arrival < best_minutes.get(target, inf):
                    best_minutes[target] = arrival
                    previous[target] = (node, edge_id, distance_km)
                    heappush(pending, (arrival, target))
        else:
            return None

        edge_ids = []
        distances = []
        node = goal
        while node != start:
            node, edge_id, distance_km = previous[node]
            edge_ids.append(edge_id)
            distances.append(distance_km)

        return PathResult(tuple(reversed(edge_ids)), best_minutes[goal], fsum(distances))
