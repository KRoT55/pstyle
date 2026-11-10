"""Matplotlib renderer — README covers and static figures in the Terminal style.

    fig, ax = pstyle.figure("Temperature, December 2026", "daily mean, °C",
                            source="Open-Meteo", project="weather-dashboard",
                            kpis=[("+5.8°", "warmest")])
    ax.plot(x, y, label="Kyiv")
    pstyle.glow(ax); pstyle.label_ends(ax)
    pstyle.save(fig, "reports/figures/cover.png")
"""
import logging
from pathlib import Path

import matplotlib as mpl
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
from cycler import cycler
from matplotlib import font_manager
from matplotlib.colors import to_rgba
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

from . import palette as P
from .assets import FONTS, WIN, logo, window

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
for f in FONTS.glob("JetBrainsMono-*.ttf"):
    font_manager.fontManager.addfont(str(f))

MONO = dict(family=P.FONT)
TEXT_GLOW = [pe.withStroke(linewidth=6, foreground=to_rgba(P.NEON, 0.09)),
             pe.withStroke(linewidth=3, foreground=to_rgba(P.NEON, 0.14)), pe.Normal()]

# layout inside the window (figure fractions)
X0 = WIN["x0"] + 0.03
TOP = WIN["y1"] - WIN["bar"]
PLOT_H = TOP - 0.215 - 0.15 - 0.03     # default plot height under the header


def plot_rect(left: float = 0.0, right: float = 0.0, bottom: float = 0.0) -> list[float]:
    """Default plot rectangle with extra margins (long tick labels, axis titles)."""
    x = X0 + 0.035 + left
    return [x, 0.15 + bottom, 0.85 - left - right, PLOT_H - bottom]


def use() -> None:
    mpl.rcParams.update({
        "figure.facecolor": P.PAGE, "axes.facecolor": "none", "savefig.facecolor": P.PAGE,
        "figure.dpi": 100, "savefig.dpi": 200,
        "font.family": P.FONT, "font.size": 10.5, "text.color": P.INK,
        "axes.labelcolor": P.INK2, "axes.labelsize": 10, "axes.edgecolor": P.AXIS,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True, "grid.color": P.GRID,
        "grid.linewidth": 0.8, "grid.linestyle": (0, (1, 3)),
        "xtick.color": P.INK2, "ytick.color": P.INK2, "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5, "xtick.major.size": 0, "ytick.major.size": 0,
        "xtick.major.pad": 7, "ytick.major.pad": 7,
        "axes.prop_cycle": cycler(color=P.SERIES), "lines.linewidth": 2.2,
        "lines.solid_capstyle": "round", "legend.frameon": False,
        "legend.labelcolor": P.INK2, "legend.fontsize": 9.5,
    })


def command_for(title: str, project: str = "") -> str:
    slug = "-".join(title.lower().replace(",", "").split()[:3])
    return f"python -m {project.replace('-', '_') or 'project'}.plot --{slug}"


def figure(title: str, subtitle: str = "", source: str = "", kpis=None,
           project: str = "", command: str | None = None, size=(12, 6.75), rect=None):
    """Terminal-window card. Returns (fig, ax).

    title    -> `> TITLE` in neon with phosphor glow
    subtitle -> `# comment` line
    command  -> prompt line `krot55@portfolio:~$ <command>` (auto from title if None)
    kpis     -> [(value, label), ...] shown as `[ value label ]` chips on the right
    """
    use()
    fig = plt.figure(figsize=size)
    W, H = size
    bg = fig.add_axes([0, 0, 1, 1], zorder=-10)
    bg.imshow(window(int(W * 200), int(H * 200), project), aspect="auto",
              extent=[0, 1, 0, 1], interpolation="bilinear")
    bg.set_axis_off()

    cmd = command if command is not None else command_for(title, project)
    t = fig.text(X0, TOP - 0.055, f"{P.USER}@{P.HOST}:~$ ", fontsize=11, color=P.NEON,
                 fontweight="bold", **MONO)
    n_before = len(fig.texts)
    refs = {"cmd_text": cmd}
    refs["cmd"] = _after(fig, t, cmd, fontsize=11, color=P.INK)
    refs["title"] = fig.text(X0, TOP - 0.135, f"> {title.upper()}", fontsize=21, color=P.NEON,
                             fontweight="bold", path_effects=TEXT_GLOW, **MONO)
    if subtitle:
        fig.text(X0, TOP - 0.185, f"# {subtitle}", fontsize=10.5, color=P.INK2, **MONO)
    if kpis:
        _kpis(fig, kpis)
    refs["header"] = fig.texts[n_before + 1:] + list(fig.patches)
    refs["sig"] = _footer(fig, source)
    fig._pstyle = refs
    ax = fig.add_axes(rect or [X0 + 0.035, 0.15, 0.85, PLOT_H])
    ax.set_facecolor("none")
    for s in ("left", "bottom"):
        ax.spines[s].set_color(P.AXIS)
    return fig, ax


def _after(fig, anchor, text, **kw):
    """Place `text` right after an existing text artist on the same baseline."""
    r = fig.canvas.get_renderer()
    bb = anchor.get_window_extent(r)
    x, y = anchor.get_position()
    return fig.text(x + bb.width / fig.bbox.width, y, text, **MONO, **kw)


def _kpis(fig, kpis):
    """`[ value  label ]` chips, right-aligned; value in neon, label in ink."""
    r = fig.canvas.get_renderer()
    y = TOP - 0.115
    kw = dict(va="center", fontsize=12, fontweight="bold", **MONO)
    right = WIN["x1"] - 0.03

    def width(txt):
        t = fig.text(0, 0, txt, **kw)
        w = t.get_window_extent(r).width / fig.bbox.width
        t.remove()
        return w

    for val, lbl in reversed(kpis):
        parts = [("[ ", P.INK2, False), (val, P.NEON, True), (f"  {lbl} ", P.INK, False),
                 ("]", P.INK2, False)]
        total = width("".join(p[0] for p in parts))
        x = right - total
        for txt, color, glow in parts:
            fig.text(x, y, txt, color=color, path_effects=TEXT_GLOW if glow else None, **kw)
            x += width(txt)
        box = FancyBboxPatch((right - total - 0.008, y - 0.03), total + 0.016, 0.06,
                             transform=fig.transFigure,
                             boxstyle="round,pad=0,rounding_size=0.008",
                             facecolor=to_rgba(P.NEON, 0.04), edgecolor=to_rgba(P.NEON, 0.35),
                             linewidth=1, figure=fig, zorder=-1)
        fig.patches.append(box)
        right -= total + 0.03


def _footer(fig, source):
    y = WIN["y0"] + 0.04
    parts = []
    if source:
        parts.append(f"[source: {source}]")
    parts.append(f"[user: {P.HANDLE}]")
    fig.text(X0, y, "  ".join(parts), fontsize=9, color=P.INK2, va="center", **MONO)
    r = fig.canvas.get_renderer()
    sig = fig.text(WIN["x1"] - 0.03, y, f"{P.SIGNATURE} █", fontsize=9, color=P.INK2,
                   va="center", ha="right", **MONO)
    sw = sig.get_window_extent(r).width / fig.bbox.width
    im = OffsetImage(np.asarray(logo(160)), zoom=0.15)
    fig.add_artist(AnnotationBbox(im, (WIN["x1"] - 0.03 - sw - 0.022, y),
                                  xycoords="figure fraction", frameon=False))
    return sig


def glow(ax, lines=None, layers: int = 7, spread: float = 1.7, alpha: float = 0.045):
    """Phosphor glow under each line."""
    for ln in lines or [l for l in ax.get_lines() if not l.get_label().startswith("_")]:
        x, y = ln.get_data()
        for i in range(1, layers + 1):
            ax.plot(x, y, color=ln.get_color(), linewidth=ln.get_linewidth() + spread * i,
                    alpha=alpha, solid_capstyle="round", zorder=ln.get_zorder() - 0.1,
                    label="_glow", drawstyle=ln.get_drawstyle())


def gradient_fill(ax, lines=None, alpha: float = 0.16):
    """Fading fill under each line (use on 1–2 series, not on every line)."""
    ylim = ax.get_ylim()
    for ln in lines or [l for l in ax.get_lines() if not l.get_label().startswith("_")]:
        x, y = map(np.asarray, ln.get_data())
        rgba = np.zeros((256, 1, 4))
        rgba[..., :3] = to_rgba(ln.get_color())[:3]
        rgba[..., 3] = np.linspace(alpha, 0, 256)[:, None]
        im = ax.imshow(rgba, aspect="auto", zorder=1, extent=[x.min(), x.max(), ylim[0], y.max()])
        poly = Polygon(np.column_stack([np.r_[x[0], x, x[-1]], np.r_[ylim[0], y, ylim[0]]]),
                       closed=True, transform=ax.transData, facecolor="none")
        ax.add_patch(poly)
        im.set_clip_path(poly)
    ax.set_ylim(ylim)


def label_ends(ax, fmt="{:.1f}", lines=None, min_gap_pt: float = 13):
    """`● name  value` at the end of each line (direct labels, no legend needed).
    Labels are nudged apart vertically so close line ends never overlap."""
    lines = lines or [l for l in ax.get_lines() if not l.get_label().startswith("_")]
    if not lines:
        return
    fig = ax.figure
    ends = []
    for ln in lines:
        x, y = ln.get_data()
        ax.scatter([x[-1]], [y[-1]], s=46, color=ln.get_color(), edgecolor=P.SURFACE,
                   linewidth=2, zorder=10)
        ends.append((ln, x[-1], y[-1]))
    # positions in points, push apart top-down
    to_pt = lambda yv: ax.transData.transform((0, yv))[1] * 72 / fig.dpi
    order = sorted(ends, key=lambda e: -e[2])
    placed = []
    for ln, xe, ye in order:
        p = to_pt(ye)
        if placed and placed[-1] - p < min_gap_pt:
            p = placed[-1] - min_gap_pt
        placed.append(p)
    for (ln, xe, ye), p in zip(order, placed):
        dy = p - to_pt(ye)
        ax.annotate(f"{ln.get_label()}  {fmt.format(ye)}", (xe, ye), xytext=(9, dy),
                    textcoords="offset points", va="center", fontsize=9.5, color=P.INK,
                    fontweight="bold", **MONO)


def bars(ax, labels, values, color=None, segments: int = 18, gap: float = 0.22, width=0.6,
         fmt="{:g}", show_values: bool = True):
    """Segmented 'block' bars, like a terminal meter: ▇▇▇▇ with gaps."""
    color = color or P.SERIES[0]
    vmax = max(values) * 1.15
    seg_h = vmax / segments
    for i, v in enumerate(values):
        full = v / seg_h
        k = 0
        while k < full:
            h = seg_h * (1 - gap) * min(1, full - k)
            a = 0.55 + 0.45 * (k / max(1, full))
            ax.add_patch(Rectangle((i - width / 2, k * seg_h), width, h, facecolor=color,
                                   alpha=a, edgecolor="none", zorder=3))
            k += 1
        for j in range(1, 5):  # glow
            ax.add_patch(Rectangle((i - width / 2 - .02 * j, 0), width + .04 * j, v + seg_h * .1 * j,
                                   facecolor=color, alpha=0.025, edgecolor="none", zorder=2))
        if show_values:
            ax.text(i, v + seg_h * 0.5, fmt.format(v), ha="center", va="bottom", fontsize=10.5,
                    color=P.INK, fontweight="bold", **MONO)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_xlim(-0.6, len(labels) - 0.4)
    ax.set_ylim(0, vmax)
    ax.grid(axis="x", visible=False)


def save(fig, path, dpi: int = 200) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
