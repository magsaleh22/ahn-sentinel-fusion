"""Stage: export — write the colorized point cloud to its final output format."""

from pathlib import Path


def export(point_cloud_path: Path, output_path: Path) -> Path:
    """Export the colorized point cloud to ``output_path``.

    Args:
        point_cloud_path: Path to the colorized point cloud file.
        output_path: Path to write the exported file to.

    Returns:
        Path to the exported file.
    """
    raise NotImplementedError
