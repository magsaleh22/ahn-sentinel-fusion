"""Prefect flow chaining the Layer 1 pipeline stages end to end."""

from pathlib import Path

from prefect import flow, task

from stages.align import align
from stages.colorize import colorize
from stages.export import export
from stages.fetch_ahn import fetch_ahn
from stages.fetch_sentinel import fetch_sentinel
from stages.validate import validate

fetch_ahn_task = task(fetch_ahn, name="fetch_ahn")
fetch_sentinel_task = task(fetch_sentinel, name="fetch_sentinel")
align_task = task(align, name="align")
colorize_task = task(colorize, name="colorize")
export_task = task(export, name="export")
validate_task = task(validate, name="validate")


@flow(name="ahn-sentinel-fusion")
def fusion_flow(
    tile_id: str,
    bbox: tuple[float, float, float, float],
    output_dir: Path,
) -> bool:
    """Run the full fetch -> align -> colorize -> export -> validate pipeline.

    Args:
        tile_id: Identifier of the AHN5 tile to fetch.
        bbox: Bounding box (min_x, min_y, max_x, max_y) for the Sentinel-2 imagery.
        output_dir: Directory to write intermediate and final outputs into.

    Returns:
        True if the exported output passes validation, False otherwise.
    """
    point_cloud_path = fetch_ahn_task(tile_id, output_dir)
    raster_path = fetch_sentinel_task(bbox, output_dir)
    aligned_point_cloud_path, aligned_raster_path = align_task(
        point_cloud_path, raster_path, output_dir
    )
    colorized_path = colorize_task(
        aligned_point_cloud_path, aligned_raster_path, output_dir / "colorized.laz"
    )
    exported_path = export_task(colorized_path, output_dir / "export.laz")
    return validate_task(exported_path)


if __name__ == "__main__":
    fusion_flow(tile_id="", bbox=(0.0, 0.0, 0.0, 0.0), output_dir=Path("output"))
