"""Assign scooter pickups and deliveries to vans."""

from contracts import Case, StopPlan
from routing import Router


def build_stop_plan(case: Case, router: Router) -> StopPlan:
    """Return ordered station stops per van. See START.md for the contract."""
    raise NotImplementedError("Participant 2: implement build_stop_plan in dispatch.py.")
