# Scooter rebalancing hackathon

Use Python 3.10+ and the standard library. Use the private team repository and the shared benchmark suite. Write code comments, documentation, issues, PR descriptions and review responses in English. Start with the [English role kit](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-en) and the interfaces in [START.md](START.md).

| Role | Branch | Deliverable | Acceptance check |
|---|---|---|---|
| 1. Captain and integration | 01-integration | Common CLI, integration and submission evidence | python kickoff.py smoke, then team solve and check |
| 2. Dispatch | 02-dispatch | dispatch.py | python checks/check_role.py dispatch |
| 3. Routing | 03-routing | routing.py | python checks/check_role.py routing |
| 4. Simulation | 04-simulation | simulation.py | python checks/check_role.py simulation |
| 5. QA and demo | 05-qa-demo | QA runbook, benchmark evidence and defense material | Validate team output and replay Case + Solution in SOS |

## Working sessions

Read the assigned issue, inspect the local branch and fetch the latest references. Keep uncommitted work. Read the newest captain review on the existing PR and address the oldest unresolved acceptance item. Keep changes in the assigned files. Coordinate changes to contracts.py and START.md with the captain.

Run the role check, record actual commands and output, push the role branch and open one PR to main. Push revisions to that same PR. Put the verified head SHA, case name, result and current blocker in the PR. The GitHub check responds to PR events. For a later ChatGPT session, attach RESUME.md and open the existing branch and PR. A teammate without GitHub tools can return their patch and test output for their repository collaborator to apply.

## Captain review

Review the current head SHA, scoped files, interfaces, benchmark evidence and relevant automatic checks. Give the author actionable English feedback and a retest command. Verify the integrated solver on easy, medium and hard cases and on edge_closure_detour. For the closure case, require a reroute with explicit edge_ids and complete: true. Run the common solve/check flow before accepting final results. Distinguish reference smoke results from team metrics. Record actual makespan_minutes, distance_km, completion and reroutes, and credit the SOS visualizer. Follow the lecture and Moodle submission requirements. Only the captain integrates into main after review.
