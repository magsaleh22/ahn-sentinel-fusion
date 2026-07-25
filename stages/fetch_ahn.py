"""Stage: fetch_ahn — download an AHN5 LiDAR point cloud tile."""

from pathlib import Path


def fetch_ahn(tile_id: str, output_dir: Path) -> Path:
    """Download an AHN5 point cloud tile and save it to ``output_dir``.

    Args:
        tile_id: Identifier of the AHN5 tile to fetch.
        output_dir: Directory to save the downloaded tile into.

    Returns:
        Path to the downloaded point cloud file.
    """
    raise NotImplementedError
