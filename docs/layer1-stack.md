# Layer 1 — Locked-in Stack

| Piece | Choice |
|---|---|
| Elevation data | AHN5 point cloud (one tile), no auth needed |
| Imagery | Copernicus Sentinel-2, OAuth2 API key (free registration) |
| Pipeline | Prefect flow, staged: `fetch_ahn → fetch_sentinel → align/reproject → colorize → export → validate` |
| Repo | Public GitHub, from day 1 |
| Docs | `/docs` folder, one md per topic + index README + decision log |
| ML readiness | Stages built with clean interfaces so a classify/segment stage can be inserted after `colorize` without rework |

<!-- Add notes/clarifications below as decisions get refined -->
