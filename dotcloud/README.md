# dotcloud

One cloud of 3D points that morphs between shapes: assistant states (reading, searching, drafting…) and a logo made of dots.
Zero dependencies, one file: `src/dotcloud.js`. Signature motion of the KRoT55 and Neon brands.

## Demos
- `demos/template.html` — playground: tune points, spread, size, colors, text; copy the init code.
- `demos/neon.html` — Neon night palette, cloud assembles into `neon.ai`.
- `demos/krot55.html` — green terminal, cloud assembles into `>K55`, each state has its own shell command.

Open in a browser. Drag the cloud to turn it. `*.html` are self-contained builds of `*.src.html`.

## Use
```html
<canvas id="cv" style="width:100%;aspect-ratio:16/10"></canvas>
<script src="src/dotcloud.js"></script>
<script>
const c = new DotCloud(cv, {n: 900, color: '#39ff88', accent: '#d7ffe4', accentShare: .12});
c.addText('logo', '>K55', '700 120px "JetBrains Mono"');
c.set('logo');            // or 'reading', 'searching', 'drafting', ...
</script>
```
Options: `n` points, `color`, `accent` + `accentShare` (fraction of accent dots), `size`, `sway` (camera swing), `pitch`, `draggable`, `autostart`.
New shape: `c.add('name', (i, t, n) => [x, y, z, alpha])`, coordinates roughly −1…1.
Built-in shapes: reading, recalling, weighing, searching, drafting, listening, planning, dreaming, converging.

## Build
`python build.py` inlines the engine into every `demos/*.src.html`.

## Next
- Export as GIF/MP4 for README covers and reels (render frames with `frame(t, dt)` off-screen).
- React wrapper for web apps.
