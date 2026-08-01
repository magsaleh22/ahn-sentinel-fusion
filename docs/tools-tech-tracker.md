# Tools & Tech Stack Tracker

Extensible — add a row whenever a new layer needs a new piece of infrastructure. `Decided?` separates "we've chosen" from "still open."

| Category | Tool/Choice | Decided? | Notes |
|---|---|---|---|
| API requests | `requests` (Python) | Decided | Used for both the AHN tile download and the PDOK WMS GetMap request |
| API auth | OAuth2 client credentials | Decided, unused for now | Copernicus Data Space token flow — kept configured for possible future use; Layer 1 imagery (PDOK WMS) needs no auth |
| Orchestration | Prefect | Decided | Layer 1 pipeline stages; requires a real `prefect server start` + `PREFECT_API_URL` — default ephemeral mode has a background-service race, see `docs/layer1-stack.md` |
| Env/secrets | `.env` + `python-dotenv`, `.gitignore` | Decided | Never commit the Copernicus client secret |
| Coordinate conversion | `pyproj` | Decided | WGS84 (AOI input) <-> RD/EPSG:28992 (PDOK services) |
| Dependency mgmt | plain venv+pip | Decided | `.venv` + `pip install -e .`; kept simple over uv |
| CI/CD | GitHub Actions | Not decided | Even a basic "does it still run" check adds CV weight |
| Linting/formatting | ruff | Not decided | Fast, does both lint + format |
| Pre-commit hooks | pre-commit framework | Not decided | Auto-run ruff/tests before each commit |
| Containerization | Docker | Not decided | Not needed for Layer 1 locally; consider once pipeline is stable, for portability/CV |
| Task runner | Make or just Prefect CLI | Not decided | May be redundant with Prefect — decide once flow exists |
| MLOps / ML tracking | MLflow (or none yet) | Not decided | Only relevant once an ML stage is actually injected — don't set up prematurely |
| Point cloud I/O | `laspy` (+ `lazrs` for LAZ) | Decided | Reading and writing LAZ files; chosen over PDAL — pure-Python/pip install, no native PDAL/GDAL system dependency. Can't author valid COPC output though (read-only for that part) — see `docs/layer1-stack.md` |
| Geospatial ops | `rasterio` | Decided | Reading the PDOK JPEG+world-file raster (CRS, bounds, pixel sampling) |
| GitHub CLI (`gh`) | — | Not decided | Nice-to-learn later; using web interface for repo creation now to avoid Day 1 friction |

<!-- Add notes/clarifications below each row as tools get chosen -->
