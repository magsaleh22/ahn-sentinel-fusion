# GeoAI Fusion POC — Docs Index

Quick overview, with detail living in each linked file — this file should stay short.

## What this is
Layer 1: colorize an AHN5 point cloud tile using PDOK aerial orthophoto imagery, built as a full mini end-to-end pipeline (not a throwaway script), with clean stage interfaces so an ML step can be added later.

## Contents
- [`layer1-stack.md`](./layer1-stack.md) — the locked-in tech choices for Layer 1
- [`scaffold.md`](./scaffold.md) — Layer 1 project scaffolding decision (flat layout, no `src/`)
- [`agentic-coding-tracker.md`](./agentic-coding-tracker.md) — Claude Code / agentic concepts to learn, with references and status
- [`tools-tech-tracker.md`](./tools-tech-tracker.md) — infrastructure/tooling decisions (CI/CD, linting, Docker, MLOps, etc.), most still open

## Position check (update after each layer ships)
- **AI proficiency:** Practitioner → Proficient (transitioning)
- **Autonomy & practice:** Mixed — Assisted execution when reviewing, Bounded delegation when handing off mechanical fixes
- **Knowledge externalization:** Fragmented → Curated (transitioning, via this doc structure)
