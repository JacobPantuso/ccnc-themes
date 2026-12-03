# Theme format

[← Back to README](../README.md)

A theme is a folder in `packs/<id>/`. It holds files only, never scripts.

```
packs/my-theme/
├── theme.json       required
├── wallpaper.jpg    1920 x 720 JPEG, max 2 MB
├── preview.png      optional store preview (1920 x 720 or 960 x 360)
├── icons/           optional 90 x 90 PNGs
└── boot.mp4         optional startup video
```

## theme.json

```json
{
  "id": "my-theme",
  "name": "My Theme",
  "author": "Your Name",
  "github": "your-github-username",
  "version": "1.0",
  "description": "One line about your theme.",
  "brands": ["hyundai", "kia"],
  "light": false,
  "colors": {
    "background": ["#05070A", "#0B1118", "#101922", "#06090C"],
    "glow1": "#00000000",
    "glow2": "#00000000",
    "shade": "#99000000",
    "card": "#5C2A343D",
    "subtext": "#B4BEC6",
    "accent": "#4FB3E8"
  },
  "wallpaper": "wallpaper.jpg",
  "icons": "icons",
  "boot_video": null,
  "shutdown_video": null,
  "font": null
}
```

## Fields

| Field | Required | Rules |
|---|---|---|
| `id` | yes | 2–32 characters of `a-z 0-9 _ -`; same as the folder name |
| `name` | yes | Max 32 characters |
| `author` | yes | Max 32 characters; shown as the theme's author |
| `github` | no | Your GitHub username; shown as `@you` in the store |
| `version` | yes | Dotted numbers, e.g. `1.0`. Raise it for every update |
| `description` | yes | One line, max 80 characters |
| `brands` | yes | `["hyundai"]`, `["kia"]` or both |
| `light` | yes | `true` for a light theme (dark text) |
| `colors.background` | yes | 4 colours of the diagonal background gradient |
| `colors.glow1`, `glow2` | yes | Soft glows over the gradient (`#00000000` for none) |
| `colors.shade` | yes | Darkening at the bottom of the screen, over the wallpaper |
| `colors.card` | yes | Card fill; keep it translucent |
| `colors.subtext` | yes | Secondary text |
| `colors.accent` | yes | Selections, progress and toggles (owners can override it) |
| `wallpaper` | no | 1920 x 720 JPEG, max 2 MB |
| `icons` | no | Folder of 90 x 90 PNGs named from [`tools/icon-names.txt`](../tools/icon-names.txt); leave any out to keep ccNC's |
| `boot_video`, `shutdown_video` | no | `.mp4`, H.264 baseline, 1920 x 720, max 30 MB, or `null` |
| `font` | no | A font owners can choose in Setup (Screen Theme → Font), or `null`. See [Fonts](#fonts) |

Colours are `#rrggbb` or `#aarrggbb` (alpha first).

## Fonts

A theme can bring its own font. It doesn't switch on with the theme: owners choose it in Setup → Screen Theme → Font,
after a warning that fonts sized differently from ccNC's can make some screens look off.

```json
"font": {
  "name": "Inter",
  "license": "OFL-1.1",
  "license_file": "fonts/OFL.txt",
  "regular": "fonts/Inter-Regular.ttf",
  "semibold": "fonts/Inter-SemiBold.ttf",
  "bold": "fonts/Inter-Bold.ttf",
  "numeric": "fonts/Inter-Tabular.ttf",
  "numeric_semibold": "fonts/Inter-Tabular-SemiBold.ttf"
}
```

- Files go in a `fonts/` folder: `.ttf` or `.otf`, max 4 MB each. Only `regular` is required; missing weights fall back
  (semibold ↔ bold → regular, numeric → regular, numeric semibold → semibold).
- `numeric` is used for the clock and values that change: use tabular (same-width) digits so they don't shift.
- ccNC is laid out for its own font. Keep letter height, width and line height close to it; Setup measures the font
  and tells owners when it's noticeably taller, smaller, wider, narrower or has uneven digits.
- **Licence:** the font is bundled, so its licence must allow redistributing the font file. `license` names it (SIL OFL
  `OFL-1.1` and `Apache-2.0` cover most Google Fonts) and `license_file` is its full text in `fonts/`, as `.txt`. Both are
  required. No commercial or "personal use only" fonts, and none taken from a car, phone or operating system. If the look
  needs one, pick a similar open font or leave `font` out.
- The font keeps its own licence; CC BY 4.0 covers only your own work in the theme.

## Design tips

- Cards sit over the lower part of the wallpaper: keep that area calm, or raise `card` and `shade` opacity.
- Check text contrast on both the welcome page and the app pages.
- Light themes need `"light": true` so text turns dark.

## Tools

| Command | What |
|---|---|
| `python3 -I tools/validate.py packs/<id>` | Checks every rule above; must print `OK` |
| `tools/mktheme.sh packs/<id>` | Builds the NEMESIS zips (store and USB) into `dist/` |
| `tools\mktheme.bat packs\<id>` | The same on Windows (needs Python 3), or drag the theme's folder onto it |
| `python3 -I tools/catalog.py` | Regenerates the README gallery and `docs/CATALOG.md` |
