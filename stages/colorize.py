"""Stage: colorize — apply PDOK aerial imagery colors to the aligned point cloud."""

import logging
from pathlib import Path

import laspy
import numpy as np
import rasterio

logger = logging.getLogger(__name__)

COLOR_SCALE = 257  # 8-bit (0-255) -> LAS 16-bit (0-65535), exact even mapping
UNCOLORED_RGB = (0, 0, 0)
COLORIZED_POINT_FORMAT = 7  # adds red/green/blue on top of the source format 6


def colorize(point_cloud_path: Path, raster_path: Path, output_path: Path) -> Path:
    """Colorize a point cloud by sampling colors from an aligned raster.

    Every point in ``point_cloud_path`` is kept (the full tile, not just the
    overlapping subset — see stages/align.py). Points whose (X, Y) fall
    inside the raster's footprint are colored by sampling the corresponding
    pixel; all other points get ``UNCOLORED_RGB``. The source point cloud
    has no color fields (LAS point format 6), so the output is upgraded to
    format 7.

    Args:
        point_cloud_path: Path to the aligned point cloud file.
        raster_path: Path to the aligned raster file.
        output_path: Path to write the colorized point cloud to.

    Returns:
        Path to the colorized point cloud file.
    """
    with rasterio.open(raster_path) as dataset:
        image = dataset.read()  # (bands, rows, cols), uint8
        inverse_transform = ~dataset.transform
        height, width = dataset.height, dataset.width

    las = laspy.read(point_cloud_path)
    x, y = np.asarray(las.x), np.asarray(las.y)
    n_points = len(x)

    cols, rows = inverse_transform * (x, y)
    cols = np.floor(cols).astype(np.int64)
    rows = np.floor(rows).astype(np.int64)
    in_bounds = (rows >= 0) & (rows < height) & (cols >= 0) & (cols < width)

    red = np.full(n_points, UNCOLORED_RGB[0], dtype=np.uint16)
    green = np.full(n_points, UNCOLORED_RGB[1], dtype=np.uint16)
    blue = np.full(n_points, UNCOLORED_RGB[2], dtype=np.uint16)

    sampled_rows, sampled_cols = rows[in_bounds], cols[in_bounds]
    red[in_bounds] = image[0, sampled_rows, sampled_cols].astype(np.uint16) * COLOR_SCALE
    green[in_bounds] = image[1, sampled_rows, sampled_cols].astype(np.uint16) * COLOR_SCALE
    blue[in_bounds] = image[2, sampled_rows, sampled_cols].astype(np.uint16) * COLOR_SCALE

    colored = laspy.convert(las, point_format_id=COLORIZED_POINT_FORMAT)
    colored.red = red
    colored.green = green
    colored.blue = blue

    # The source is COPC (a LAZ variant with an added spatial-index VLR/EVLR
    # for streaming reads). laspy can read COPC's hierarchy but can't author
    # it on write (NotImplementedError), so drop the copc-tagged VLR/EVLR and
    # write a plain LAZ instead — everything else (incl. the CRS VLR) stays.
    colored.header.vlrs = [v for v in colored.header.vlrs if getattr(v, "user_id", None) != "copc"]
    colored.header.evlrs = [v for v in colored.header.evlrs if getattr(v, "user_id", None) != "copc"]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    colored.write(output_path)

    logger.info(
        "Colorized %d/%d points (%.1f%%) using %s; wrote %s",
        int(in_bounds.sum()), n_points, 100 * in_bounds.sum() / n_points,
        raster_path, output_path,
    )
    return output_path
