"""pstyle — KRoT55 'Terminal' visual identity for matplotlib and plotly.

Static cover:
    fig, ax = pstyle.figure("Title", "comment", source="...", project="repo-name",
                            kpis=[("42", "label")])
    ax.plot(x, y, label="Kyiv"); pstyle.glow(ax); pstyle.label_ends(ax)
    pstyle.save(fig, "reports/figures/cover.png")

Animated cover (GIF autoplays in GitHub READMEs):
    pstyle.animate_lines(x, {"Kyiv": y}, "Title", path="reports/figures/cover.gif")

Interactive:
    pstyle.use(); fig = px.line(...); pstyle.glow_plotly(fig)
    pstyle.brand(fig, "Title", source="...", project="repo-name")
"""
from . import palette
from .animate import animate_lines
from .fonts import install_fonts
from .mpl_theme import bars, figure, glow, gradient_fill, label_ends, plot_rect, save
from .mpl_theme import use as _use_mpl
from .palette import SERIES, SEQUENTIAL, STATUS
from .plotly_theme import brand, glow_plotly
from .plotly_theme import use as _use_plotly

__version__ = "0.3.0"


def use() -> None:
    _use_plotly()
    _use_mpl()
