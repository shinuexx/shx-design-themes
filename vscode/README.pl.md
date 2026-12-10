# ShX Theme dla VS Code

[English](README.md) | **Polski**

Motyw kolorów VS Code w stylu ShX Design System v1.0, bliźniak [ShX Theme dla Visual Studio 2026](https://github.com/shinuexx/shx-design-themes/tree/main/visual-studio): granatowy pasek tytułu i activity bar (`#0B1020`), side bar, zakładki i widżety w `#111827`, edytor, panel i terminal w terminalowej czerni (`#070D18`), neonowe akcenty. Kolory pochodzą ze wspólnej palety [`palette/shx.json`](../palette), tej samej, z której korzystają motywy Visual Studio i JetBrains; `themes/ShX-color-theme.json`, podgląd i VSIX są z niej generowane.

| Rola | Kolor |
|---|---|
| akcent, przyciski, typy, numer bieżącej linii | primary `#38BDF8` |
| słowa kluczowe, wyróżnione elementy paska stanu | secondary `#A78BFA` |
| funkcje i metody | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, makra, dekoratory, debugowanie | highlight `#F472B6` |
| operatory, `::`, `.`, `->` | teal `#50BFC2` (środek primary i success) |
| zmienne lokalne / globalne | brzoskwinia `#EDCAAC` / pomarańcz `#FA9F4D` (środek warning i danger) |

## Instalacja

1. W VS Code: **Extensions → ⋯ → Install from VSIX…** i wybierz `dist/ShX-Theme-VSCode-<wersja>.vsix` (albo `code --install-extension dist/ShX-Theme-VSCode-<wersja>.vsix --force`).
2. **Ctrl+K Ctrl+T** → **ShX**.

Motyw nie ustawia czcionek; zgodnie z DS ustaw `"editor.fontFamily": "Fira Code"`.

## Budowanie

```bash
npm install
npm run build      # dist/ShX-Theme-VSCode-<wersja>.vsix
npm test
```

Wymaga Node 20+. `npm run build`:

1. hook `prebuild` (`scripts/build-info.mjs`) generuje `build/generated/build-info.mjs` (+ `.json`), a build loguje `summary()` na starcie,
2. buduje motyw z `src/theme.mjs` i wspólnej palety (jej wynik musi być równy `../palette/shx.resolved.json`) i sprawdza go: każdy klucz koloru musi istnieć w VS Code (`src/color-keys.json`: lista wyciągnięta ze źródeł microsoft/vscode), kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA,
3. zapisuje `themes/ShX-color-theme.json` i `build/preview.html` (makieta VS Code pomalowana wartościami z motywu),
4. składa rozszerzenie w `build/extension` i pakuje je oficjalnym `@vscode/vsce`.

Wydanie: `RELEASE_VERSION=1.0.0 npm run build` (PowerShell: `$env:RELEASE_VERSION='1.0.0'; npm run build`), odpowiednik `-PreleaseVersion`.

### Podgląd na żywo

Otwórz folder `vscode/` w VS Code i naciśnij **F5** (konfiguracja jest w `.vscode/launch.json`): uruchomi się `npm run theme` i okno Extension Development Host z motywem. Po zmianie w `src/` uruchom `npm run theme` ponownie; okno podchwyci nowy plik motywu.

### BuildInfo

Jak `shx.build-info` z pluginów MC i build motywu dla VS: `NAME`, `VERSION`, `BASE_VERSION`, `MANIFEST_VERSION`, `CHANNEL`, `GIT_SHA`, `GIT_SHA_SHORT`, `GIT_DIRTY`, `GIT_REF`, `COMMIT_TIME`, `SOURCE_HASH`, `VSCODE_TARGET`, `REPO_URL` i `summary()`. Snapshoty: `X.Y.Z-SNAPSHOT+<sha>[.dirty]` (bez gita `+src-<hash>`, ten sam algorytm co w buildzie dla VS), wydania `X.Y.Z`; nazwa pliku VSIX nie zawiera sha. `SOURCE_HASH` obejmuje wszystkie wejścia paczki: `package.json`, `package-lock.json`, `README.md`, `CHANGELOG.md`, `LICENSE` (z repo), `scripts/`, `src/` i `assets/`. `build-info.json` jest w środku VSIX, a `summary()` w opisie rozszerzenia. 

### Wersje i aktualizacja

Manifest dostaje wersję semver, którą VS Code umie porównać:

| Build | `VERSION` (BuildInfo) | Manifest |
|---|---|---|
| snapshot | `1.1.0-SNAPSHOT+<sha>` | `1.1.0-dev.<liczba commitów>` |
| release candidate | `1.1.0-rc.2` | `1.1.0-rc.2` |
| wydanie | `1.1.0` | `1.1.0` |

Według semver dla tego samego `X.Y.Z` obowiązuje kolejność `dev` < `rc` < wydanie, a `dev.N` rośnie z każdym commitem.

- **Install from VSIX** w VS Code zawsze zastępuje zainstalowaną wersję, niezależnie od kolejności (tak działa VS Code: „Installing a VSIX extension shall replace the existing extension always”), także przy tym samym numerze.
- `code --install-extension` odmawia instalacji starszej wersji bez `--force`, np. builda `dev` zrobionego po RC tego samego `X.Y.Z`.
- Marketplace przyjmuje tylko `X.Y.Z`, więc publikować można wyłącznie wydania. Pliki RC i snapshotów są do instalacji ręcznej i do GitHub Releases.

Test „manifest versions of a release cycle follow semver precedence” pilnuje tej kolejności.

## Zmiana kolorów

Paleta: wspólny plik `../palette/shx.json`, liczony przez `src/palette.mjs` i porównywany z `../palette/shx.resolved.json`. Przypisanie do kolorów VS Code i składni: `src/theme.mjs`.
