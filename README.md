<img src="examples/demo_cover.gif" width="100%" alt="pstyle animated cover">

# pstyle — KRoT55 "Terminal" visual identity

One package every portfolio project imports, so every chart reads as **KRoT55** at a glance.

| Element | Spec |
|---|---|
| Frame | terminal window: three dots, title bar `krot55@portfolio: ~/<repo>`, green rim with soft halo |
| Surface | `#07110a` with CRT scanlines and a vignette |
| Header | prompt `krot55@portfolio:~$ <command>` · `> TITLE` in neon with phosphor glow · `# comment` subtitle |
| KPI chips | `[ value  label ]`, value in neon |
| Lines | phosphor glow, optional fade fill, `● name  value` labels at the end |
| Bars | segmented "meter" blocks with glow |
| Footer | `[source: …]  [user: KRoT55]` left · `>K55` tile + `github.com/KRoT55 █` right |
| Type | **JetBrains Mono** everywhere (bundled, SIL OFL) |
| Motion | animated GIF/MP4 covers: command types itself → title flickers on → lines draw → labels pop → cursor blinks |
| Series colors | fixed order, validated for contrast and color-blind separation on the surface; scatter/maps ≤ 3 colors |

<p>
<img src="examples/demo_line.png" width="49%"> <img src="examples/demo_bars.png" width="49%">
</p>

## Install
```bash
pip install "pstyle @ git+https://github.com/KRoT55/pstyle"
# local, before it is on GitHub:
pip install -e G:/AI/4-portfolio/_brand
python -m pstyle.fonts      # once: installs JetBrains Mono for plotly PNG export / browsers
```

## Static cover — matplotlib
```python
import pstyle
fig, ax = pstyle.figure("Temperature, December 2026", "daily mean, °C",
                        source="Open-Meteo", project="weather-dashboard",
                        kpis=[("+9.7°", "warmest"), ("-4.1°", "coldest")])
ax.plot(days, kyiv, label="Kyiv")
pstyle.glow(ax); pstyle.label_ends(ax)
pstyle.save(fig, "reports/figures/cover.png")
```
Bars: `pstyle.bars(ax, labels, values, fmt="${:g}k")`. Fill under one line: `pstyle.gradient_fill(ax, ax.get_lines()[:1])`.

## Animated cover — GIF autoplays in GitHub READMEs
```python
pstyle.animate_lines(days, {"Odesa": odesa, "Kyiv": kyiv},
                     "Temperature, December 2026", "daily mean, °C",
                     source="Open-Meteo", project="weather-dashboard",
                     path="reports/figures/cover.gif")      # or .mp4 (needs ffmpeg)
```
Keep GIFs under ~3 MB: default is 960×540, 20 fps, ~5 s.

## Interactive — plotly
```python
import plotly.express as px, pstyle
pstyle.use()
fig = px.line(df, x="day", y="temp", color="city")
pstyle.glow_plotly(fig)
pstyle.brand(fig, "Temperature, December 2026", "daily mean, °C",
             source="Open-Meteo", project="weather-dashboard", kpis=[("+9.7°", "warmest")])
fig.write_image("cover.png", scale=2); fig.write_html("chart.html")
```

## Rules
- Series take colors in order, never cycled. A 9th series → "Other" or small multiples.
- Scatter plots and maps: at most 3 categorical colors (`palette.SCATTER_MAX`).
- One y-axis. Two measures of different scale → two charts.
- Neon green `#39ff88` is chrome (prompt, title, cursor) — never a data series.
- Status colors (`STATUS`) are for states only.

Demo: `python examples/demo.py`. Handle and tokens: `pstyle/palette.py`.
