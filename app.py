
import os
import io
import requests
import pandas as pd
import plotly.express as px

from dotenv import load_dotenv
from dash import Dash, html, dcc, Input, Output


# =====================================================
# 1. LOAD ENVIRONMENT VARIABLES
# =====================================================

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

BUCKET_NAME = "campus-internet-data"
FILE_NAME = "cleaned_dataset.csv"


# =====================================================
# 2. FETCH DATASET FROM SUPABASE STORAGE
# =====================================================

def load_dataset():

    if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
        raise ValueError(
            "Missing Supabase credentials. "
            "Check your environment variables."
        )

    file_url = (
        f"{SUPABASE_URL.rstrip('/')}/storage/v1/object/"
        f"{BUCKET_NAME}/{FILE_NAME}"
    )

    headers = {
        "Authorization": f"Bearer {SUPABASE_SECRET_KEY}",
        "apikey": SUPABASE_SECRET_KEY
    }

    response = requests.get(
        file_url,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    dataset = pd.read_csv(
        io.BytesIO(response.content)
    )

    return dataset


df = load_dataset()


# =====================================================
# 3. DATA PREPARATION
# =====================================================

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

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Dataset is missing required columns: {missing_columns}"
    )


numeric_columns = [
    "Download_Speed_Mbps",
    "Upload_Speed_Mbps",
    "Unloaded_Latency_ms",
    "Loaded_Latency_ms",
    "Jitter_ms"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "Period",
        "Location",
        "Network",
        "Download_Speed_Mbps"
    ]
).copy()

df["Period"] = df["Period"].astype(str)
df["Location"] = df["Location"].astype(str)
df["Network"] = df["Network"].astype(str)


# =====================================================
# 4. INITIALIZE DASH APPLICATION
# =====================================================

app = Dash(__name__)

app.title = "Veritas Campus Internet Quality Dashboard"

server = app.server


# =====================================================
# 5. DROPDOWN OPTIONS
# =====================================================

location_options = [
    {"label": "All Locations", "value": "All"}
] + [
    {"label": location, "value": location}
    for location in sorted(df["Location"].unique())
]

network_options = [
    {"label": "All Networks", "value": "All"}
] + [
    {"label": network, "value": network}
    for network in sorted(df["Network"].unique())
]

period_options = [
    {"label": "All Periods", "value": "All"}
] + [
    {"label": period, "value": period}
    for period in sorted(df["Period"].unique())
]


# =====================================================
# 6. DASHBOARD STYLING
# =====================================================

COLORS = {
    "background": "#f4f6f9",
    "card": "#ffffff",
    "primary": "#1e3a8a",
    "secondary": "#64748b",
    "text": "#1f2937",
    "border": "#e5e7eb"
}


def card_style():
    return {
        "backgroundColor": COLORS["card"],
        "padding": "20px",
        "borderRadius": "10px",
        "boxShadow": "0 2px 8px rgba(0,0,0,0.05)",
        "border": f"1px solid {COLORS['border']}"
    }


def kpi_card(title, value_id):
    return html.Div(
        [
            html.P(
                title,
                style={
                    "color": COLORS["secondary"],
                    "fontSize": "14px",
                    "marginBottom": "10px"
                }
            ),
            html.H2(
                id=value_id,
                children="--",
                style={
                    "color": COLORS["primary"],
                    "fontSize": "28px",
                    "margin": "0"
                }
            )
        ],
        style=card_style()
    )


def chart_card(title, graph_id):
    return html.Div(
        [
            html.H3(
                title,
                style={
                    "fontSize": "17px",
                    "marginBottom": "15px",
                    "color": COLORS["text"]
                }
            ),
            dcc.Graph(
                id=graph_id,
                config={"displayModeBar": False}
            )
        ],
        style=card_style()
    )


# =====================================================
# 7. DASHBOARD LAYOUT
# =====================================================

app.layout = html.Div(
    [

        # Header
        html.Div(
            [
                html.H1(
                    "Veritas University Campus Internet Quality",
                    style={
                        "color": "#ffffff",
                        "fontSize": "27px",
                        "marginBottom": "8px"
                    }
                ),

                html.P(
                    "Analysis of internet performance across "
                    "campus locations, networks and testing periods.",
                    style={
                        "color": "#dbeafe",
                        "fontSize": "14px"
                    }
                )
            ],
            style={
                "backgroundColor": COLORS["primary"],
                "padding": "30px",
                "borderRadius": "10px",
                "marginBottom": "25px"
            }
        ),

        # Filters
        html.Div(
            [
                html.H3(
                    "Dashboard Filters",
                    style={"marginTop": "0"}
                ),

                html.Div(
                    [
                        html.Div(
                            [
                                html.Label("Campus Location"),
                                dcc.Dropdown(
                                    id="location-filter",
                                    options=location_options,
                                    value="All",
                                    clearable=False
                                )
                            ],
                            style={"flex": "1"}
                        ),

                        html.Div(
                            [
                                html.Label("Network Provider"),
                                dcc.Dropdown(
                                    id="network-filter",
                                    options=network_options,
                                    value="All",
                                    clearable=False
                                )
                            ],
                            style={"flex": "1"}
                        ),

                        html.Div(
                            [
                                html.Label("Testing Period"),
                                dcc.Dropdown(
                                    id="period-filter",
                                    options=period_options,
                                    value="All",
                                    clearable=False
                                )
                            ],
                            style={"flex": "1"}
                        )
                    ],
                    style={
                        "display": "flex",
                        "gap": "20px",
                        "flexWrap": "wrap"
                    }
                )
            ],
            style={
                **card_style(),
                "marginBottom": "25px"
            }
        ),

        # KPI Cards
        html.Div(
            [
                kpi_card("Total Observations", "total-observations"),
                kpi_card("Average Download Speed", "avg-download"),
                kpi_card("Average Upload Speed", "avg-upload"),
                kpi_card("Average Loaded Latency", "avg-latency")
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(200px, 1fr))",
                "gap": "18px",
                "marginBottom": "25px"
            }
        ),

        # Charts - Row 1
        html.Div(
            [
                chart_card(
                    "Average Download Speed by Location",
                    "download-location-chart"
                ),

                chart_card(
                    "Average Download Speed by Network",
                    "download-network-chart"
                )
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(320px, 1fr))",
                "gap": "20px",
                "marginBottom": "20px"
            }
        ),

        # Charts - Row 2
        html.Div(
            [
                chart_card(
                    "Average Upload Speed by Network",
                    "upload-network-chart"
                ),

                chart_card(
                    "Average Loaded Latency by Testing Period",
                    "latency-period-chart"
                )
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(320px, 1fr))",
                "gap": "20px",
                "marginBottom": "25px"
            }
        ),

        # Findings
        html.Div(
            [
                html.H2(
                    "Key Findings",
                    style={
                        "color": COLORS["primary"],
                        "marginTop": "0"
                    }
                ),

                html.Div(
                    id="key-findings",
                    children="Loading findings..."
                )
            ],
            style=card_style()
        ),

        # Footer
        html.Div(
            [
                html.P(
                    "SEN 381 | Veritas University | Group 5",
                    style={
                        "textAlign": "center",
                        "color": COLORS["secondary"],
                        "fontSize": "13px",
                        "marginTop": "25px"
                    }
                )
            ]
        )

    ],
    style={
        "backgroundColor": COLORS["background"],
        "minHeight": "100vh",
        "padding": "25px",
        "fontFamily": "Arial, sans-serif",
        "color": COLORS["text"]
    }
)


# =====================================================
# 8. DASHBOARD CALLBACK
# =====================================================

@app.callback(
    [
        Output("total-observations", "children"),
        Output("avg-download", "children"),
        Output("avg-upload", "children"),
        Output("avg-latency", "children"),

        Output("download-location-chart", "figure"),
        Output("download-network-chart", "figure"),
        Output("upload-network-chart", "figure"),
        Output("latency-period-chart", "figure"),

        Output("key-findings", "children")
    ],

    [
        Input("location-filter", "value"),
        Input("network-filter", "value"),
        Input("period-filter", "value")
    ]
)

def update_dashboard(location, network, period):

    filtered_df = df.copy()

    # Apply location filter
    if location != "All":
        filtered_df = filtered_df[
            filtered_df["Location"] == location
        ]

    # Apply network filter
    if network != "All":
        filtered_df = filtered_df[
            filtered_df["Network"] == network
        ]

    # Apply testing period filter
    if period != "All":
        filtered_df = filtered_df[
            filtered_df["Period"] == period
        ]

    if filtered_df.empty:

        empty_figure = {
            "data": [],
            "layout": {
                "title": "No data available for this selection",
                "template": "plotly_white"
            }
        }

        return (
            "0",
            "N/A",
            "N/A",
            "N/A",
            empty_figure,
            empty_figure,
            empty_figure,
            empty_figure,
            html.P("No observations match the selected filters.")
        )

    # =================================================
    # KPI CALCULATIONS
    # =================================================

    total_observations = len(filtered_df)

    avg_download = filtered_df[
        "Download_Speed_Mbps"
    ].mean()

    avg_upload = filtered_df[
        "Upload_Speed_Mbps"
    ].mean()

    avg_latency = filtered_df[
        "Loaded_Latency_ms"
    ].mean()

    # =================================================
    # CHART 1: DOWNLOAD SPEED BY LOCATION
    # =================================================

    location_data = (
        filtered_df.groupby("Location", as_index=False)
        ["Download_Speed_Mbps"].mean()
        .sort_values("Download_Speed_Mbps", ascending=False)
    )

    fig_location = px.bar(
        location_data,
        x="Location",
        y="Download_Speed_Mbps",
        color="Download_Speed_Mbps",
        labels={
            "Location": "Campus Location",
            "Download_Speed_Mbps": "Download Speed (Mbps)"
        },
        template="plotly_white"
    )

    fig_location.update_layout(
        coloraxis_showscale=False,
        margin=dict(l=20, r=20, t=30, b=50)
    )

    # =================================================
    # CHART 2: DOWNLOAD SPEED BY NETWORK
    # =================================================

    network_download = (
        filtered_df.groupby("Network", as_index=False)
        ["Download_Speed_Mbps"].mean()
        .sort_values("Download_Speed_Mbps", ascending=False)
    )

    fig_network = px.bar(
        network_download,
        x="Network",
        y="Download_Speed_Mbps",
        color="Network",
        labels={
            "Network": "Network Provider",
            "Download_Speed_Mbps": "Download Speed (Mbps)"
        },
        template="plotly_white"
    )

    fig_network.update_layout(
        margin=dict(l=20, r=20, t=30, b=30)
    )

    # =================================================
    # CHART 3: UPLOAD SPEED BY NETWORK
    # =================================================

    network_upload = (
        filtered_df.groupby("Network", as_index=False)
        ["Upload_Speed_Mbps"].mean()
        .sort_values("Upload_Speed_Mbps", ascending=False)
    )

    fig_upload = px.bar(
        network_upload,
        x="Network",
        y="Upload_Speed_Mbps",
        color="Network",
        labels={
            "Network": "Network Provider",
            "Upload_Speed_Mbps": "Upload Speed (Mbps)"
        },
        template="plotly_white"
    )

    fig_upload.update_layout(
        margin=dict(l=20, r=20, t=30, b=30)
    )

    # =================================================
    # CHART 4: LOADED LATENCY BY TESTING PERIOD
    # =================================================

    period_data = (
        filtered_df.groupby("Period", as_index=False)
        ["Loaded_Latency_ms"].mean()
    )

    fig_latency = px.bar(
        period_data,
        x="Period",
        y="Loaded_Latency_ms",
        color="Loaded_Latency_ms",
        labels={
            "Period": "Testing Period",
            "Loaded_Latency_ms": "Loaded Latency (ms)"
        },
        template="plotly_white"
    )

    fig_latency.update_layout(
        coloraxis_showscale=False,
        margin=dict(l=20, r=20, t=30, b=30)
    )

    # =================================================
    # KEY FINDINGS
    # =================================================

    best_location = (
        filtered_df.groupby("Location")
        ["Download_Speed_Mbps"].mean()
        .idxmax()
    )

    best_location_speed = (
        filtered_df.groupby("Location")
        ["Download_Speed_Mbps"].mean().max()
    )

    best_network = (
        filtered_df.groupby("Network")
        ["Download_Speed_Mbps"].mean()
        .idxmax()
    )

    best_network_speed = (
        filtered_df.groupby("Network")
        ["Download_Speed_Mbps"].mean().max()
    )

    lowest_latency_period = (
        filtered_df.groupby("Period")
        ["Loaded_Latency_ms"].mean()
        .idxmin()
    )

    lowest_period_latency = (
        filtered_df.groupby("Period")
        ["Loaded_Latency_ms"].mean().min()
    )

    below_5 = (
        filtered_df["Download_Speed_Mbps"] < 5
    ).sum()

    below_5_percentage = (
        (below_5 / total_observations) * 100
    )

    findings = html.Ul(
        [
            html.Li(
                f"The average download speed for the selected data "
                f"was {avg_download:.2f} Mbps."
            ),

            html.Li(
                f"{best_location} recorded the highest average "
                f"download speed by location at "
                f"{best_location_speed:.2f} Mbps."
            ),

            html.Li(
                f"{best_network} recorded the highest average "
                f"download speed by network at "
                f"{best_network_speed:.2f} Mbps."
            ),

            html.Li(
                f"{lowest_latency_period} recorded the lowest "
                f"average loaded latency at "
                f"{lowest_period_latency:.2f} ms."
            ),

            html.Li(
                f"{below_5} observations ({below_5_percentage:.1f}%) "
                f"recorded download speeds below 5 Mbps."
            )
        ],
        style={
            "lineHeight": "2",
            "paddingLeft": "25px"
        }
    )

    # =================================================
    # RETURN UPDATED DASHBOARD VALUES
    # =================================================

    return (
        f"{total_observations:,}",
        f"{avg_download:.2f} Mbps",
        f"{avg_upload:.2f} Mbps",
        f"{avg_latency:.2f} ms",

        fig_location,
        fig_network,
        fig_upload,
        fig_latency,

        findings
    )


# =====================================================
# 9. RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8050))

    app.run(
        debug=False,
        host="0.0.0.0",
        port=port
    )
