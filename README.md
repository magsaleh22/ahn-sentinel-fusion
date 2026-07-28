# ahn-sentinel-fusion

Layer 1 of a GeoAI fusion POC: colorize an AHN5 LiDAR point cloud tile using
PDOK 8cm aerial orthophoto imagery, built as a staged Prefect pipeline.

Full context, decisions, and rationale live in [`docs/README.md`](./docs/README.md).

## Pipeline

```
fetch_ahn -> fetch_pdok_imagery -> align -> colorize -> export -> validate
```

Each stage is a plain function in `stages/`, chained together as a Prefect
flow in `flow.py`.

## Setup

```
pip install -e .
prefect server start  # keep running in a separate terminal; dashboard at http://127.0.0.1:4200
python flow.py
```

No `.env` setup needed for Layer 1 — the PDOK/AHN sources are keyless. `.env`
is only used locally for unused-for-now Copernicus OAuth2 credentials and
Prefect server config (`PREFECT_API_URL`).

Prefect's default *ephemeral* mode (no server configured) is flaky for this
pipeline — see `docs/layer1-stack.md` — so a real local server is required.
