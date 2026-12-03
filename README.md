# Navigation Agent

Navigation Agent is a browser-navigation assistant built around:

- A persistent Playwright Chromium profile.
- A swappable Ollama model client.
- Structured Pydantic actions.
- Trace-based skill recording and replay.
- Allowlist and confirmation-based action safety.

## Directory Overview

- `main.py`: CLI entry point.
- `config.py`: runtime paths and safety configuration.
- `browser/`: Chromium lifecycle and browser-state observation.
- `agent/`: model integration, prompt building, and response schemas.
- `execution/`: action execution, safety, and verification.
- `memory/`: semantic traces and short prompt history.
- `skills/`: skill models, persistence, recording, replay, composition, and improvement.
- `data/`: stored skills, skill history, and persistent browser state.
- `logs/`: timestamped run artifacts.

## Data Files

Skill JSON files belong in `data/skills/`. Prior versions are retained in
`data/skills_history/`. Browser cookies and login state belong in
`data/browser_profile/`.
