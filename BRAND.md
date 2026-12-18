# KRoT55: visual identity

One style for everything personal: the GitHub portfolio, @dmytro_aiia reels, LinkedIn, loaders, and title cards.
Colors come only from `pstyle/palette.py`. This file says how to use them.

## Character

**Terminal + dot cloud.** Black-green screen, monospace type, phosphor glow.
The motion signature is a cloud of dots that flows from one shape into another (the “Mull” style).
Prefer this to ASCII art: the same code vibe, cleaner and with more depth.

## Colors

| Role | Token | HEX |
|---|---|---|
| Page background | `PAGE` | `#030805` |
| Window / chart background | `SURFACE` | `#07110a` |
| Window title bar | `TITLEBAR` | `#0c1a11` |
| Frames, axes | `BORDER` / `AXIS` | `#1f6b3a` |
| Grid | `GRID` | `#123a1f` |
| **Accent: prompt, cursor, cloud dots** | `NEON` | `#39ff88` |
| Primary text | `INK` | `#d7ffe4` |
| Secondary text | `INK2` | `#5fae7a` |

Data series use only `SERIES`, in that order (checked for color blindness). No more than 3 colors on a scatter or a map.
Statuses use only `STATUS`, never as series colors.

## Fonts (in `pstyle/fonts`)

- **JetBrains Mono** — default: code, labels, numbers, the prompt `krot55@portfolio:~$`.
- **Space Grotesk** — large titles (covers, reels).
- **Manrope** — long text, when mono gets tiring.

## Dot cloud (signature motion)

Reference: the “Mull dot loaders” artifact — https://claude.ai/artifact/VxLpgbRxBpsn4jpWt2d43k

- One cloud. 400–600 dots on a large screen, 70–90 in a mini icon (28–36 px).
- Dots are `NEON` on `SURFACE`. Opacity follows depth (far 30%, near 100%).
- Each state is a shape made of the same dots. A transition means each dot chases its target at its own speed (0.04–0.13 per frame), so the morph feels alive.
- A light camera sway on Y (±0.5 rad). The cloud can be dragged with the mouse.
- Under the cloud, a JetBrains Mono caption with blinking dots or a `▍` cursor in `NEON`.
- `prefers-reduced-motion`: no automatic state changes, no animated morph.

States: reading, recalling, weighing, searching, drafting, listening, planning, dreaming, converging.
Add a new shape as a function `(i, t) → [x, y, z, alpha]`, roughly in the range −1…1.

## Where to apply it

- **Project READMEs:** `cover.gif` on top (the cloud forms the project name or a symbol of the topic), badges in the palette colors, footer `KRoT55 · portfolio · github.com/KRoT55`.
- **Charts:** `pstyle.use()` + `pstyle.brand(...)`, caption and source at the bottom.
- **Reels:** `PAGE` background, cloud in the center, hook in Space Grotesk on top, body in `INK`, one `NEON` accent.
- **Avatar / logo:** a dot cloud formed into a “K” or a mole’s head, `NEON` on black.

## Do not

- Add a second bright accent next to `NEON`.
- Use a light background by default (only `pstyle.use("light")` when you actually need it).
