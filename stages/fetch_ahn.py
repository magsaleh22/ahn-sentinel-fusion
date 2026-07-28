"""Stage: fetch_ahn — download the AHN point cloud tile covering the AOI."""

import logging
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

# Manually located via the AHN Dataroom viewer (ahn.nl/dataroom). Tile origin
# is RD/EPSG:28992 (125000, 485000); flow.py's AOI_BBOX_WGS84 must stay inside
# this tile's extent — see docs/layer1-stack.md.
AHN_TILE_URL = "https://fsn1.your-objectstorage.com/hwh-ahn/AHN5_KM/01_LAZ/AHN5_C_125000_485000.COPC.LAZ"


def fetch_ahn(bbox: tuple[float, float, float, float], output_dir: Path) -> Path:
    """Download the AHN point cloud tile covering the fixed Layer 1 AOI.

    Note: bbox is currently unused — Layer 1 targets a single, manually
    located tile rather than doing automatic tile discovery. Kept as a
    parameter for interface consistency with future layers.

    Args:
        bbox: AOI bounding box in WGS84 as (min_lon, min_lat, max_lon, max_lat).
        output_dir: Directory to save the downloaded tile into.

    Returns:
        Path to the downloaded LAZ point cloud file.
    """

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / Path(AHN_TILE_URL).name

    logger.info("Fetching AHN tile from %s", AHN_TILE_URL)

    with requests.get(AHN_TILE_URL, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=1 << 20):
                f.write(chunk)

    logger.info("Saved AHN tile to %s", output_path)
    return output_path
