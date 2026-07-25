"""Stage: fetch_sentinel — download Copernicus Sentinel-2 imagery."""

from pathlib import Path


def fetch_sentinel(bbox: tuple[float, float, float, float], output_dir: Path) -> Path:
    """Download Sentinel-2 imagery covering ``bbox`` and save it to ``output_dir``.

    Args:
        bbox: Bounding box (min_x, min_y, max_x, max_y) to fetch imagery for.
        output_dir: Directory to save the downloaded imagery into.

    Returns:
        Path to the downloaded raster file.
    """
    raise NotImplementedError
