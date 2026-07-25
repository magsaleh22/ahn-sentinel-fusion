# ahn-sentinel-fusion

Layer 1 of a GeoAI fusion POC: colorize an AHN5 LiDAR point cloud tile using
Copernicus Sentinel-2 imagery, built as a staged Prefect pipeline.

Full context, decisions, and rationale live in [`docs/README.md`](./docs/README.md).

## Pipeline

```
fetch_ahn -> fetch_sentinel -> align -> colorize -> export -> validate
```

Each stage is a plain function in `stages/`, chained together as a Prefect
flow in `flow.py`.

## Setup

```
pip install -e .
cp .env.example .env  # fill in Copernicus OAuth2 credentials
```
