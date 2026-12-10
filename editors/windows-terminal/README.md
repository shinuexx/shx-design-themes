# ShX Theme for Windows Terminal

**English** | [Polski](README.pl.md)

The ShX colour scheme and window theme for Windows Terminal, in the style of the ShX Design System v1.0: terminal-black background `#070D18`, `#E5E7EB` text, a sky-blue cursor and the 16 ANSI colours of the shared ShX palette, the same ones the VS Code, JetBrains and other ShX themes use for their terminals. The window theme gives the tab row the navy `#0B1020` of the DS shell, merges the active tab into the terminal below it and draws a neon window frame where Windows Terminal supports frame colours (see below).

| File | What it is |
|---|---|
| `Fragments/ShX/shx.json` | a [JSON fragment extension](https://learn.microsoft.com/windows/terminal/json-fragment-extensions) with the **ShX** colour scheme |
| `settings-theme.json` | the **ShX** window theme and the two settings that select it, to copy into `settings.json` (fragments cannot add themes) |
| `buildinfo.json` | the exact build: version, commit, source hash |

## Install

1. Copy the fragment to your user's fragment folder (PowerShell, in the unzipped `ShX-WindowsTerminal` folder):

   ```powershell
   $dest = "$env:LOCALAPPDATA\Microsoft\Windows Terminal\Fragments\ShX"
   New-Item -ItemType Directory -Force $dest | Out-Null
   Copy-Item .\Fragments\ShX\shx.json $dest
   ```

2. Restart Windows Terminal, then **Settings → Defaults → Appearance → Color scheme → ShX** (or pick it for one profile only).
3. Optional, the window theme (Windows Terminal 1.16+): **Settings → Open JSON file**, add the object from the `themes` array of `settings-theme.json` to the `themes` array of `settings.json` (create the array if there is none) and set `"theme": "ShX"`.

   The window frame colours (`window.frame` and `window.unfocusedFrame`) need Windows 11 and, according to [Microsoft's documentation](https://learn.microsoft.com/windows/terminal/customize-settings/themes#window-border), [Windows Terminal Preview](https://aka.ms/terminal-preview). The stable release applies the rest of the theme (tabs, tab row, dark controls) and keeps the system frame.

To remove the scheme, delete the `Fragments\ShX` folder; profiles that used it fall back to the default scheme.

## What it sets

- Colour scheme: background, foreground, cursor, selection and all 16 colours of the colour table (`black` … `brightWhite`; Windows Terminal calls magenta `purple`).
- Window theme: active and inactive tabs, the tab row, dark application controls, no Mica, and the window frame (Windows 11 with Windows Terminal Preview only).

The theme does not set a font; the DS uses Fira Code for code (`"font": { "face": "Fira Code" }` in a profile).

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only windows-terminal   # dist/ShX-Theme-WindowsTerminal-<version>.zip
```

The build checks that the scheme defines every colour of the table and no unknown key, and that the theme uses only keys of Windows Terminal's settings schema (`data/windows-terminal.json`, taken from `doc/cascadia/profiles.schema.json`), plus contrast: text and ANSI colours at least 4.5:1 on the background (WCAG AA), bright black 3:1.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
