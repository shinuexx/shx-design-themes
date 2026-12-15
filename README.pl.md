# ShX Design Themes

[English](README.md) | **Polski**

Motywy edytorów w stylu ShX Design System v1.0 („dev + dark + neon”): granatowa powłoka `#0B1020`, panele `#111827`, kod na terminalowej czerni `#070D18` i neonowe akcenty. Każdy motyw jest generowany przez własny build z jednej wspólnej palety, [`palette/shx.json`](palette), z tym samym przypisaniem kolorów do składni.

| Motyw | Folder | Cel | Plik |
|---|---|---|---|
| ShX dla Visual Studio | [`visual-studio/`](visual-studio) | Visual Studio 2026 (18.x) | `ShX-Theme-VisualStudio-<wersja>.vsix` |
| ShX dla VS Code | [`vscode/`](vscode) | VS Code 1.90+ | `ShX-Theme-VSCode-<wersja>.vsix` |
| ShX dla IDE JetBrains | [`jetbrains/`](jetbrains) | IntelliJ IDEA, CLion, PyCharm, Rider… 2025.3+ (Islands) | `ShX-Theme-JetBrains-<wersja>.zip` |
| ShX dla kolejnych edytorów | [`editors/`](editors) | Windows Terminal, Zed, Sublime Text 4, Vim 8.2+ / Neovim 0.9+, Emacs 27.1+, Notepad++, Eclipse, Qt Creator 14+ | `ShX-Theme-<Edytor>-<wersja>.zip` |

## Kolory

| Rola | Kolor |
|---|---|
| akcent, typy, numer bieżącej linii | primary `#38BDF8` |
| słowa kluczowe | secondary `#A78BFA` |
| funkcje i metody | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, makra, escape, debugowanie | highlight `#F472B6` |
| operatory, `::`, `.`, `->` | teal `#50BFC2` (środek primary i success) |
| zmienne lokalne / globalne | `#EDCAAC` / `#FA9F4D` (środek warning i danger) |
| parametry / pola / wartości enum | jasne odmiany primary / secondary / highlight |
| przestrzenie nazw / komentarze | `#9CA3AF` / `#6C737E` |

## Budowanie

Szczegóły w README każdego motywu.

```bash
cd visual-studio && python build.py   # Python 3.10+, bez Visual Studio SDK
cd vscode && npm ci && npm run build  # Node 20+
cd jetbrains && ./gradlew build       # Java 21, wrapper Gradle
cd editors && python build.py        # Python 3.10+: osiem edytorów z editors/
python3 palette/resolve.py            # po zmianie palette/shx.json
```

Każdy build liczy wspólną paletę własnym kodem i przerywa się, jeśli wynik różni się od `palette/shx.resolved.json`, więc motywy nie mogą się rozjechać. Generuje też BuildInfo (jak `shx.build-info` w pluginach MC; build JetBrains używa wprost tego pluginu Gradle), sprawdza wynik (znane klucze kolorów; kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA) i zapisuje podgląd `build/preview.html`.

## CI i wydania

| Workflow | Kiedy | Co robi |
|---|---|---|
| **Visual Studio theme** (`visual-studio.yml`) | push/PR zmieniający `visual-studio/**` albo `palette/**` | testy, build, artefakt `shx-theme-visual-studio` |
| **VS Code theme** (`vscode.yml`) | push/PR zmieniający `vscode/**` albo `palette/**` | testy, build, artefakt `shx-theme-vscode` |
| **JetBrains theme** (`jetbrains.yml`) | push/PR zmieniający `jetbrains/**` albo `palette/**` | testy generatora, build, Plugin Verifier, artefakt `shx-theme-jetbrains` |
| **Editor themes** (`editors.yml`) | push/PR zmieniający `editors/**` albo `palette/**` | testy (z ładowaniem motywów w Vimie, Neovimie i Emacsie), build, artefakt `shx-theme-editors` |
| **Themes** (`themes.yml`) | ręcznie (Actions → Themes → Run workflow) | buduje wszystkie motywy albo wybrany, opcjonalnie jako wydanie `X.Y.Z` |
| **Themes** (`themes.yml`) | tag `vX.Y.Z` | buduje wszystkie motywy i publikuje GitHub Release z plikami VSIX i ZIP oraz `SHA256SUMS` |
| **Themes** (`themes.yml`) | tag `visual-studio-vX.Y.Z` / `vscode-vX.Y.Z` / `jetbrains-vX.Y.Z` / `editors-vX.Y.Z` | wydanie tylko jednego motywu (`editors-v`: osiem paczek edytorów) |

Tagi `-rc.N` (np. `v1.1.0-rc.1`) tworzą pre-release. Notatki do wydania pochodzą z sekcji `## [X.Y.Z]` w `CHANGELOG.md` danego motywu, więc przed tagiem przenieś tam wpisy z `[Unreleased]`.

Wydanie: zmerguj PR, który dodaje `## [X.Y.Z] - RRRR-MM-DD` do changelogów, potem otaguj `main`. Wydanie z tagu zatrzymuje się, zanim cokolwiek zbuduje, jeśli otagowany commit nie należy do `main` albo któryś changelog wydania nie ma sekcji dla tej wersji. Wydania powstają najpierw jako wersje robocze i są publikowane, gdy wszystkie pliki są już dołączone, więc działają też z niezmiennymi wydaniami (immutable releases).

Dependabot co tydzień proponuje aktualizacje actions, `@vscode/vsce`, builda Gradle i `Microsoft.VSSDK.BuildTools`; zgłaszanie podatności opisuje [SECURITY.md](SECURITY.md).

## Licencja

[MIT](LICENSE)
