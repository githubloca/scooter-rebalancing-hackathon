"""Execute assigned stops and react to closures as the vans move."""

from contracts import Case, SimulationResult, StopPlan
from routing import Router


def execute_plan(case: Case, stop_plan: StopPlan, router: Router) -> SimulationResult:
    """Return actual edge traversals and a separate replanning log."""
    raise NotImplementedError("Participant 4: implement execute_plan in simulation.py.")
