# Scooter Rebalancing Hackathon

Download the [English team kits](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-en). Each ZIP contains PROMPT.md for the first session, RESUME.md for later sessions, and the role's local files and checks. See [AGENTS.md](AGENTS.md) for captain reviews and [START.md](START.md) for Python 3.10+ setup and component interfaces.

| Issue | Branch | Deliverable |
|---|---|---|
| [#1](https://github.com/githubloca/scooter-rebalancing-hackathon/issues/1) | 01-integration | Captain review, integration, CLI and evidence |
| [#2](https://github.com/githubloca/scooter-rebalancing-hackathon/issues/2) | 02-dispatch | dispatch.py |
| [#3](https://github.com/githubloca/scooter-rebalancing-hackathon/issues/3) | 03-routing | routing.py |
| [#4](https://github.com/githubloca/scooter-rebalancing-hackathon/issues/4) | 04-simulation | simulation.py |
| [#5](https://github.com/githubloca/scooter-rebalancing-hackathon/issues/5) | 05-qa-demo | QA, measurements and defense material |

Use one PR per branch into main. Include the exact tested commit, commands, output, and unresolved blockers. GitHub runs the relevant component check for dispatch, routing and simulation on PR events. The captain reviews changes and runs integrated tests before final acceptance.

Download the [shared benchmarks v2](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/download/team-workflow/benchmarks_v2.zip). Extract under .local/ for reference smoke and shared evaluation. The QA kit includes the updated SOS visualizer as a credited external tool.
