
import plotly.graph_objs as go
import numpy as np

def create_elevation_figure(elevation):
    # Loại bỏ nan
    elevation = np.ma.masked_invalid(elevation)
    fig = go.Figure(data=go.Heatmap(
        z=elevation,
        colorscale='Viridis',
        colorbar=dict(title='Độ cao (m)'),
        zmin=0,
        zmax=np.nanmax(elevation)
    ))
    fig.update_layout(
        title='Bản đồ độ cao - Tỉnh Thừa Thiên Huế',
        xaxis_title="Pixel X",
        yaxis_title="Pixel Y",
        height=700
    )
    return fig
