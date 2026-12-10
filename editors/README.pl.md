# Motywy ShX dla kolejnych edytorów

[English](README.md) | **Polski**

Motywy ShX Design System v1.0 dla ośmiu kolejnych edytorów, generowane jednym buildem w Pythonie ze wspólnej palety [`palette/shx.json`](../palette), z tym samym przypisaniem kolorów do składni co motywy Visual Studio, VS Code i JetBrains.

| Edytor | Folder | Paczka | Cel |
|---|---|---|---|
| Windows Terminal | [`windows-terminal/`](windows-terminal) | `ShX-Theme-WindowsTerminal-<wersja>.zip` | schemat kolorów (fragment) + motyw okna, 1.16+ |
| Zed | [`zed/`](zed) | `ShX-Theme-Zed-<wersja>.zip` | rozszerzenie z motywem, schemat v0.2.0 |
| Sublime Text | [`sublime-text/`](sublime-text) | `ShX-Theme-SublimeText-<wersja>.zip` | Sublime Text 4 |
| Vim i Neovim | [`vim/`](vim) | `ShX-Theme-Vim-<wersja>.zip` | Vim 8.2+, Neovim 0.9+ |
| Emacs | [`emacs/`](emacs) | `ShX-Theme-Emacs-<wersja>.zip` | Emacs 27.1+ |
| Notepad++ | [`notepad-plus-plus/`](notepad-plus-plus) | `ShX-Theme-NotepadPlusPlus-<wersja>.zip` | Notepad++ 8.x |
| Eclipse | [`eclipse/`](eclipse) | `ShX-Theme-Eclipse-<wersja>.zip` | preferencje na bazie motywu Dark |
| Qt Creator | [`qt-creator/`](qt-creator) | `ShX-Theme-QtCreator-<wersja>.zip` | motyw + schemat kolorów, Qt Creator 14+ |

W każdym folderze jest README edytora (instalacja) i CHANGELOG; każda paczka to zip z jednym folderem: pliki motywu, README po angielsku i po polsku, CHANGELOG, licencja i `buildinfo.json`.

## Budowanie

```bash
python build.py                            # wszystkie osiem: dist/ShX-Theme-<Edytor>-<wersja>.zip
python build.py --only zed,vim             # tylko wybrane
python build.py --release-version 1.0.0    # wydanie
python -m unittest discover -s tests -v    # testy
```

Wymaga Pythona 3.10+, tylko biblioteka standardowa. `build.py`:

1. oblicza wspólną paletę i przerywa, jeśli wynik różni się od `palette/shx.resolved.json` (tym samym kodem w Pythonie co build Visual Studio i `palette/resolve.py`, `visual-studio/src/shx_theme/palette.py`),
2. generuje BuildInfo, `build/generated/build_info.py` i `.json`, i loguje jego `summary()`,
3. dla każdego edytora zapisuje pliki motywu w `build/<edytor>/`, sprawdza je i loguje wynik,
4. pakuje `dist/ShX-Theme-<Edytor>-<wersja>.zip` (powtarzalnie: posortowane wpisy, czas commita jako znacznik czasu).

Kontrole działają na identyfikatorach wziętych ze źródeł samych edytorów (`data/*.json`): kluczach kolorów ze schematów Zed i Windows Terminal, grupach podświetleń, które koloruje domyślny schemat Neovima, modelu stylów Notepad++, kluczach motywu i stylach tekstu Qt Creatora, mapowaniach preferencji z projektu Eclipse Color Theme, ustawieniach globalnych z dokumentacji Sublime Text. Każdy motyw może używać tylko znanych kluczy, musi pokryć to, co edytor pokolorowałby inaczej sam, i spełnić progi kontrastu z palety: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA. Testy dodatkowo ładują motywy Vima, Neovima i Emacsa w prawdziwych edytorach i odczytują z powrotem kolory.

`scripts/update_data.py` odświeża `data/*.json` z checkoutów repozytoriów edytorów (commit każdego jest zapisany w pliku).

### BuildInfo

Jak `shx.build-info` we wtyczkach ShX do Minecrafta: `NAME`, `VERSION` (`X.Y.Z-SNAPSHOT+<sha>[.dirty]` dla snapshotów, `+src-<hash>` bez gita; `X.Y.Z` dla wydań), `BASE_VERSION`, `CHANNEL` (`release`, `prerelease`, `snapshot` albo `local`), `GIT_SHA`, `GIT_SHA_SHORT`, `GIT_DIRTY`, `GIT_REF`, `COMMIT_TIME`, `SOURCE_HASH` (wszystkie wejścia paczek: skrypt builda, właściwości, paleta i jej kod, źródła, dane, pakowane dokumenty i licencja), `TARGETS` (wersje edytorów dla każdej paczki), `REPO_URL` i `summary()`. Nazwy plików mają samą wersję, bez sha. Każda paczka zawiera `buildinfo.json`; wygenerowane pliki mają podsumowanie w komentarzu, jeśli format na to pozwala, `extension.toml` (Zed) ma pełną wersję, a `shx-theme.el` stałą `shx-theme-build-info`.

## Licencja

[MIT](../LICENSE)
