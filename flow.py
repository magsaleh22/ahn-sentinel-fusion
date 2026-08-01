"""Prefect flow chaining the Layer 1 pipeline stages end to end."""

from pathlib import Path

from prefect import flow, task

from stages.align import align
from stages.colorize import colorize
from stages.export import export
from stages.fetch_ahn import AHN_TILE_URL, fetch_ahn
from stages.fetch_pdok_imagery import fetch_pdok_imagery
from stages.validate import validate

fetch_ahn_task = task(fetch_ahn, name="fetch_ahn")
fetch_pdok_imagery_task = task(fetch_pdok_imagery, name="fetch_pdok_imagery")
align_task = task(align, name="align")
colorize_task = task(colorize, name="colorize")
export_task = task(export, name="export")
validate_task = task(validate, name="validate")

# ~150m x 150m centered inside the pinned AHN5 tile (AHN5_C_125000_485000, see
# stages/fetch_ahn.py:AHN_TILE_URL — RD 125000-126000 / 485000-486000) — fixed
# Layer 1 AOI, kept consistent across all stages. Sized to stay within the PDOK
# imagery WMS's 2500x2500px limit at 8cm resolution (1875x1875px here).
AOI_BBOX_WGS84 = (4.953081, 52.355927, 4.955270, 52.357283)

# Final export filename mirrors the AHN tile's own naming, e.g.
# "AHN5_C_125000_485000_RGB.laz", so it's identifiable against its source tile.
_AHN_TILE_STEM = Path(AHN_TILE_URL).name.removesuffix(".COPC.LAZ")


@flow(name="ahn-sentinel-fusion")
def fusion_flow(
    bbox: tuple[float, float, float, float],
    output_dir: Path,
) -> bool:
    """Run the full fetch -> align -> colorize -> export -> validate pipeline.

    Args:
        bbox: Bounding box (min_lon, min_lat, max_lon, max_lat) in WGS84, used
            to locate both the AHN tile and the PDOK aerial imagery.
        output_dir: Directory to write intermediate and final outputs into.

    Returns:
        True if the exported output passes validation, False otherwise.
    """

    point_cloud_path = fetch_ahn_task(bbox, output_dir)
    raster_path = fetch_pdok_imagery_task(bbox, output_dir)
    aligned_point_cloud_path, aligned_raster_path = align_task(
        point_cloud_path, raster_path, output_dir
    )
    colorized_path = colorize_task(
        aligned_point_cloud_path, aligned_raster_path, output_dir / "colorized.laz"
    )
    exported_path = export_task(colorized_path, output_dir / f"{_AHN_TILE_STEM}_RGB.laz")
    return validate_task(exported_path)


if __name__ == "__main__":
    fusion_flow(bbox=AOI_BBOX_WGS84, output_dir=Path("data"))
