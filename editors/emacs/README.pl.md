# ShX Theme dla Emacsa

[English](README.md) | **Polski**

Motyw Emacsa w stylu ShX Design System v1.0: bufory w terminalowej czerni `#070D18`, granatowy pasek zakładek i nieaktywne mode line, header line, podpowiedzi i okienka uzupełniania w `#111827`, neonowe akcenty. Kolory składni są takie same jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains; powstają ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Rola | Kolor |
|---|---|
| typy, linki, prompt minibufora | primary `#38BDF8` |
| słowa kluczowe | secondary `#A78BFA` |
| funkcje i wbudowane | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, escape | highlight `#F472B6` |
| operatory, negacja | teal `#50BFC2` |
| właściwości / stałe | jasne odmiany secondary / highlight |

## Instalacja

Do wyboru:

- **Jako pakiet:** `M-x package-install-file RET` i wskaż `shx-theme.el` z rozpakowanego folderu `shx-theme`.
- **Ręcznie:** skopiuj `shx-theme.el` do `~/.emacs.d/themes/` i dodaj `(add-to-list 'custom-theme-load-path "~/.emacs.d/themes/")` do pliku startowego.

Potem:

```elisp
(load-theme 'shx t)
```

`shx-theme-build-info` zawiera dokładny build (wersja, commit, hash źródeł). Motyw nie ustawia czcionek; DS używa do kodu Fira Code (`(set-face-attribute 'default nil :family "Fira Code")`).

## Co obejmuje

- **Emacs 27.1+:** zwykły tekst, kursor, region, bieżąca linia, fringe, numery linii, mode line i header line, tab bar i tab line, minibufor, podświetlenia isearch i lazy, pasujące nawiasy, linki, uzupełnianie, podpowiedzi, białe znaki, wszystkie face'y `font-lock-*`, diff, compilation, flymake, flyspell, eglot, dired oraz kolory ANSI w `ansi-color` i `term`.
- **Emacs 29+:** face'y `font-lock-*` trybów tree-sitter (wywołania funkcji, właściwości, liczby, operatory, escape, nawiasy, separatory, interpunkcja).
- **Pakiety, jeśli są zainstalowane:** company, corfu, vertico, orderless, magit, rainbow-delimiters i diff-hl.

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only emacs   # dist/ShX-Theme-Emacs-<wersja>.zip
```

Build sprawdza kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA. Testy kompilują motyw do bajtkodu z ostrzeżeniami traktowanymi jak błędy, ładują go, ładują każdą bibliotekę, którą motyw koloruje, i odczytują z powrotem każdy face samego Emacsa.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
