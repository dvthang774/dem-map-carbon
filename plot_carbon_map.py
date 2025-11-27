import pandas as pd
import geopandas as gpd
import numpy as np
import rasterio
import plotly.graph_objects as go
from shapely.geometry import Point

def plot_carbon_map_by_year(elevation_path, boundary_path, carbon_csv_path, num_points=300, selected_year=2020):
    """Hiển thị bản đồ carbon theo năm được chọn"""
    # Load DEM
    with rasterio.open(elevation_path) as src:
        elevation = src.read(1).astype("float32")
        elevation[elevation == src.nodata] = np.nan
        bounds = src.bounds
        transform = src.transform
        raster_crs = src.crs
        width = elevation.shape[1]
        height = elevation.shape[0]
        x = np.linspace(bounds.left, bounds.right, width)
        y = np.linspace(bounds.top, bounds.bottom, height)

    # Load boundary
    gdf = gpd.read_file(boundary_path)
    if gdf.crs != raster_crs:
        gdf = gdf.to_crs(raster_crs)

    # Sinh điểm carbon ngẫu nhiên trong phạm vi tỉnh
    minx, miny, maxx, maxy = gdf.total_bounds
    carbon_points = []
    while len(carbon_points) < num_points:
        x_pt = np.random.uniform(minx, maxx)
        y_pt = np.random.uniform(miny, maxy)
        if gdf.contains(Point(x_pt, y_pt)).any():
            carbon_points.append((x_pt, y_pt))
    carbon_x, carbon_y = zip(*carbon_points)

    # Đọc dữ liệu CSV
    df = pd.read_csv(carbon_csv_path)
    df_selected = df[df['year'] == selected_year]
    total_carbon_year = df_selected['total_carbon'].sum()

    # Tạo figure
    fig = go.Figure()

    # Bản đồ độ cao
    fig.add_trace(go.Heatmap(
        z=elevation,
        x=x,
        y=y,
        colorscale='Earth',
        colorbar=dict(title='Elevation (m)', x=1.02),
        zmin=np.nanmin(elevation),
        zmax=np.nanmax(elevation),
        name='Độ cao'
    ))

    # Điểm carbon ngẫu nhiên
    fig.add_trace(go.Scatter(
        x=carbon_x,
        y=carbon_y,
        mode='markers',
        marker=dict(color='red', size=6, symbol='x'),
        name='Carbon Samples'
    ))

    fig.update_layout(
        height=800,
        xaxis_title="X (projected)",
        yaxis_title="Y (projected)",
        title_text=f"Bản đồ Carbon hữu cơ trong đất - Năm {selected_year} (Tổng: {total_carbon_year:.2f} t)",
        showlegend=True
    )

    return fig

def plot_carbon_timeseries(carbon_csv_path):
    """Hiển thị biểu đồ carbon theo thời gian"""
    # Đọc dữ liệu CSV
    df = pd.read_csv(carbon_csv_path)
    
    # Tính tổng carbon theo năm
    df_total = df.groupby('year')['total_carbon'].sum().reset_index()
    
    # Tính carbon theo district và năm
    df_district = df.pivot_table(
        index='year', 
        columns='district', 
        values='total_carbon', 
        aggfunc='sum'
    ).reset_index()
    
    # Tạo figure
    fig = go.Figure()
    
    # Vẽ đường tổng carbon
    fig.add_trace(go.Scatter(
        x=df_total['year'],
        y=df_total['total_carbon'],
        mode='lines+markers',
        name='Tổng Carbon',
        marker=dict(color='blue', size=12),
        line=dict(color='blue', width=3, shape='linear')
    ))
    
    # Vẽ carbon theo từng district
    districts = [col for col in df_district.columns if col != 'year']
    colors = ['red', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'olive', 'cyan']
    for i, district in enumerate(districts):
        fig.add_trace(go.Scatter(
            x=df_district['year'],
            y=df_district[district],
            mode='lines+markers',
            name=district,
            marker=dict(size=8),
            line=dict(width=2),
            visible='legendonly'  # Ẩn mặc định, chỉ hiện khi click vào legend
        ))
    
    fig.update_layout(
        height=700,
        xaxis_title="Năm",
        yaxis_title="Tổng Carbon (t)",
        title_text="Biểu đồ Carbon hữu cơ trong đất theo thời gian (2020-2024)",
        hovermode='x unified',
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02
        )
    )
    
    return fig
