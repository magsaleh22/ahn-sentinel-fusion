"""Stage: export — write the colorized point cloud to its final output format."""

import shutil
from pathlib import Path


def export(point_cloud_path: Path, output_path: Path) -> Path:
    """Export the colorized point cloud to ``output_path``.

    No format conversion happens here — ``colorize()`` already writes a
    complete, standalone LAZ file (correct CRS, point format 7). This stage
    just places it at its final, AHN-style name (see ``flow.py``).

    Args:
        point_cloud_path: Path to the colorized point cloud file.
        output_path: Path to write the exported file to.

    Returns:
        Path to the exported file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(point_cloud_path, output_path)
    return output_path
