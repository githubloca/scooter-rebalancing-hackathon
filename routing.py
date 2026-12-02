"""Find a directed driving path between two road nodes."""

from contracts import Case, PathResult


class Router:
    def __init__(self, case: Case):
        self.case = case

    def find(
        self, start: str, goal: str, closed_ids: frozenset[str] = frozenset()
    ) -> PathResult | None:
        """Return the fastest open path for the case period, or None."""
        raise NotImplementedError("Participant 3: implement Router.find in routing.py.")
