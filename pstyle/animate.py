"""Animated covers (GIF / MP4) in the Terminal style. GitHub READMEs autoplay GIFs.

    pstyle.animate_lines(days, {"Kyiv": kyiv, "Lviv": lviv},
                         "Temperature, December 2026", "daily mean, °C",
                         source="Open-Meteo", project="weather-dashboard",
                         path="reports/figures/cover.gif")

Sequence: the command types itself → title appears → lines draw left to right
with glow → end labels pop in → cursor blinks.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation, PillowWriter

from . import palette as P
from .mpl_theme import MONO, figure


def animate_lines(x, series: dict, title: str, subtitle: str = "", source: str = "",
                  kpis=None, project: str = "", path="cover.gif", fps: int = 20,
                  draw_seconds: float = 2.6, hold_seconds: float = 2.0, dpi: int = 80,
                  fmt="{:.1f}", glow_layers: int = 6, styles: dict | None = None,
                  setup=None, command: str | None = None):
    """styles: optional per-series kwargs, e.g. {"Normal": {"ls": "--", "color": "#e24d8b"}}.
    setup:  optional callback setup(ax) for static extras (bands, tick labels)."""
    fig, ax = figure(title, subtitle, source, kpis, project, command=command)
    refs = fig._pstyle
    x = np.asarray(x)
    lines, glows, ends, labels = [], [], [], []
    styles = styles or {}
    for (name, y), c in zip(series.items(), P.SERIES):
        y = np.asarray(y)
        st = {"color": c, "lw": 2.2, **styles.get(name, {})}
        c = st["color"]
        ln, = ax.plot([], [], zorder=3, **st)
        lines.append((ln, y))
        glows.append([ax.plot([], [], color=c, lw=st["lw"] + 1.7 * k, alpha=0.045, zorder=2)[0]
                      for k in range(1, glow_layers + 1)])
        ends.append(ax.scatter([x[-1]], [y[-1]], s=46, color=c, edgecolor=P.SURFACE,
                               linewidth=2, zorder=10, alpha=0))
        labels.append(ax.annotate(f"{name}  {fmt.format(y[-1])}", (x[-1], y[-1]), xytext=(9, 0),
                                  textcoords="offset points", va="center", fontsize=9.5,
                                  color=P.INK, fontweight="bold", alpha=0, **MONO))
    ys = np.concatenate([y for _, y in lines])
    pad = (ys.max() - ys.min()) * 0.08
    ax.set_xlim(x.min(), x.max() + (x.max() - x.min()) * 0.12)
    ax.set_ylim(ys.min() - pad, ys.max() + pad)
    if setup:
        setup(ax)

    cmd = refs["cmd_text"]
    sig_text = refs["sig"].get_text().rstrip("█").rstrip()
    t_type = max(8, len(cmd) // 2)                # frames to type the command
    t_title = 6
    t_draw = int(draw_seconds * fps)
    t_hold = int(hold_seconds * fps)
    total = t_type + t_title + t_draw + t_hold
    def show(on, flicker=False):
        refs["title"].set_visible(on and not flicker)
        for a in refs["header"]:
            a.set_visible(on)

    show(False)

    def frame(i):
        blink = "█" if (i // (fps // 3)) % 2 == 0 else " "
        if i < t_type:
            n = int(len(cmd) * (i + 1) / t_type)
            refs["cmd"].set_text(cmd[:n] + "█")
        else:
            refs["cmd"].set_text(cmd)
        if t_type <= i < t_type + t_title:
            show(True, flicker=(i - t_type) in (1, 3))   # CRT flicker on appear
        elif i >= t_type + t_title:
            show(True)
        else:
            show(False)
        if i >= t_type + t_title:
            p = min(1, (i - t_type - t_title + 1) / t_draw)
            p = 1 - (1 - p) ** 2.2                     # ease-out
            n = max(2, int(round(p * len(x))))
            for (ln, y), gl in zip(lines, glows):
                ln.set_data(x[:n], y[:n])
                for g in gl:
                    g.set_data(x[:n], y[:n])
            done = i >= t_type + t_title + t_draw
            for e, lb in zip(ends, labels):
                e.set_alpha(1 if done else 0)
                lb.set_alpha(1 if done else 0)
        refs["sig"].set_text(f"{sig_text} {blink}")
        return []

    anim = FuncAnimation(fig, frame, frames=total, interval=1000 / fps, blit=False)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = FFMpegWriter(fps=fps, bitrate=2400) if path.suffix == ".mp4" else PillowWriter(fps=fps)
    anim.save(path, writer=writer, dpi=dpi)
    plt.close(fig)
    return path
