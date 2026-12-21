# Kanav Jeet Singh

**Forward-deployed AI engineer at Tatras Data · LLM agents, real-time voice AI, evaluation · Delhi NCR**

I'm a Trainee Data Scientist in forward-deployed AI and client delivery at Tatras Data (since July 2026), with a B.Tech in AI & ML from Amity University (2022–2026). I build LLM agents and voice systems that plug into real applications, and I ship them with the evaluations, tests and failure handling that show what they do and what they don't.

[Portfolio](https://kanavjeet-portfolio-zeta.vercel.app) · [LinkedIn](https://www.linkedin.com/in/kanav-jeet-singh-45405817b) · [Paper (Evolutionary Intelligence, 2026)](https://doi.org/10.1007/s12065-026-01215-1) · Email: kanavjeets@gmail.com

## Start here

| Project | Problem | One result |
| --- | --- | --- |
| [Real-Time Voice AI](https://github.com/KanavjeetS/-Real-Time-Voice-AI-Dashboard-Agent-Platform) | English/Hindi outbound calling agent: Twilio Media Streams → FastAPI WebSocket → STT/LLM/TTS, with barge-in and a dialogue state machine. | Intent calibration error (ECE) 0.407 → 0.126 on held-out data. |
| [Helio Solar Ops](https://github.com/KanavjeetS/helio-solar-ops) | Inverter fault triage over 142,917 public readings from 44 inverters at 2 plants. | In 153 controlled hours with a 20% uniform power drop, the original alerts flagged none; the new read-only check flagged 143. |
| [Grounded or Not](https://github.com/KanavjeetS/Grounded-or-Not) | Fail-closed check that a support bot's answer is grounded in the written policy. | Held-out set of 87 synthetic cases: accuracy 0% → 42.5%, with 0 of 37 contradictions let through (screen mode). |
| [VNS: Vehicle Nervous System](https://github.com/KanavjeetS/VNS---Vehicle-Nervous-System) | Remaining-useful-life prediction for turbofan engines (NASA C-MAPSS), served by FastAPI in Docker. | Gradient boosting RMSE 13.51 cycles on FD001 (14.19 on FD003). |
| [AI Systems Architect](https://github.com/KanavjeetS/AI-Systems-Architect) | MCP servers, on the official Python MCP SDK, that give an agent repo inventory, dependency manifests and design-doc checks. | 127 tests, 97% coverage. |

## How I work

- **Evals gate releases.** A model or prompt change merges only after it runs against a held-out set, with calibration (ECE, Brier) and paired bootstrap where they apply, and I report the cases where it loses.
- **Fail closed.** When a verifier, classifier or call step can't decide, the system abstains or hands off to a person instead of guessing.
- **Tests and CI by default.** Typed code, coverage reported in CI, auth tests on every route that changes state, pinned actions.

## Publications and honours

- *Reinforcement Learning for Smart Warehouse Systems Using Transformer-Augmented Double Deep Q-Networks.* Evolutionary Intelligence (Springer Nature), 2026, co-author. [doi:10.1007/s12065-026-01215-1](https://doi.org/10.1007/s12065-026-01215-1) · [companion code](https://github.com/KanavjeetS/smart-warehouse-rl)
- *Multimodal Deep Learning for Stress Detection and Early Forecasting: Insights from Physiological and Behavioral Datasets.* Procedia Computer Science (Elsevier), 2026. [doi:10.1016/j.procs.2026.06.008](https://doi.org/10.1016/j.procs.2026.06.008)
- Part of the **Smart India Hackathon 2024** winning team (hardware track).
- Google DeepMind x Raspberry Pi Foundation certified AI trainer (2026).

**Stack:** Python, FastAPI, LangGraph, hybrid RAG, MCP, Twilio, PostgreSQL/pgvector, Docker, AWS, GitHub Actions, pytest, mypy, Playwright.
