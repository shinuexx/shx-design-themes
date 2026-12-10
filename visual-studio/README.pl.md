# ShX Theme dla Visual Studio 2026

[English](README.md) | **Polski**

Motyw kolorów Visual Studio 2026 w stylu ShX Design System v1.0: granatowa powłoka (`#0B1020`), panele w `#111827`, edytor i okna tekstowe w terminalowej czerni (`#070D18`), neonowe akcenty. Wszystkie kolory pochodzą ze wspólnej palety [`palette/shx.json`](../palette) (tego samego pliku czytają motywy VS Code i JetBrains); `.vstheme`, `.pkgdef`, podgląd i VSIX są z niej generowane.

| Rola | Kolor |
|---|---|
| akcent, typy, numer bieżącej linii | primary `#38BDF8` |
| słowa kluczowe, build w toku | secondary `#A78BFA` |
| funkcje i metody | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy, przycisk zamknięcia | danger `#FB7185` |
| preprocesor, makra, escape, debugowanie | highlight `#F472B6` |
| operatory, `::`, `.`, `->` | teal `#50BFC2` (środek primary i success) |
| zmienne lokalne / globalne | brzoskwinia `#EDCAAC` / pomarańcz `#FA9F4D` (środek warning i danger) |

## Instalacja

1. Kliknij dwukrotnie `dist/ShX-Theme-VisualStudio-<wersja>.vsix` (przy zamkniętym Visual Studio).
2. Uruchom VS 2026 i wybierz **Tools → Options → Environment → Visual Experience → Color theme → ShX**.
3. **Tools → Editor Appearance** zostaw na domyślnym ustawieniu (edytor zgodny z motywem IDE).

Jeśli kolory kodu się nie zmieniły, masz wcześniejsze własne ustawienia w **Fonts and Colors**: zresetuj je przyciskiem **Use Defaults**. Motyw nie ustawia czcionek; zgodnie z DS ustaw Fira Code jako font edytora.

Odinstalowanie: **Extensions → Manage Extensions → Installed → ShX Theme**.

## Budowanie

```bash
python build.py
```

Wymaga tylko Pythona 3.10+ (sama biblioteka standardowa), bez Windowsa i bez Visual Studio SDK. Build:

1. generuje `build/generated/build_info.py` (+ `.json`) i loguje `summary()` na starcie,
2. buduje model motywu i zapisuje `build/ShX.vstheme`,
3. kompiluje go do `build/ShX.pkgdef` (port kompilatora kolorów z [microsoft/theme-converter](https://github.com/microsoft/theme-converter)),
4. sprawdza wynik: dekoduje `.pkgdef` z powrotem, pilnuje, że ustawione są dokładnie 122 tokeny Fluent z [dokumentacji](https://learn.microsoft.com/visualstudio/extensibility/ux-guidelines/theme-color-token-reference), i liczy kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze celowo tylko 3:1, czyli poniżej AA (`-v` wypisuje tabelę),
5. zapisuje `build/preview.html`: makietę VS pomalowaną wartościami z motywu,
6. pakuje `dist/ShX-Theme-VisualStudio-<wersja>.vsix`.

Wydanie: `python build.py --release-version 1.0.0` (odpowiednik `-PreleaseVersion`). Testy: `python -m unittest discover -s tests`.

### BuildInfo

Jak `shx.build-info` z pluginów MC: `NAME`, `VERSION`, `VSIX_VERSION`, `CHANNEL`, `GIT_SHA`, `GIT_SHA_SHORT`, `GIT_DIRTY`, `GIT_REF`, `COMMIT_TIME`, `SOURCE_HASH`, `VS_TARGET`, `REPO_URL` i `summary()`. Snapshoty mają wersję `X.Y.Z-SNAPSHOT+<sha>[.dirty]` (bez gita `+src-<hash>`), wydania `X.Y.Z`; nazwa pliku VSIX nie zawiera sha. `SOURCE_HASH` obejmuje wszystkie wejścia paczki: `build.py`, `project.properties`, `LICENSE` (z repo), `src/` i `assets/`. `buildinfo.json` jest w środku VSIX, a `summary()` w opisie rozszerzenia w Manage Extensions, więc widać, który build jest zainstalowany.

### Wersje i aktualizacja

Visual Studio wymaga w manifeście VSIX wersji z samych liczb, a nowszą wersję instaluje na starszej. Manifest dostaje więc `X.Y.Z.R`, gdzie `R = liczba commitów × 10 + kanał`:

| Build | `VERSION` (BuildInfo) | Manifest, np. przy 45 commitach |
|---|---|---|
| snapshot | `1.1.0-SNAPSHOT+<sha>` | `1.1.0.450` (kanał 0) |
| release candidate `rc.K` | `1.1.0-rc.2` | `1.1.0.452` (kanał K, `rc.9` i wyżej liczą się jako 8) |
| wydanie | `1.1.0` | `1.1.0.459` (kanał 9) |

- Build z późniejszego commita zawsze instaluje się na wcześniejszym.
- Na tym samym commicie wydanie jest nowsze od RC, a RC od snapshotu.
- Dwa buildy tego samego commita i kanału (przebudowa, niezacommitowane zmiany) mają identyczną wersję i VSIXInstaller ich nie nadpisze: najpierw odinstaluj poprzedni.
- Bez gita liczba commitów wynosi 0. Limit to 6552 commity, potem build przerywa się z błędem.

Test `test_upgrade_order` pilnuje tej kolejności dla typowego cyklu snapshot → RC → wydanie.

## Zmiana kolorów

- paleta DS: wspólny plik `../palette/shx.json` (liczony przez `src/shx_theme/palette.py` i porównywany z `../palette/shx.resolved.json`),
- przypisanie do tokenów VS i składni: `src/shx_theme/theme.py`.

Do szybkich prób w samym VS (18.7+) służy **Tools → Options → Environment → Visual Experience → Theme colors**: zmiany widać od razu, potem przenieś wartości do `theme.py`.

Tokeny, których motyw nie ustawia, biorą wartości z wbudowanego motywu Dark (`FallbackId`). Starsze okna dialogowe, które jeszcze nie przeszły na tokeny Fluent, mogą więc mieć szarości Dark zamiast granatu.
