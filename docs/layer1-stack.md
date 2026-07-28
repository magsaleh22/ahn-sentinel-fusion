# Layer 1 — Locked-in Stack

| Piece | Choice |
|---|---|
| Elevation data | AHN5 point cloud (one tile), no auth needed |
| Imagery | PDOK aerial orthophoto (Actueel Ortho 8cm RGB), WMS, no auth needed |
| Pipeline | Prefect flow, staged: `fetch_ahn → fetch_pdok_imagery → align/reproject → colorize → export → validate` |
| Repo | Public GitHub, from day 1 |
| Docs | `/docs` folder, one md per topic + index README + decision log |
| ML readiness | Stages built with clean interfaces so a classify/segment stage can be inserted after `colorize` without rework |

## Confirmed API endpoints (avoid re-discovering these)

**AHN point cloud (LAZ):**
No working WFS/atom tile index was found — `service.pdok.nl/rws/ahn/atom/downloads/laz/kaartbladindex.json`
404s (that product folder doesn't exist). Instead, the AHN5 tile is manually
located via the [AHN Dataroom viewer](https://www.ahn.nl/dataroom) and pinned
as a constant (`AHN_TILE_URL` in `stages/fetch_ahn.py`), pointed at PDOK's
object storage host directly. `bbox` is accepted by `fetch_ahn()` for
interface consistency but currently unused — no automatic tile discovery.

**PDOK 8cm aerial imagery (WMS, no auth required):**
`https://service.pdok.nl/hwh/luchtfotorgb/wms/v1_0`, WMS GetMap request,
`LAYERS=Actueel_orthoHR`, `CRS=EPSG:28992`, **`FORMAT=image/jpeg`** — this
service's GetCapabilities only advertises `image/jpeg` for GetMap; requesting
`image/tiff` doesn't fail with a format error but a misleading
`LayerNotDefined` exception instead. It also caps every request at
**2500x2500px** (`MaxWidth`/`MaxHeight` in GetCapabilities), which constrains
how large the AOI can be at 8cm resolution (see below). Since plain JPEG
carries no georeferencing, `fetch_pdok_imagery()` writes a companion `.jgw`
world file alongside it.

**Target AOI (WGS84):** `(4.953081, 52.355927, 4.955270, 52.357283)` — a
150m x 150m box (1875x1875px at 8cm/px, under the WMS's 2500px cap) centered
inside the pinned AHN5 tile's RD extent (125000-126000 / 485000-486000), so
the point cloud and imagery actually cover the same ground. Kept as
`AOI_BBOX_WGS84` in `flow.py`. **If `AHN_TILE_URL` is repinned to a different
tile, this bbox must be recomputed to match, or the two fetch stages will
silently cover different areas.**

**Prefect orchestration:** requires a real, running local server —
`prefect server start` (dashboard at `http://127.0.0.1:4200`) — with
`PREFECT_API_URL` pointed at it (set via `.env` and the active Prefect
profile). Prefect's default *ephemeral* mode (no server configured) spins up
a temporary in-process API per run and has a background-service race that
spams `RuntimeError: Cannot put items in a stopped service instance.`
Running against a real server avoids it entirely.

<!-- Add notes/clarifications below as decisions get refined -->
- **2026-07-26**: Swapped the imagery source from Copernicus Sentinel-2
  (OAuth2) to PDOK's own aerial orthophoto WMS (keyless, 8cm resolution,
  better suited to a single small AOI than a Sentinel-2 scene). Copernicus
  OAuth2 credentials are kept in `.env`/`.env.example` for potential future
  use, but are not required for Layer 1.
- **2026-07-27**: Replaced automatic AHN tile discovery with a manually
  pinned tile (the WFS/atom tile index endpoint doesn't exist). Fixed the
  PDOK imagery WMS format bug (`image/jpeg`, not `image/tiff`) and its
  2500x2500px request cap by shrinking and relocating the AOI to sit inside
  the pinned tile. Switched from Prefect's ephemeral mode to a real local
  server to eliminate a background-service race.