"""Style demo: static line, bars, plotly, animated GIF (synthetic data, demo only)."""
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

import pstyle

out = Path(__file__).parent
rng = np.random.default_rng(7)
days = np.arange(1, 31)
temps = {n: b + 4 * np.sin(days / 5) + rng.normal(0, .5, 30)
         for n, b in [("Odesa", 5), ("Kyiv", 2), ("Lviv", 0)]}
KPIS = [("+9.7°", "warmest"), ("-4.1°", "coldest")]

# 1. static line
fig, ax = pstyle.figure("Temperature, December 2026", "daily mean, °C · demo data",
                        source="synthetic", project="weather-dashboard", kpis=KPIS)
for name, y in temps.items():
    ax.plot(days, y, label=name)
ax.set_xlim(1, 34)
pstyle.glow(ax)
pstyle.gradient_fill(ax, ax.get_lines()[:1])
pstyle.label_ends(ax)
ax.set_xlabel("day of month")
pstyle.save(fig, out / "demo_line.png")

# 2. block bars
fig, ax = pstyle.figure("Median data science salary", "USD k per year, by role · demo data",
                        source="synthetic", project="ds-salaries", kpis=[("$142k", "top role")])
pstyle.bars(ax, ["ML Eng", "Data Sci", "Analyst", "BI Dev", "Data Eng"], [142, 128, 84, 96, 131],
            fmt="${:g}k")
pstyle.save(fig, out / "demo_bars.png")

# 3. plotly
pstyle.use()
f = go.Figure()
for name, y in list(temps.items())[:2]:
    f.add_scatter(x=days, y=y, name=name, mode="lines")
pstyle.glow_plotly(f)
pstyle.brand(f, "Temperature, December 2026", "daily mean, °C · demo data", source="synthetic",
             project="weather-dashboard", kpis=[("+9.7°", "warmest")])
f.write_image(out / "demo_plotly.png", scale=2)
f.write_html(out / "demo_plotly.html", include_plotlyjs="cdn")

# 4. animated cover
pstyle.animate_lines(days, temps, "Temperature, December 2026", "daily mean, °C · demo data",
                     source="synthetic", project="weather-dashboard", kpis=KPIS,
                     path=out / "demo_cover.gif")
print("ok")
