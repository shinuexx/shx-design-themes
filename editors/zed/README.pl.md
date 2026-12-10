# ShX Theme dla Zed

[English](README.md) | **Polski**

Motyw Zed w stylu ShX Design System v1.0: granatowy pasek tytułu `#0B1020`, panele i pasek zakładek w `#111827`, edytor i terminal w terminalowej czerni `#070D18`, neonowe akcenty. Kolory składni są takie same jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains; wszystkie powstają ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Rola | Kolor |
|---|---|
| typy, tagi, akcent | primary `#38BDF8` |
| słowa kluczowe, atrybuty | secondary `#A78BFA` |
| funkcje i metody | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, makra, escape, etykiety | highlight `#F472B6` |
| operatory | teal `#50BFC2` |
| właściwości / parametry / stałe | jasne odmiany secondary / primary / highlight |

Paczka jest rozszerzeniem Zed: `extension.toml` i `themes/shx.json` (schemat motywów v0.2.0).

## Instalacja

Do wyboru:

- **Sam plik motywu:** skopiuj `themes/shx.json` do `~/.config/zed/themes/` (Linux, macOS) albo `%APPDATA%\Zed\themes\` (Windows) i uruchom Zed ponownie; motywy użytkownika wczytuje przy starcie.
- **Jako rozszerzenie:** paleta poleceń → **zed: install dev extension** → wskaż rozpakowany folder `shx-theme` (rozszerzenie z samym motywem nie zawiera kodu w Rust, więc toolchain Rust nie jest potrzebny).

Potem **theme selector: toggle** (`Ctrl+K Ctrl+T`, na macOS `Cmd+K Cmd+T`) → **ShX** albo w `settings.json`:

```json
{ "theme": "ShX" }
```

Motyw nie ustawia czcionek; DS używa do kodu Fira Code (`"buffer_font_family": "Fira Code"`).

## Co obejmuje

- Każdy kolor ze schematu motywów Zed poza przestarzałymi: obramowania, powierzchnie, elementy, panele, zakładki, paski stanu i tytułu, paski przewijania, minimapa, edytor (gutter, aktywna linia, prowadnice wcięć, podświetlenia wystąpień, fragmenty diffa), kontrola wersji, wyszukiwanie, terminal ze zwykłymi, jasnymi i przygaszonymi kolorami ANSI oraz wskaźniki trybów Vim/Helix.
- Kolory statusów (error, warning, info, hint, created, modified, deleted, conflict…) z tłami i obramowaniami.
- Kursory uczestników (Twój w błękicie, współpracowników w pozostałych akcentach) i tęczowe nawiasy.
- Style składni dla każdego capture z gramatyk wbudowanych w Zed (Rust, C/C++, Go, Python, TypeScript/JavaScript/TSX, JSON, YAML, CSS, HTML, Markdown, Bash, regex, diff…).

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only zed   # dist/ShX-Theme-Zed-<wersja>.zip
```

Build sprawdza motyw względem źródeł samego Zed (`data/zed.json`, z `crates/settings_content/src/theme.rs` i plików `highlights.scm` gramatyk): żadnego nieznanego ani przestarzałego klucza, każdy pozostały klucz koloru ustawiony, każdy capture rozwiązany do stylu składni regułą dopasowania Zed, oraz kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA. `extension.toml` ma wersję buildu (`X.Y.Z-SNAPSHOT+<sha>` dla snapshotów), a `buildinfo.json` jego commit i hash źródeł.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
