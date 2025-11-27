import geopandas as gpd
import rasterio
import rasterio.mask
import numpy as np

def clip_dem_by_province(dem_path, boundary_path):
    gdf = gpd.read_file(boundary_path)

    with rasterio.open(dem_path) as src:
        gdf = gdf.to_crs(src.crs)

        # Cắt DEM theo ranh giới
        out_image, out_transform = rasterio.mask.mask(
            src, gdf.geometry, crop=True
        )
        out_image = out_image.astype('float32')  # ép sang float32
        out_image[out_image == src.nodata] = np.nan  # gán giá trị nodata thành nan nếu tồn tại

        out_meta = src.meta.copy()
        out_meta.update({
            "dtype": "float32",
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform,
            "nodata": np.nan
        })

    elevation = out_image[0]
    return elevation
