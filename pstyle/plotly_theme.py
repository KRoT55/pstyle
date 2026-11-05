"""Plotly renderer — interactive charts and dashboards in the Terminal style.

    pstyle.use()
    fig = px.line(df, x="day", y="temp", color="city")
    pstyle.glow_plotly(fig)
    pstyle.brand(fig, "Temperature, December 2026", "daily mean, °C",
                 source="Open-Meteo", project="weather-dashboard", kpis=[("+5.8°", "warmest")])
"""
import plotly.graph_objects as go
import plotly.io as pio

from . import palette as P
from .assets import WIN, logo, to_data_uri, window

W, H = 1200, 675
MARGIN = dict(l=95, r=70, t=200, b=125)


def _rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def _template() -> go.layout.Template:
    axis = dict(gridcolor=P.GRID, griddash="dot", gridwidth=1, linecolor=P.AXIS, zeroline=False,
                tickfont=dict(color=P.INK2, size=12, family=P.FONT),
                title=dict(font=dict(color=P.INK2, size=12, family=P.FONT)),
                ticks="", automargin=True)
    return go.layout.Template(
        layout=dict(
            font=dict(family=P.FONT, color=P.INK, size=13),
            paper_bgcolor=P.PAGE, plot_bgcolor="rgba(0,0,0,0)", colorway=P.SERIES,
            colorscale=dict(sequential=[[i / (len(P.SEQUENTIAL) - 1), c]
                                        for i, c in enumerate(P.SEQUENTIAL)]),
            margin=MARGIN, width=W, height=H,
            xaxis={**axis, "showline": True}, yaxis={**axis, "showline": True},
            legend=dict(orientation="h", y=-0.1, x=0, xanchor="left", yanchor="top",
                        font=dict(color=P.INK2, size=12), bgcolor="rgba(0,0,0,0)"),
            hoverlabel=dict(bgcolor=P.TITLEBAR, bordercolor=P.BORDER,
                            font=dict(family=P.FONT, color=P.INK)),
            hovermode="x unified", bargap=0.35,
        ),
        data=dict(
            scatter=[go.Scatter(line=dict(width=2.6), marker=dict(size=7))],
            bar=[go.Bar(marker=dict(line=dict(width=0)))],
        ),
    )


pio.templates["krot55_terminal"] = _template()


def use() -> None:
    pio.templates.default = "krot55_terminal"


def brand(fig: go.Figure, title: str, subtitle: str = "", source: str = "", kpis=None,
          project: str = "", command: str | None = None, width: int = W,
          height: int = H) -> go.Figure:
    from .mpl_theme import command_for
    m = fig.layout.margin
    l = m.l if m.l is not None else MARGIN["l"]
    r = m.r if m.r is not None else MARGIN["r"]
    t = m.t if m.t is not None else MARGIN["t"]
    b = m.b if m.b is not None else MARGIN["b"]
    pw, ph = width - l - r, height - t - b
    fx = lambda px: (px - l) / pw
    fy = lambda py: 1 - (py - t) / ph
    fig.update_layout(width=width, height=height, margin=dict(l=l, r=r, t=t, b=b))

    def note(text, x, y, size=12, color=P.INK, anchor="left", **kw):
        fig.add_annotation(text=text, xref="paper", yref="paper", x=fx(x), y=fy(y),
                           xanchor=anchor, yanchor="middle", showarrow=False,
                           font=dict(size=size, color=color, family=P.FONT), **kw)

    fig.update_layout(images=[
        dict(source=to_data_uri(window(width * 2, height * 2, project)), xref="paper",
             yref="paper", x=fx(0), y=fy(0), sizex=width / pw, sizey=height / ph,
             sizing="stretch", layer="below", xanchor="left", yanchor="top"),
    ])
    x0 = width * (WIN["x0"] + 0.03)
    top = height * (1 - WIN["y1"] + WIN["bar"])
    cmd = command if command is not None else command_for(title, project)
    note(f"<b><span style='color:{P.NEON}'>{P.USER}@{P.HOST}:~$</span></b> {cmd}", x0, top + 36, 13)
    note(f"<b>&gt; {title.upper()}</b>", x0, top + 88, 25, P.NEON)
    if subtitle:
        note(f"# {subtitle}", x0, top + 124, 13, P.INK2)
    if kpis:
        x = width * (WIN["x1"] - 0.03)
        for val, lbl in reversed(kpis):
            note(f"<b><span style='color:{P.NEON}'>{val}</span>  {lbl}</b>", x, top + 76, 14,
                 anchor="right", bgcolor=_rgba(P.NEON, 0.04), bordercolor=_rgba(P.NEON, 0.35),
                 borderwidth=1, borderpad=9)
            x -= 9 * (len(val) + len(lbl) + 2) + 50
    fy_foot = height * (1 - WIN["y0"]) - 28
    parts = ([f"[source: {source}]"] if source else []) + [f"[user: {P.HANDLE}]"]
    note("  ".join(parts), x0, fy_foot, 11, P.INK2)
    note(f"{P.SIGNATURE} █", width * (WIN["x1"] - 0.03), fy_foot, 11, P.INK2, anchor="right")
    fig.add_layout_image(dict(source=to_data_uri(logo(160)), xref="paper", yref="paper",
                              x=fx(width * (WIN["x1"] - 0.03) - 168), y=fy(fy_foot),
                              sizex=24 / pw, sizey=24 / ph, xanchor="center", yanchor="middle",
                              layer="above"))
    return fig


def glow_plotly(fig: go.Figure, layers: int = 5) -> go.Figure:
    """Phosphor glow under every line trace."""
    glows = []
    for i, tr in enumerate([t for t in fig.data if t.type == "scatter"]):
        c = tr.line.color if tr.line and tr.line.color else P.SERIES[i % len(P.SERIES)]
        tr.line.color = c
        for k in range(1, layers + 1):
            glows.append(go.Scatter(x=tr.x, y=tr.y, mode="lines", hoverinfo="skip",
                                    showlegend=False, line=dict(color=_rgba(c, 0.07),
                                                                width=2.6 + 4 * k,
                                                                shape=tr.line.shape)))
    n0 = len(fig.data)
    fig.add_traces(glows)
    fig.data = tuple(fig.data[n0:]) + tuple(fig.data[:n0])
    return fig
