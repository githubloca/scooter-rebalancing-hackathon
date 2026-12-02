# Scooter Routing Hackathon

Python 3.10+ starter for the Innopolis Introduction to AI hackathon. The prototype assigns scooter transfers to vans, plans paths, and reroutes when roads close.

## Start here

- [Five participant packages](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-workflow) — each ZIP contains a role prompt, the common starter, and checks.
- [Team interfaces and commands](START.md)
- [Shared benchmarks v2](https://chatgpt.com/library?file_id=libfile_f6f674b0d8e88191837216b12fdd6980&account_id=personal) — unpack beneath `.local/` and run `python kickoff.py smoke`.

## Team branches

See [AGENTS.md](AGENTS.md) for branch ownership, independent checks, and PR rules.

- `02-dispatch`: `dispatch.py`
- `03-routing`: `routing.py`
- `04-simulation`: `simulation.py`
- `05-qa-demo`: [QA and demo](QA_Demo_Runbook.md)

Branch from `main`, run the checks for your role, and open a pull request into `main`. Include the command and actual result. The integrator reviews and merges.

The SOS visualizer is included in the QA package as externally provided functionality. The three algorithm modules are starter stubs.
