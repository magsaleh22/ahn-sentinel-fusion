# Tools & Tech Stack Tracker

Extensible — add a row whenever a new layer needs a new piece of infrastructure. `Decided?` separates "we've chosen" from "still open."

| Category | Tool/Choice | Decided? | Notes |
|---|---|---|---|
| API requests | `requests` / `httpx` (Python) | Not decided | Standard for both AHN and Copernicus calls |
| API auth | OAuth2 client credentials | Decided | Copernicus Data Space token flow |
| Orchestration | Prefect | Decided | Layer 1 pipeline stages |
| Env/secrets | `.env` + `python-dotenv`, `.gitignore` | Decided | Never commit the Copernicus client secret |
| Dependency mgmt | uv or plain venv+pip | Not decided | uv is faster, worth trying since low-risk |
| CI/CD | GitHub Actions | Not decided | Even a basic "does it still run" check adds CV weight |
| Linting/formatting | ruff | Not decided | Fast, does both lint + format |
| Pre-commit hooks | pre-commit framework | Not decided | Auto-run ruff/tests before each commit |
| Containerization | Docker | Not decided | Not needed for Layer 1 locally; consider once pipeline is stable, for portability/CV |
| Task runner | Make or just Prefect CLI | Not decided | May be redundant with Prefect — decide once flow exists |
| MLOps / ML tracking | MLflow (or none yet) | Not decided | Only relevant once an ML stage is actually injected — don't set up prematurely |
| Point cloud I/O | laspy / PDAL | Not decided | For reading AHN LAZ files |
| Geospatial ops | rasterio, pyproj | Not decided | Reprojection/alignment between LiDAR and Sentinel-2 |
| GitHub CLI (`gh`) | — | Not decided | Nice-to-learn later; using web interface for repo creation now to avoid Day 1 friction |

<!-- Add notes/clarifications below each row as tools get chosen -->
