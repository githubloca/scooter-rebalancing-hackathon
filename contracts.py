"""Data exchanged by the dispatch, routing, and simulation modules."""

from dataclasses import dataclass
from typing import Any


Case = dict[str, Any]


@dataclass(frozen=True)
class Stop:
    station_id: str
    pickup: int = 0
    drop: int = 0


StopPlan = dict[str, list[Stop]]


@dataclass(frozen=True)
class PathResult:
    edge_ids: tuple[str, ...]
    minutes: float
    distance_km: float


@dataclass(frozen=True)
class SimulationResult:
    solution: dict[str, Any]
    reroutes: list[dict[str, Any]]
