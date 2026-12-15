"""Inline src/dotcloud.js into each demos/*.src.html -> demos/*.html (self-contained)."""
from pathlib import Path
root = Path(__file__).parent
eng = (root / "src/dotcloud.js").read_text(encoding="utf-8")
for src in (root / "demos").glob("*.src.html"):
    out = src.with_name(src.name.replace(".src", ""))
    out.write_text(src.read_text(encoding="utf-8").replace("<!--ENGINE-->", f"<script>\n{eng}</script>"), encoding="utf-8")
    print("built", out.name)
