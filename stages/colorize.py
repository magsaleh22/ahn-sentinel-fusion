"""Stage: colorize — apply PDOK aerial imagery colors to the aligned point cloud."""

from pathlib import Path


def colorize(point_cloud_path: Path, raster_path: Path, output_path: Path) -> Path:
    """Colorize a point cloud by sampling colors from an aligned raster.

    Args:
        point_cloud_path: Path to the aligned point cloud file.
        raster_path: Path to the aligned raster file.
        output_path: Path to write the colorized point cloud to.

    Returns:
        Path to the colorized point cloud file.
    """
    raise NotImplementedError
