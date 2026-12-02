# Scooter Routing Hackathon

Python 3.10+. Team interfaces and full run commands are in [START.md](START.md). The shared starter has three module entry points ready for implementation. Published control inputs are in `fixtures/`.

## Team branches

- `02-dispatch` owns `dispatch.py`; run `python checks/check_role.py dispatch`.
- `03-routing` owns `routing.py`; run `python checks/check_role.py routing`.
- `04-simulation` owns `simulation.py`; run `python checks/check_role.py simulation`.
- `05-qa-demo` owns [QA_Demo_Runbook.md](QA_Demo_Runbook.md) and the verified demo/measurements.

Create the branch from `main`, work within your issue, and open one PR or MR into `main`. Include the actual command, result, and known gaps. The integrator reviews and merges. The component checks use small fixtures and run from the project root without the other components.

## External inputs

[Shared benchmarks v2](https://chatgpt.com/library?file_id=libfile_f6f674b0d8e88191837216b12fdd6980&account_id=personal). Extract the full archive under `.local/` for `python kickoff.py smoke` and official evaluation. The small fixture JSON files are unchanged extracts from that archive. The SOS HTML visualizer is provided in participant 5's package and is credited as external functionality.

## Participant packages

Each archive contains its role prompt, starter files, and a check.

- [Participant_01_Integration.zip](team-kits/Participant_01_Integration.zip)
- [Participant_02_Dispatch.zip](team-kits/Participant_02_Dispatch.zip)
- [Participant_03_Routing.zip](team-kits/Participant_03_Routing.zip)
- [Participant_04_Simulation.zip](team-kits/Participant_04_Simulation.zip)
- [Participant_05_QA_Demo.zip](team-kits/Participant_05_QA_Demo.zip)

[Issue templates for the four participants](issues/).
