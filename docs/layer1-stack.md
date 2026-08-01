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

**`align` stage — no reprojection, no cropping:** since both fetch stages
already produce RD/EPSG:28992 data, `align()` doesn't transform anything. It
only verifies the point cloud and raster share a CRS and spatially overlap
(raising a clear error if not — see the AOI/tile mismatch note above), then
passes both paths through unchanged. The full AHN tile (24.4M points) is kept
intact rather than cropped to the raster's much smaller footprint, so the
point cloud's spatial coverage stays visible/inspectable as more imagery gets
fetched later. `colorize` (next stage) is responsible for testing each
point's overlap with the raster individually and only coloring the ones that
fall inside it. Since `rasterio`/GDAL's JPEG driver doesn't reliably
auto-load a `.prj` sidecar for CRS (unlike some other raster drivers),
`align()` falls back to reading `fetch_pdok_imagery()`'s `.prj` file itself
via `pyproj` when `rasterio` reports no CRS.

**TODO / pay attention to — known limitation of the overlap check:** it only tests "do these two boxes
touch at all," not containment. A shifted/partial overlap (e.g. a future
coordinate bug placing the raster half outside the tile) would still pass.
The stronger, actually-correct invariant for Layer 1 is that the raster's
bbox should be *fully contained within* the point cloud's bbox, since the AOI
is deliberately sized/placed to sit entirely inside the pinned tile — this
just isn't implemented yet. Note this containment assumption only holds
because Layer 1 pins one AOI inside one tile; if a future layer's AOI is
allowed to straddle multiple tiles, "fully contained" would need loosening
back to an overlap-fraction threshold instead.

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
- **2026-07-30**: Implemented `align` as a CRS/overlap validation gate only
  (no crop, no reprojection) — see above. Added a `.prj` sidecar write to
  `fetch_pdok_imagery()` so the raster's CRS is actually resolvable, since
  `rasterio` doesn't pick it up automatically for this raster driver.
- **2026-08-01**: Implemented `colorize` and `export`.
  - `colorize`: colors every point whose (X, Y) falls inside the raster's
    footprint by inverting the raster's affine transform (vectorized with
    `numpy` over all 24.4M points at once — a per-point Python loop would be
    far too slow); everything outside the footprint gets `(0, 0, 0)`. LAS
    RGB fields are 16-bit, the JPEG source is 8-bit, so each channel is
    scaled `*257` (maps 0->0 and 255->65535 exactly). The source point cloud
    is LAS point format 6 (no color fields at all), so the output is
    upgraded to format 7 via `laspy.convert()`.
  - **COPC write limitation:** the source file is COPC (LAZ + an octree
    spatial-index VLR/EVLR for streaming reads). `laspy` (2.7.0) can *read*
    COPC's hierarchy but its `CopcInfoVlr.record_data_bytes()` hardcodes
    `raise NotImplementedError("Writing COPC is not supported")` — writing
    COPC was never implemented, not a bug on our end. `colorize` strips the
    `user_id == "copc"` VLR/EVLR before writing and produces a plain
    (non-COPC) LAZ instead. Investigated `copclib` (PyPI, lightweight,
    no PDAL/GDAL dependency chain) as a non-PDAL way to actually author
    COPC — its `FileWriter.AddNode()` API requires the caller to have
    already partitioned points into an octree (`VoxelKey`-addressed nodes
    across resolution levels), which is real spatial-indexing engineering,
    not a format-conversion call. Deferred; plain LAZ is fine for now. If
    genuine COPC output is wanted later, `copclib` is the concrete non-PDAL
    path — building the octree logic would be its own scoped piece of work.
  - `export`: no format conversion — `colorize` already writes a complete,
    standalone LAZ. `export` just copies it to its final name, mirroring the
    AHN tile's own naming (`AHN5_C_125000_485000_RGB.laz`, derived from
    `fetch_ahn.py`'s `AHN_TILE_URL` in `flow.py`) rather than a generic name.

**TODO / pay attention to — repo name no longer matches what it does:** the
repo, `pyproject.toml`'s `name`, and both `README.md`/`CLAUDE.md` titles are
all `ahn-sentinel-fusion`, but Sentinel-2 was dropped for PDOK aerial imagery
back on 2026-07-26 (see the decision log above) — this is portfolio/CV work,
so a misleading name is a real (if small) issue once it's actually being
shown to people. Deferred for now since renaming mid-flight (GitHub repo
name, `pyproject.toml`, local git remote) is churn better done once, after
Layer 1 (or the project) is in a more finished/shareable state — and future
layers could still change the imagery story again. `docs/README.md` already
sidesteps the issue by calling this "GeoAI Fusion POC" rather than repeating
the Sentinel name; that's the natural candidate if/when it's renamed.