# ahn-sentinel-fusion

## Purpose
Layer 1 of a GeoAI fusion POC: colorize an AHN5 LiDAR point cloud tile using
PDOK 8cm aerial orthophoto imagery. Built as a full end-to-end mini pipeline,
not a throwaway script — this is portfolio/CV work, not a scratchpad.

Full context, decisions, and rationale: see `docs/README.md` and the files it
links to. Read those before making architectural changes.

## Standing conventions
- **Pipeline structure**: staged Prefect flow —
  `fetch_ahn → fetch_pdok_imagery → align/reproject → colorize → export → validate`.
  Keep stages as clean, separable functions/tasks. An ML stage (classify/segment)
  will be inserted after `colorize` in a later layer — don't couple stages in a
  way that would block that.
- **Secrets**: Copernicus OAuth2 client ID/secret live in `.env` only, never
  hardcoded, never committed. `.env` is gitignored. Not currently used by any
  Layer 1 stage (imagery comes from keyless PDOK WMS) — kept configured for possible
  future use.
- **Docs**: this project keeps documentation in `docs/`, one focused file per
  topic, indexed from `docs/README.md`. When you finish a task or make a
  decision, update the relevant doc file — don't leave undocumented decisions
  in chat/commit history only. Do not duplicate the same fact across multiple
  doc files; each fact lives in exactly one place.
- **Repo**: public GitHub repo. Nothing employer-related or confidential goes
  in this repo — only open government/public data (AHN, PDOK, Copernicus) and code.
- **Dependency management**: not yet decided — check `docs/tools-tech-tracker.md`
  before assuming a tool.

## When starting a session
1. Read `docs/README.md` for current status and links.
2. Check `docs/tools-tech-tracker.md` for what's already decided vs. still open
   before introducing new tooling.
3. If you learn or use a new agentic-coding concept (skills, hooks, MCP,
   worktrees, etc.), note it in `docs/agentic-coding-tracker.md`.

## End-of-session checklist
Before ending a session, confirm:
- [ ] Any decision made this session is written into the relevant docs/ file
- [ ] CLAUDE.md itself updated if a new standing convention was introduced
- [ ] scaffold.md updated if project structure changed