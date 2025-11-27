import dash
from dash import html, dcc, Input, Output
import numpy as np
import plotly.graph_objects as go
from plot_carbon_map import plot_carbon_map_by_year, plot_carbon_timeseries

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Div(
        html.H1("Bản đồ Carbon hữu cơ trong đất"),
        style={'textAlign': 'center', 'marginBottom': '30px', 'marginTop': '20px'}
    ),
    dcc.Tabs(id='main-tabs', value='tab-map', children=[
        dcc.Tab(
            label='Bản đồ Carbon theo năm',
            value='tab-map',
            children=[
                html.Div([
                    html.Label(
                        "Chọn năm: ",
                        style={'fontSize': '18px', 'fontWeight': 'bold', 'marginRight': '15px'}
                    ),
                    dcc.Slider(
                        id='year-slider',
                        min=2020,
                        max=2024,
                        step=1,
                        value=2020,
                        marks={i: str(i) for i in range(2020, 2025)},
                        tooltip={"placement": "bottom", "always_visible": True}
                    )
                ], style={
                    'width': '90%',
                    'margin': '30px auto',
                    'padding': '20px',
                    'backgroundColor': '#f9f9f9',
                    'borderRadius': '10px'
                }),
                dcc.Graph(id='carbon-map')
            ]
        ),
        dcc.Tab(
            label='Biểu đồ theo thời gian',
            value='tab-timeseries',
            children=[
                html.Div([
                    dcc.Graph(id='carbon-timeseries')
                ], style={'margin': '20px'})
            ]
        )
    ])
])

@app.callback(
    Output('carbon-map', 'figure'),
    Input('year-slider', 'value')
)
def update_map(selected_year):
    fig = plot_carbon_map_by_year(
        elevation_path="data/Thua Thien Hue_DEM.tif",
        boundary_path="data/thua_thien_hue_boundary.geojson",
        carbon_csv_path="data/carbon_by_district_2020_2024.csv",
        num_points=300,
        selected_year=selected_year
    )
    return fig

@app.callback(
    Output('carbon-timeseries', 'figure'),
    Input('main-tabs', 'value')
)
def update_timeseries(tab_value):
    if tab_value == 'tab-timeseries':
        fig = plot_carbon_timeseries(
            carbon_csv_path="data/carbon_by_district_2020_2024.csv"
        )
        return fig
    # Trả về figure rỗng nếu tab chưa được chọn
    return go.Figure().update_layout(title="Chọn tab 'Biểu đồ theo thời gian' để xem dữ liệu")

if __name__ == '__main__':
    app.run(debug=True)
