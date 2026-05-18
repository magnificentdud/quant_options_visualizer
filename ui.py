# ui.py
import webbrowser
from typing import List

import numpy as np
import plotly.graph_objs as go
from plotly.subplots import make_subplots

from dash import Dash, dcc, html, Input, Output, State, dash_table

from strategy import (
    OptionLeg,
    PRESETS,
    legs_to_dicts,
    total_pnl_and_greeks,
    total_pnl_surface,
)


MAX_LEGS = 6


def make_app() -> Dash:
    app = Dash(__name__, title="Options Greeks Visualizer")

    dark_bg = "#111111"
    dark_panel = "#1e1e1e"
    accent = "#4caf50"

    app.layout = html.Div(
        style={"backgroundColor": dark_bg, "color": "white", "height": "100vh"},
        children=[
            # Greeks summary bar
            html.Div(
                id="summary-bar",
                style={
                    "padding": "8px 16px",
                    "borderBottom": "1px solid #333",
                    "display": "flex",
                    "justifyContent": "space-between",
                    "fontFamily": "monospace",
                    "fontSize": "14px",
                },
                children=[
                    html.Span("Δ: 0.00"),
                    html.Span("Γ: 0.00"),
                    html.Span("Vega: 0.00"),
                    html.Span("Theta (1d): 0.00"),
                    html.Span("Est. P&L (1d): 0.00"),
                ],
            ),
            html.Div(
                style={"display": "flex", "height": "calc(100vh - 40px)"},
                children=[
                    # Left sidebar
                    html.Div(
                        style={
                            "width": "28%",
                            "backgroundColor": dark_panel,
                            "padding": "10px",
                            "overflowY": "auto",
                        },
                        children=[
                            html.H3("Strategy Builder", style={"marginTop": 0}),
                            html.Div(
                                [
                                    html.Div("Presets:", style={"marginBottom": "4px"}),
                                    html.Div(
                                        [
                                            html.Button(
                                                name,
                                                id={"type": "preset-btn", "index": name},
                                                n_clicks=0,
                                                style={
                                                    "margin": "2px",
                                                    "fontSize": "11px",
                                                    "backgroundColor": "#333",
                                                    "color": "white",
                                                    "border": "1px solid #555",
                                                },
                                            )
                                            for name in PRESETS.keys()
                                        ],
                                        style={"display": "flex", "flexWrap": "wrap"},
                                    ),
                                ]
                            ),
                            html.Hr(style={"borderColor": "#333"}),
                            html.Div("Legs (max 6):", style={"marginBottom": "4px"}),
                            dash_table.DataTable(
                                id="legs-table",
                                columns=[
                                    {
                                        "name": "Type",
                                        "id": "leg_type",
                                        "presentation": "dropdown",
                                    },
                                    {
                                        "name": "Position",
                                        "id": "position",
                                        "presentation": "dropdown",
                                    },
                                    {"name": "Strike", "id": "strike", "type": "numeric"},
                                    {
                                        "name": "Expiry (days)",
                                        "id": "expiry_days",
                                        "type": "numeric",
                                    },
                                    {
                                        "name": "Qty",
                                        "id": "quantity",
                                        "type": "numeric",
                                    },
                                ],
                                data=legs_to_dicts(PRESETS["Straddle"]()),
                                editable=True,
                                row_deletable=True,
                                style_header={
                                    "backgroundColor": "#222",
                                    "color": "white",
                                    "fontWeight": "bold",
                                },
                                style_cell={
                                    "backgroundColor": "#111",
                                    "color": "white",
                                    "border": "1px solid #333",
                                    "fontSize": "11px",
                                },
                                dropdown={
                                    "leg_type": {
                                        "options": [
                                            {"label": "Call", "value": "Call"},
                                            {"label": "Put", "value": "Put"},
                                        ]
                                    },
                                    "position": {
                                        "options": [
                                            {"label": "Long", "value": "Long"},
                                            {"label": "Short", "value": "Short"},
                                        ]
                                    },
                                },
                            ),
                            html.Button(
                                "Add Leg",
                                id="add-leg-btn",
                                n_clicks=0,
                                style={
                                    "marginTop": "6px",
                                    "fontSize": "11px",
                                    "backgroundColor": "#333",
                                    "color": "white",
                                    "border": "1px solid #555",
                                },
                            ),
                            html.Hr(style={"borderColor": "#333"}),
                            html.H3("Market Parameters"),
                            html.Div(
                                [
                                    html.Label("Spot Price"),
                                    dcc.Slider(
                                        id="spot-slider",
                                        min=10,
                                        max=300,
                                        step=1,
                                        value=100,
                                        tooltip={"placement": "bottom"},
                                    ),
                                    dcc.Input(
                                        id="spot-input",
                                        type="number",
                                        value=100,
                                        style={"width": "80px", "marginTop": "4px"},
                                    ),
                                ],
                                style={"marginBottom": "10px"},
                            ),
                            html.Div(
                                [
                                    html.Label("Implied Volatility (%)"),
                                    dcc.Slider(
                                        id="iv-slider",
                                        min=1,
                                        max=200,
                                        step=1,
                                        value=20,
                                        tooltip={"placement": "bottom"},
                                    ),
                                    dcc.Input(
                                        id="iv-input",
                                        type="number",
                                        value=20,
                                        style={"width": "80px", "marginTop": "4px"},
                                    ),
                                ],
                                style={"marginBottom": "10px"},
                            ),
                            html.Div(
                                [
                                    html.Label("Risk-free Rate (%)"),
                                    dcc.Slider(
                                        id="r-slider",
                                        min=-5,
                                        max=15,
                                        step=0.25,
                                        value=5,
                                        tooltip={"placement": "bottom"},
                                    ),
                                    dcc.Input(
                                        id="r-input",
                                        type="number",
                                        value=5,
                                        style={"width": "80px", "marginTop": "4px"},
                                    ),
                                ],
                                style={"marginBottom": "10px"},
                            ),
                            html.Div(
                                [
                                    html.Label("Days to Expiry Override"),
                                    dcc.Slider(
                                        id="dte-slider",
                                        min=1,
                                        max=365,
                                        step=1,
                                        value=30,
                                        tooltip={"placement": "bottom"},
                                    ),
                                ],
                                style={"marginBottom": "10px"},
                            ),
                        ],
                    ),
                    # Right main area
                    html.Div(
                        style={
                            "flex": 1,
                            "padding": "10px",
                            "overflow": "auto",
                        },
                        children=[
                            dcc.Tabs(
                                id="main-tabs",
                                value="tab-pnl",
                                children=[
                                    dcc.Tab(
                                        label="P&L Profile",
                                        value="tab-pnl",
                                        style={"backgroundColor": "#222", "color": "white"},
                                        selected_style={
                                            "backgroundColor": "#333",
                                            "color": "white",
                                        },
                                    ),
                                    dcc.Tab(
                                        label="Greeks",
                                        value="tab-greeks",
                                        style={"backgroundColor": "#222", "color": "white"},
                                        selected_style={
                                            "backgroundColor": "#333",
                                            "color": "white",
                                        },
                                    ),
                                    dcc.Tab(
                                        label="3D P&L Surface",
                                        value="tab-surface",
                                        style={"backgroundColor": "#222", "color": "white"},
                                        selected_style={
                                            "backgroundColor": "#333",
                                            "color": "white",
                                        },
                                    ),
                                ],
                            ),
                            html.Div(id="tab-content"),
                        ],
                    ),
                ],
            ),
        ],
    )

    # Sync sliders and inputs
    @app.callback(
        Output("spot-slider", "value"),
        Output("spot-input", "value"),
        Input("spot-slider", "value"),
        Input("spot-input", "value"),
    )
    def sync_spot(slider_val, input_val):
        ctx = dash.callback_context  # type: ignore
        if not ctx.triggered:
            return slider_val, slider_val
        trig = ctx.triggered[0]["prop_id"].split(".")[0]
        if trig == "spot-slider":
            return slider_val, slider_val
        else:
            v = input_val or 100
            v = max(1, min(1000, v))
            return v, v

    @app.callback(
        Output("iv-slider", "value"),
        Output("iv-input", "value"),
        Input("iv-slider", "value"),
        Input("iv-input", "value"),
    )
    def sync_iv(slider_val, input_val):
        ctx = dash.callback_context  # type: ignore
        if not ctx.triggered:
            return slider_val, slider_val
        trig = ctx.triggered[0]["prop_id"].split(".")[0]
        if trig == "iv-slider":
            return slider_val, slider_val
        else:
            v = input_val or 20
            v = max(1, min(500, v))
            return v, v

    @app.callback(
        Output("r-slider", "value"),
        Output("r-input", "value"),
        Input("r-slider", "value"),
        Input("r-input", "value"),
    )
    def sync_r(slider_val, input_val):
        ctx = dash.callback_context  # type: ignore
        if not ctx.triggered:
            return slider_val, slider_val
        trig = ctx.triggered[0]["prop_id"].split(".")[0]
        if trig == "r-slider":
            return slider_val, slider_val
        else:
            v = input_val or 5
            v = max(-20, min(50, v))
            return v, v

    # Preset buttons → legs table
    @app.callback(
        Output("legs-table", "data"),
        [Input({"type": "preset-btn", "index": name}, "n_clicks") for name in PRESETS.keys()],
        State("spot-slider", "value"),
        State("dte-slider", "value"),
        prevent_initial_call=True,
    )
    def apply_preset(*args):
        *clicks, spot, dte = args
        ctx = dash.callback_context  # type: ignore
        if not ctx.triggered:
            return dash.no_update
        trig = ctx.triggered[0]["prop_id"].split(".")[0]
        # trig is like {"type":"preset-btn","index":"Long Call"}
        import json

        trig_obj = json.loads(trig)
        name = trig_obj["index"]
        legs = PRESETS[name](spot=spot, days=dte)
        return legs_to_dicts(legs)

    # Add leg button
    @app.callback(
        Output("legs-table", "data", allow_duplicate=True),
        Input("add-leg-btn", "n_clicks"),
        State("legs-table", "data"),
        prevent_initial_call=True,
    )
    def add_leg(n_clicks, rows):
        if n_clicks is None or n_clicks == 0:
            return rows
        if len(rows) >= MAX_LEGS:
            return rows
        rows.append(
            {
                "leg_type": "Call",
                "position": "Long",
                "strike": 100,
                "expiry_days": 30,
                "quantity": 1,
            }
        )
        return rows

    def parse_legs(rows) -> List[OptionLeg]:
        legs = []
        for r in rows:
            try:
                legs.append(
                    OptionLeg(
                        leg_type=r.get("leg_type", "Call"),
                        position=r.get("position", "Long"),
                        strike=float(r.get("strike", 100)),
                        expiry_days=int(r.get("expiry_days", 30)),
                        quantity=int(r.get("quantity", 1)),
                    )
                )
            except Exception:
                continue
        return legs[:MAX_LEGS]

    # Main charts + summary bar
    @app.callback(
        Output("tab-content", "children"),
        Output("summary-bar", "children"),
        Input("main-tabs", "value"),
        State("legs-table", "data"),
        State("spot-slider", "value"),
        State("iv-slider", "value"),
        State("r-slider", "value"),
        State("dte-slider", "value"),
    )
    def update_main(tab, rows, spot, iv_pct, r_pct, dte_override):
        legs = parse_legs(rows)
        if not legs:
            return html.Div("No legs defined."), [
                html.Span("Δ: 0.00"),
                html.Span("Γ: 0.00"),
                html.Span("Vega: 0.00"),
                html.Span("Theta (1d): 0.00"),
                html.Span("Est. P&L (1d): 0.00"),
            ]

        S0 = float(spot)
        iv = float(iv_pct) / 100.0
        r = float(r_pct) / 100.0
        T_years = float(dte_override) / 365.0

        S_min = S0 * 0.7
        S_max = S0 * 1.3
        S_grid = np.linspace(S_min, S_max, 201)

        res = total_pnl_and_greeks(legs, S_grid, T_years, r, iv)

        # Greeks summary at current spot index
        idx0 = np.argmin(np.abs(S_grid - S0))
        delta0 = res["delta"][idx0]
        gamma0 = res["gamma"][idx0]
        vega0 = res["vega"][idx0]
        theta0_daily = res["theta"][idx0] / 365.0

        # 1-day P&L estimate: delta*dS + 0.5*gamma*dS^2 + theta_daily
        dS = S0 * 0.01  # 1% move
        est_pnl_1d = delta0 * dS + 0.5 * gamma0 * dS ** 2 + theta0_daily

        summary_children = [
            html.Span(f"Δ: {delta0: .2f}"),
            html.Span(f"Γ: {gamma0: .4f}"),
            html.Span(f"Vega: {vega0: .2f}"),
            html.Span(f"Theta (1d): {theta0_daily: .2f}"),
            html.Span(f"Est. P&L (1d): {est_pnl_1d: .2f}"),
        ]

        if tab == "tab-pnl":
            fig = go.Figure()
            # Individual legs
            for pnl in res["leg_pnls"]:
                fig.add_trace(
                    go.Scatter(
                        x=S_grid,
                        y=pnl,
                        mode="lines",
                        line=dict(color="rgba(200,200,200,0.4)", dash="dash"),
                        showlegend=False,
                    )
                )
            # Total
            fig.add_trace(
                go.Scatter(
                    x=S_grid,
                    y=res["total_pnl"],
                    mode="lines",
                    line=dict(color="#4caf50", width=3),
                    name="Total P&L",
                )
            )

            # Breakeven points
            pnl = res["total_pnl"]
            sign_changes = np.where(np.diff(np.sign(pnl)) != 0)[0]
            for idx in sign_changes:
                x0 = S_grid[idx]
                x1 = S_grid[idx + 1]
                y0 = pnl[idx]
                y1 = pnl[idx + 1]
                if y1 != y0:
                    be = x0 - y0 * (x1 - x0) / (y1 - y0)
                    fig.add_vline(
                        x=be,
                        line=dict(color="#888", dash="dash"),
                        annotation_text="BE",
                        annotation_position="top",
                    )

            # Current spot
            fig.add_vline(
                x=S0,
                line=dict(color="#ff9800", dash="dot"),
                annotation_text="Spot",
                annotation_position="top",
            )

            # Max profit/loss annotations
            max_profit = np.max(pnl)
            max_loss = np.min(pnl)
            fig.add_annotation(
                x=S_grid[np.argmax(pnl)],
                y=max_profit,
                text=f"Max Profit: {max_profit:,.0f}",
                showarrow=True,
                arrowhead=1,
                font=dict(color="white"),
            )
            fig.add_annotation(
                x=S_grid[np.argmin(pnl)],
                y=max_loss,
                text=f"Max Loss: {max_loss:,.0f}",
                showarrow=True,
                arrowhead=1,
                font=dict(color="white"),
            )

            fig.update_layout(
                template="plotly_dark",
                margin=dict(l=40, r=20, t=40, b=40),
                xaxis_title="Spot Price",
                yaxis_title="P&L ($)",
                paper_bgcolor="#111111",
                plot_bgcolor="#111111",
            )

            return dcc.Graph(figure=fig, style={"height": "100%"}), summary_children

        elif tab == "tab-greeks":
            fig = make_subplots(
                rows=2,
                cols=2,
                subplot_titles=("Delta", "Gamma", "Vega", "Theta (daily)"),
            )

            fig.add_trace(
                go.Scatter(
                    x=S_grid,
                    y=res["delta"],
                    mode="lines",
                    line=dict(color="#4caf50"),
                    name="Delta",
                ),
                row=1,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=S_grid,
                    y=res["gamma"],
                    mode="lines",
                    line=dict(color="#ff9800"),
                    name="Gamma",
                ),
                row=1,
                col=2,
            )
            fig.add_trace(
                go.Scatter(
                    x=S_grid,
                    y=res["vega"],
                    mode="lines",
                    line=dict(color="#03a9f4"),
                    name="Vega",
                ),
                row=2,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=S_grid,
                    y=res["theta"] / 365.0,
                    mode="lines",
                    line=dict(color="#e91e63"),
                    name="Theta (daily)",
                ),
                row=2,
                col=2,
            )

            for i in range(1, 3):
                for j in range(1, 3):
                    fig.update_xaxes(title_text="Spot Price", row=i, col=j)

            fig.update_yaxes(title_text="Delta", row=1, col=1)
            fig.update_yaxes(title_text="Gamma", row=1, col=2)
            fig.update_yaxes(title_text="Vega", row=2, col=1)
            fig.update_yaxes(title_text="Theta (daily)", row=2, col=2)

            fig.update_layout(
                template="plotly_dark",
                margin=dict(l=40, r=20, t=40, b=40),
                paper_bgcolor="#111111",
                plot_bgcolor="#111111",
                showlegend=False,
            )

            return dcc.Graph(figure=fig, style={"height": "100%"}), summary_children

        else:  # tab-surface
            T_days_grid = np.linspace(dte_override, 1, 40)
            Z = total_pnl_surface(legs, S_grid, T_days_grid, r, iv)

            surface = go.Surface(
                x=S_grid,
                y=T_days_grid,
                z=Z,
                colorscale=[
                    [0.0, "#b71c1c"],
                    [0.5, "#424242"],
                    [1.0, "#1b5e20"],
                ],
                colorbar=dict(title="P&L"),
            )

            fig = go.Figure(data=[surface])
            fig.update_layout(
                template="plotly_dark",
                margin=dict(l=40, r=20, t=40, b=40),
                scene=dict(
                    xaxis_title="Spot Price",
                    yaxis_title="Days to Expiry",
                    zaxis_title="P&L ($)",
                    bgcolor="#111111",
                ),
                paper_bgcolor="#111111",
            )

            return dcc.Graph(figure=fig, style={"height": "100%"}), summary_children

    return app


def run_app():
    app = make_app()
    url = "http://127.0.0.1:8050/"
    print(f"Options Greeks Visualizer running at {url}")
    webbrowser.open(url)
    app.run_server(debug=False, host="127.0.0.1", port=8050)


if __name__ == "__main__":
    run_app()
