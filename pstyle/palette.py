"""KRoT55 'Terminal' design tokens. Change colors here and nowhere else.

SERIES order was checked with a palette validator on the terminal surface:
lightness band, chroma, color-blind (protan/deutan) separation of neighbours,
normal-vision separation and contrast all pass. The first three also pass for
all pairs, so scatter plots and maps may use up to 3 colors. Do not reorder.
"""

HANDLE = "KRoT55"
USER = "krot55"
HOST = "portfolio"
SIGNATURE = "github.com/KRoT55"

# Surfaces
PAGE = "#030805"            # outside the terminal window
SURFACE = "#07110a"         # terminal background (charts render here)
TITLEBAR = "#0c1a11"
SCANLINE = "#0b1a10"
BORDER = "#1f6b3a"

# Ink — terminal phosphor greens (text and chrome, never data)
NEON = "#39ff88"            # prompt, title, cursor
INK = "#d7ffe4"             # values, labels
INK2 = "#5fae7a"            # axes, comments, footer
GRID = "#123a1f"
AXIS = "#1f6b3a"

# Data series — validated order (see docstring)
SERIES = ["#0aac23", "#e24d8b", "#338ced", "#e76624",
          "#00a888", "#d28e05", "#9887ef", "#eb6263"]
SCATTER_MAX = 3

SEQUENTIAL = ["#0a2414", "#0d3d1f", "#0f5a2c", "#0aac23", "#39d36a", "#8ff0ae", "#d7ffe4"]
DIVERGING = ["#1757ac", "#338ced", "#84b9f3", "#1b2a20", "#f19a9a", "#eb6263", "#b52f30"]

STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d"}

WINDOW_DOTS = ["#ff5f56", "#ffbd2e", "#27c93f"]

FONT = "JetBrains Mono"
