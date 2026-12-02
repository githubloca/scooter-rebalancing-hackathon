"""Run, verify, and demonstrate a shared-scooter solution."""

import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys


DEFAULT_BENCHMARKS = Path(".local/benchmarks_v2")


def read_json(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def write_json(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def evaluate(benchmarks, case, solution):
    evaluator = benchmarks / "benchmark.py"
    if not evaluator.is_file():
        raise ValueError(f"Missing {evaluator}. Extract benchmarks_v2.zip or pass --benchmarks.")

    run = subprocess.run(
        [sys.executable, str(evaluator), "evaluate", str(case), str(solution)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=False,
    )
    if run.returncode:
        raise ValueError(run.stderr.strip() or run.stdout.strip() or "Evaluator failed.")
    return json.loads(run.stdout)


def require_explicit_paths(solution):
    for route in solution["routes"]:
        for stop in route["stops"]:
            edge_ids = stop.get("edge_ids")
            if not isinstance(edge_ids, list) or not all(isinstance(edge, str) for edge in edge_ids):
                raise ValueError(
                    f"{route['truck_id']} -> {stop['station_id']}: expected an explicit edge_ids list."
                )


def report(metrics):
    print(f"Complete: {metrics['complete']} | Remaining deficit: {metrics['unmet_target']}")
    print(f"Makespan: {metrics['makespan_minutes']:.2f} min | Distance: {metrics['distance_km']:.2f} km")


def smoke(benchmarks):
    case = benchmarks / "cases" / "edge_closure_detour.json"
    solution = benchmarks / "results" / "example_solution.json"
    metrics = evaluate(benchmarks, case, solution)
    if not (
        metrics["complete"]
        and metrics["unmet_target"] == 0
        and math.isclose(metrics["makespan_minutes"], 8.0)
        and math.isclose(metrics["distance_km"], 4.9)
        and metrics["reroute_count"] == 1
    ):
        raise ValueError(f"Unexpected metrics for published control: {metrics}")
    print("Published control scenario passed (reference solution, automatic routing).")
    report(metrics)
    print(f"Automatic reroutes: {metrics['reroute_count']}")
    return 0


def solve(case_path, output, reroute_output, planner="genetic"):
    try:
        from dispatch import build_stop_plan
        from routing import Router
        from simulation import execute_plan
    except ModuleNotFoundError as error:
        if error.name in {"dispatch", "routing", "simulation"}:
            raise ValueError(f"Team module '{error.name}.py' is not integrated yet.") from error
        raise

    case = read_json(case_path)
    router = Router(case)
    stops = build_stop_plan(case, router)
    if planner == "genetic":
        from course_planner import simulate_with_course_planner

        result = simulate_with_course_planner(case, stops, router)
    else:
        result = execute_plan(case, stops, router)
    require_explicit_paths(result.solution)
    reroute_output = reroute_output or output.with_name(output.stem + ".reroutes.json")
    if output.resolve() == reroute_output.resolve():
        raise ValueError("Solution and reroute log need different output paths.")
    write_json(output, result.solution)
    write_json(reroute_output, {"reroutes": result.reroutes})
    print(f"Solution: {output}")
    print(f"Reroute log: {reroute_output}")
    return 0


def check(args):
    require_explicit_paths(read_json(args.solution))
    metrics = evaluate(args.benchmarks, args.case, args.solution)
    if args.metrics:
        write_json(args.metrics, metrics)
    report(metrics)
    return 0 if metrics["complete"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    smoke_parser = commands.add_parser("smoke", help="Run the published control example")
    smoke_parser.add_argument("--benchmarks", type=Path, default=DEFAULT_BENCHMARKS)

    solve_parser = commands.add_parser("solve", help="Write the team's solution and reroute log")
    solve_parser.add_argument("case", type=Path)
    solve_parser.add_argument("--output", type=Path, required=True)
    solve_parser.add_argument("--reroutes", type=Path)
    solve_parser.add_argument("--planner", choices=("genetic", "greedy"), default="genetic",
                              help="Choose the course GA or the greedy baseline")

    check_parser = commands.add_parser("check", help="Verify explicit paths with the shared evaluator")
    check_parser.add_argument("case", type=Path)
    check_parser.add_argument("solution", type=Path)
    check_parser.add_argument("--benchmarks", type=Path, default=DEFAULT_BENCHMARKS)
    check_parser.add_argument("--metrics", type=Path)

    args = parser.parse_args()
    try:
        if args.command == "smoke":
            return smoke(args.benchmarks)
        if args.command == "solve":
            return solve(args.case, args.output, args.reroutes, args.planner)
        return check(args)
    except (ValueError, KeyError, TypeError, OSError, NotImplementedError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
