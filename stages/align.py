"""Stage: align — reproject/align the point cloud and raster to a common CRS and extent."""

from pathlib import Path


def align(point_cloud_path: Path, raster_path: Path, output_dir: Path) -> tuple[Path, Path]:
    """Reproject and align a point cloud and raster to a shared CRS/extent.

    Args:
        point_cloud_path: Path to the AHN5 point cloud file.
        raster_path: Path to the PDOK aerial imagery raster file.
        output_dir: Directory to save the aligned outputs into.

    Returns:
        Tuple of (aligned point cloud path, aligned raster path).
    """
    raise NotImplementedError
