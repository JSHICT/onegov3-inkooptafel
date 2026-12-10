# SOVRA · Team JSHICT / SOVRA

Challenge 2, "Van beleid naar inkooptafel", OneGov Hackathon #3 (9–10 December 2026).

What it does, how to run it, where the rules live and where a language model is used: see the
[root README](../../README.md).

## What is in this folder

| Folder | What |
|---|---|
| [`regels/`](regels/) | All decisions: questions and flags, conditions per requirement, the level table, one extra legal requirement, and the settings and prompts for the three model calls (writing out the description, suggested answers, explanation). Start with [`regels/LEESMIJ.md`](regels/LEESMIJ.md) |
| [`motor/`](motor/) | The engine that reads the rules: `python -m motor <case.yaml> [--json]` or `--alle`. The optional GreenPT calls, each only after a click: `motor/uitschrijven.py` (write a few typed words out as a description, no new facts), `motor/voorstel/` (suggested answers, counted only after the buyer accepts them), `motor/uitleg/` (the explanation) |
| [`app/`](app/) | The local web screen and its server: `python app/server.py`. See [`app/LEESMIJ.md`](app/LEESMIJ.md) |
| [`cases/`](cases/) | Eight worked purchases as input files |
| [`uitkomsten/`](uitkomsten/) | Their outcomes as Markdown and JSON, with a summary: [`uitkomsten/LEESMIJ.md`](uitkomsten/LEESMIJ.md) |
| [`tests/`](tests/) | The tests: `python -m pytest tests` |
| [`logboek/`](logboek/) | Log of the model calls (local only); `VOORBEELD.jsonl` shows the format |

Run everything from this folder (`submissions/JSHICT`).
