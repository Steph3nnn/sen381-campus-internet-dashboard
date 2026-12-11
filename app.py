
import os
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

DATA_PATH = os.path.join(
    os.path.dirname(__file__),
    "private_data",
    "cleaned_dataset.csv"
)

df = pd.read_csv(DATA_PATH)

required_columns = [
    "Date",
    "Period",
    "Location",
    "Network",
    "Download_Speed_Mbps",
    "Upload_Speed_Mbps",
    "Unloaded_Latency_ms",
    "Loaded_Latency_ms",
    "Jitter_ms"
]

missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    raise ValueError(f"Missing columns in dataset: {missing_columns}")

numeric_columns = [
    "Download_Speed_Mbps",
    "Upload_Speed_Mbps",
    "Unloaded_Latency_ms",
    "Loaded_Latency_ms",
    "Jitter_ms"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

df = df.dropna(subset=[
    "Period",
    "Location",
    "Network",
    "Download_Speed_Mbps"
])

locations = ["All"] + sorted(df["Location"].dropna().unique().tolist())
networks = ["All"] + sorted(df["Network"].dropna().unique().tolist())
periods = ["All"] + sorted(df["Period"].dropna().unique().tolist())

app = Dash(__name__)
app.title = "Campus Internet Quality Dashboard"

COLORS = {
    "background": "#F4F7FB",
    "card": "#FFFFFF",
    "primary": "#173B67",
    "accent": "#168AAD",
    "text": "#263445"
}

def card(title, component_id):
    return html.Div([
        html.P(title, style={
            "color": "#667085",
            "fontSize": "14px",
            "marginBottom": "8px"
        }),
        html.H2(id=component_id, style={
            "color": COLORS["primary"],
            "fontSize": "27px",
            "margin": "0"
        })
    ], style={
        "backgroundColor": COLORS["card"],
        "padding": "22px",
        "borderRadius": "12px",
        "boxShadow": "0 2px 8px rgba(0,0,0,0.06)",
        "flex": "1",
        "minWidth": "180px"
    })

def chart_card(title, chart_id):
    return html.Div([
        html.H3(title, style={
            "color": COLORS["primary"],
            "fontSize": "17px"
        }),
        dcc.Graph(id=chart_id)
    ], style={
        "backgroundColor": COLORS["card"],
        "padding": "18px",
        "borderRadius": "12px",
        "boxShadow": "0 2px 8px rgba(0,0,0,0.06)",
        "flex": "1",
        "minWidth": "350px"
    })

app.layout = html.Div([
    html.Div([
        html.H1("Campus Internet Quality Dashboard", style={
            "marginBottom": "8px",
            "fontSize": "30px"
        }),
        html.P(
            "An analysis of mobile network and campus internet performance "
            "at Veritas University.",
            style={"fontSize": "15px", "color": "#DCE8F5"}
        ),
        html.P("GROUP 5 | SEN 381", style={
            "fontSize": "12px",
            "letterSpacing": "2px",
            "fontWeight": "bold"
        })
    ], style={
        "backgroundColor": COLORS["primary"],
        "color": "white",
        "padding": "30px",
        "borderRadius": "12px",
        "marginBottom": "25px"
    }),

    html.Div([
        html.Div([
            html.Label("Campus location"),
            dcc.Dropdown(
                id="location-filter",
                options=[{"label": x, "value": x} for x in locations],
                value="All",
                clearable=False
            )
        ], style={"flex": "1", "minWidth": "200px"}),

        html.Div([
            html.Label("Network"),
            dcc.Dropdown(
                id="network-filter",
                options=[{"label": x, "value": x} for x in networks],
                value="All",
                clearable=False
            )
        ], style={"flex": "1", "minWidth": "200px"}),

        html.Div([
            html.Label("Testing period"),
            dcc.Dropdown(
                id="period-filter",
                options=[{"label": x, "value": x} for x in periods],
                value="All",
                clearable=False
            )
        ], style={"flex": "1", "minWidth": "200px"})
    ], style={
        "display": "flex",
        "gap": "15px",
        "flexWrap": "wrap",
        "backgroundColor": COLORS["card"],
        "padding": "20px",
        "borderRadius": "12px",
        "marginBottom": "25px"
    }),

    html.Div([
        card("Total observations", "total-tests"),
        card("Average download speed", "avg-download"),
        card("Average upload speed", "avg-upload"),
        card("Average loaded latency", "avg-latency")
    ], style={
        "display": "flex",
        "gap": "15px",
        "flexWrap": "wrap",
        "marginBottom": "25px"
    }),

    html.H2("Internet Performance Analysis", style={
        "color": COLORS["primary"]
    }),

    html.Div([
        chart_card("Average Download Speed by Location", "location-chart"),
        chart_card("Average Download Speed by Network", "network-chart")
    ], style={
        "display": "flex",
        "gap": "20px",
        "flexWrap": "wrap",
        "marginBottom": "20px"
    }),

    html.Div([
        chart_card("Average Upload Speed by Network", "upload-chart"),
        chart_card("Average Loaded Latency by Testing Period", "latency-chart")
    ], style={
        "display": "flex",
        "gap": "20px",
        "flexWrap": "wrap",
        "marginBottom": "25px"
    }),

    html.Div([
        html.H2("Research Findings", style={
            "color": COLORS["primary"]
        }),
        html.Div(id="findings", style={
            "backgroundColor": COLORS["card"],
            "padding": "22px",
            "borderRadius": "12px",
            "lineHeight": "1.8"
        })
    ]),

    html.P(
        "Source: Group 5 campus internet speed-test observations. "
        "Results reflect the selected dataset and filters.",
        style={
            "textAlign": "center",
            "color": "#667085",
            "fontSize": "12px",
            "marginTop": "30px"
        }
    )
], style={
    "backgroundColor": COLORS["background"],
    "padding": "30px",
    "fontFamily": "Arial, sans-serif",
    "color": COLORS["text"],
    "minHeight": "100vh"
})


@app.callback(
    Output("total-tests", "children"),
    Output("avg-download", "children"),
    Output("avg-upload", "children"),
    Output("avg-latency", "children"),
    Output("location-chart", "figure"),
    Output("network-chart", "figure"),
    Output("upload-chart", "figure"),
    Output("latency-chart", "figure"),
    Output("findings", "children"),
    Input("location-filter", "value"),
    Input("network-filter", "value"),
    Input("period-filter", "value")
)
def update_dashboard(selected_location, selected_network, selected_period):

    filtered = df.copy()

    if selected_location != "All":
        filtered = filtered[filtered["Location"] == selected_location]

    if selected_network != "All":
        filtered = filtered[filtered["Network"] == selected_network]

    if selected_period != "All":
        filtered = filtered[filtered["Period"] == selected_period]

    if filtered.empty:
        empty_figure = px.bar(title="No data available for this selection")
        return (
            "0", "N/A", "N/A", "N/A",
            empty_figure, empty_figure, empty_figure, empty_figure,
            html.P("No observations match the selected filters.")
        )

    avg_download = filtered["Download_Speed_Mbps"].mean()
    avg_upload = filtered["Upload_Speed_Mbps"].mean()
    avg_latency = filtered["Loaded_Latency_ms"].mean()

    location_data = (
        filtered.groupby("Location", as_index=False)
        ["Download_Speed_Mbps"].mean()
        .sort_values("Download_Speed_Mbps", ascending=True)
    )

    network_data = (
        filtered.groupby("Network", as_index=False)
        ["Download_Speed_Mbps"].mean()
        .sort_values("Download_Speed_Mbps", ascending=True)
    )

    upload_data = (
        filtered.groupby("Network", as_index=False)
        ["Upload_Speed_Mbps"].mean()
    )

    latency_data = (
        filtered.groupby("Period", as_index=False)
        ["Loaded_Latency_ms"].mean()
    )

    location_fig = px.bar(
        location_data,
        x="Download_Speed_Mbps",
        y="Location",
        orientation="h",
        labels={
            "Download_Speed_Mbps": "Download speed (Mbps)",
            "Location": "Campus location"
        }
    )

    network_fig = px.bar(
        network_data,
        x="Network",
        y="Download_Speed_Mbps",
        color="Network",
        labels={
            "Network": "Mobile network",
            "Download_Speed_Mbps": "Download speed (Mbps)"
        }
    )

    upload_fig = px.bar(
        upload_data,
        x="Network",
        y="Upload_Speed_Mbps",
        color="Network",
        labels={
            "Network": "Mobile network",
            "Upload_Speed_Mbps": "Upload speed (Mbps)"
        }
    )

    latency_fig = px.bar(
        latency_data,
        x="Period",
        y="Loaded_Latency_ms",
        color="Period",
        labels={
            "Period": "Testing period",
            "Loaded_Latency_ms": "Loaded latency (ms)"
        }
    )

    for figure in [location_fig, network_fig, upload_fig, latency_fig]:
        figure.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=35, b=30),
            showlegend=False
        )

    below_threshold = (
        filtered["Download_Speed_Mbps"] < 5
    ).sum()

    percentage_below = below_threshold / len(filtered) * 100

    best_location = location_data.iloc[-1]
    best_network = network_data.iloc[-1]
    best_period = latency_data.loc[
        latency_data["Loaded_Latency_ms"].idxmin()
    ]

    findings = html.Ul([
        html.Li(
            f"The average download speed in the selected observations "
            f"was {avg_download:.2f} Mbps."
        ),
        html.Li(
            f"{best_location['Location']} recorded the highest average "
            f"download speed at {best_location['Download_Speed_Mbps']:.2f} Mbps."
        ),
        html.Li(
            f"{best_network['Network']} recorded the highest average "
            f"download speed at {best_network['Download_Speed_Mbps']:.2f} Mbps."
        ),
        html.Li(
            f"{best_period['Period']} recorded the lowest average loaded "
            f"latency at {best_period['Loaded_Latency_ms']:.2f} ms."
        ),
        html.Li(
            f"{below_threshold} of {len(filtered)} tests "
            f"({percentage_below:.2f}%) recorded download speeds below 5 Mbps."
        )
    ])

    return (
        f"{len(filtered):,}",
        f"{avg_download:.2f} Mbps",
        f"{avg_upload:.2f} Mbps",
        f"{avg_latency:.2f} ms",
        location_fig,
        network_fig,
        upload_fig,
        latency_fig,
        findings
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
