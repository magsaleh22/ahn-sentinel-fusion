"""Stage: fetch_pdok_imagery — download PDOK 8cm aerial orthophoto imagery."""

import logging
from pathlib import Path

import requests
from pyproj import CRS, Transformer

logger = logging.getLogger(__name__)

WMS_URL = "https://service.pdok.nl/hwh/luchtfotorgb/wms/v1_0"
LAYER = "Actueel_orthoHR"
PIXEL_SIZE_M = 0.08
RASTER_CRS = "EPSG:28992"

_wgs84_to_rd = Transformer.from_crs("EPSG:4326", RASTER_CRS, always_xy=True)


def fetch_pdok_imagery(bbox: tuple[float, float, float, float], output_dir: Path) -> Path:
    """Download PDOK 8cm aerial orthophoto imagery covering ``bbox``.

    Args:
        bbox: AOI bounding box in WGS84 as (min_lon, min_lat, max_lon, max_lat).
        output_dir: Directory to save the downloaded raster into.

    Returns:
        Path to the downloaded JPEG raster file (with a companion .jgw world
        file for georeferencing, since plain JPEG carries none itself).
    """
    min_lon, min_lat, max_lon, max_lat = bbox
    min_x, min_y = _wgs84_to_rd.transform(min_lon, min_lat)
    max_x, max_y = _wgs84_to_rd.transform(max_lon, max_lat)

    width = round((max_x - min_x) / PIXEL_SIZE_M)
    height = round((max_y - min_y) / PIXEL_SIZE_M)

    params = {
        "SERVICE": "WMS",
        "VERSION": "1.3.0",
        "REQUEST": "GetMap",
        "LAYERS": LAYER,
        "STYLES": "",
        "CRS": RASTER_CRS,
        "BBOX": f"{min_x},{min_y},{max_x},{max_y}",
        "WIDTH": width,
        "HEIGHT": height,
        "FORMAT": "image/jpeg",
    }

    logger.info(
        "Fetching PDOK layer %s for bbox (RD) %.2f,%.2f,%.2f,%.2f -> %dx%d px",
        LAYER, min_x, min_y, max_x, max_y, width, height,
    )

    response = requests.get(WMS_URL, params=params, timeout=60)
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        raise RuntimeError(
            f"PDOK WMS did not return an image (content-type={content_type}): "
            f"{response.text[:500]}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "pdok_orthophoto.jpg"
    output_path.write_bytes(response.content)

    # Plain JPEG carries no georeferencing, so write a companion world file
    # (pixel size + top-left origin) for the align stage.
    pixel_size_x = (max_x - min_x) / width
    pixel_size_y = (max_y - min_y) / height
    world_file = output_path.with_suffix(".jgw")
    world_file.write_text(
        "\n".join(
            [
                str(pixel_size_x),
                "0.0",
                "0.0",
                str(-pixel_size_y),
                str(min_x + pixel_size_x / 2),
                str(max_y - pixel_size_y / 2),
            ]
        )
    )

    # World file has no CRS of its own; write it alongside as a .prj so
    # rasterio (and anything else) knows these coordinates are RD/EPSG:28992.
    world_file.with_suffix(".prj").write_text(CRS.from_user_input(RASTER_CRS).to_wkt())

    logger.info("Saved PDOK aerial imagery (layer=%s) to %s", LAYER, output_path)
    return output_path
