"""Stage: align — verify the point cloud and raster share a CRS and overlap spatially."""

import logging
from pathlib import Path

import laspy
import rasterio
from pyproj import CRS

logger = logging.getLogger(__name__)


def _raster_crs(raster_path: Path, dataset: rasterio.DatasetReader) -> CRS:
    if dataset.crs is not None:
        return CRS.from_user_input(dataset.crs)
    prj_path = raster_path.with_suffix(".prj")
    if prj_path.exists():
        return CRS.from_wkt(prj_path.read_text())
    raise RuntimeError(f"Raster {raster_path} has no CRS (no embedded CRS, no .prj sidecar)")


def _point_cloud_crs(header: laspy.LasHeader) -> CRS:
    crs = header.parse_crs()
    if crs is None:
        raise RuntimeError("Point cloud has no CRS in its header")
    return crs.sub_crs_list[0] if crs.is_compound else crs


def _bboxes_overlap(
    a: tuple[float, float, float, float], b: tuple[float, float, float, float]
) -> bool:
    a_minx, a_miny, a_maxx, a_maxy = a
    b_minx, b_miny, b_maxx, b_maxy = b
    return a_minx <= b_maxx and a_maxx >= b_minx and a_miny <= b_maxy and a_maxy >= b_miny


def align(point_cloud_path: Path, raster_path: Path, output_dir: Path) -> tuple[Path, Path]:
    """Verify the point cloud and raster are CRS-aligned and spatially overlapping.

    No reprojection or cropping is performed here: both AHN point clouds and
    PDOK imagery (as fetched by this pipeline) are already in RD/EPSG:28992,
    and the full point cloud tile is intentionally kept intact rather than
    cropped to the raster's (much smaller) footprint. ``colorize`` is
    responsible for testing per-point overlap with the raster and colorizing
    only the points that fall inside it.

    Args:
        point_cloud_path: Path to the AHN5 point cloud file.
        raster_path: Path to the PDOK aerial imagery raster file.
        output_dir: Unused; kept for interface consistency with other stages.

    Returns:
        The same (point_cloud_path, raster_path), unchanged.
    """
    with laspy.open(point_cloud_path) as f:
        header = f.header
        pc_crs = _point_cloud_crs(header)
        pc_bounds = (header.x_min, header.y_min, header.x_max, header.y_max)

    with rasterio.open(raster_path) as dataset:
        raster_crs = _raster_crs(raster_path, dataset)
        raster_bounds = tuple(dataset.bounds)

    if pc_crs.to_epsg() != raster_crs.to_epsg():
        raise RuntimeError(
            f"CRS mismatch: point cloud is EPSG:{pc_crs.to_epsg()}, "
            f"raster is EPSG:{raster_crs.to_epsg()}"
        )

    if not _bboxes_overlap(pc_bounds, raster_bounds):
        raise RuntimeError(
            f"No overlap between point cloud bounds {pc_bounds} "
            f"and raster bounds {raster_bounds}"
        )

    logger.info(
        "Point cloud %s and raster %s share EPSG:%d and overlap "
        "(point cloud bounds %s, raster bounds %s)",
        point_cloud_path, raster_path, raster_crs.to_epsg(), pc_bounds, raster_bounds,
    )
    return point_cloud_path, raster_path
