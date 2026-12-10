# ShX Theme dla Sublime Text

[English](README.md) | **Polski**

Schemat kolorów Sublime Text 4 w stylu ShX Design System v1.0: edytor w terminalowej czerni `#070D18`, tekst `#E5E7EB`, neonowe akcenty. Reguły używają scope'ów TextMate z motywu ShX dla VS Code i nazw scope'ów samego Sublime, a kolory pochodzą ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette), więc kod wygląda tak samo jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains.

| Rola | Kolor |
|---|---|
| typy, tagi, akcent | primary `#38BDF8` |
| słowa kluczowe, stałe języka | secondary `#A78BFA` |
| funkcje i wywołania | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędny kod | danger `#FB7185` |
| preprocesor, makra, dekoratory, escape | highlight `#F472B6` |
| operatory, `::`, `.`, `->` | teal `#50BFC2` |
| właściwości / parametry / stałe | jasne odmiany secondary / primary / highlight |

| Plik | Co to jest |
|---|---|
| `ShX Theme.sublime-package` | schemat kolorów jako paczka (jeden plik do dodania lub usunięcia) |
| `ShX.sublime-color-scheme` | ten sam schemat jako luźny plik |
| `buildinfo.json` | dokładny build: wersja, commit, hash źródeł |

## Instalacja

Do wyboru:

- **Paczka:** **Preferences → Browse Packages…**, przejdź folder wyżej i skopiuj `ShX Theme.sublime-package` do `Installed Packages`; uruchom Sublime Text ponownie.
- **Luźny plik:** skopiuj `ShX.sublime-color-scheme` do folderu `User`, który otwiera **Preferences → Browse Packages…**.

Potem **Preferences → Select Color Scheme… → ShX** albo w `Preferences.sublime-settings`:

```json
{
  "color_scheme": "ShX.sublime-color-scheme",
  "theme": "Adaptive.sublime-theme"
}
```

Motyw interfejsu *Adaptive* bierze kolory paska bocznego i zakładek ze schematu kolorów. Schemat nie ustawia czcionek; DS używa do kodu Fira Code (`"font_face": "Fira Code"`).

## Co obejmuje

- Ustawienia globalne: tło, tekst, kursor, bieżąca linia, zaznaczenie, gutter i znaczniki zmian, podświetlenia wyszukiwania, linijki, prowadnice wcięć, dopasowanie nawiasów i tagów, literówki, popupy i phantomy.
- Reguły dla komentarzy i tagów dokumentacji, stringów i escape, liczb, słów kluczowych i sterowania przepływem, operatorów, preprocesora, makr i adnotacji, typów, funkcji, parametrów, właściwości, stałych, przestrzeni nazw, etykiet, znaczników (HTML/XML, CSS, JSON, Markdown), wyrażeń regularnych, diffów i błędnego kodu. Kolory są zmiennymi (`var(keyword)`).

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only sublime-text   # dist/ShX-Theme-SublimeText-<wersja>.zip
```

Build sprawdza, że każde ustawienie globalne i każda właściwość reguły jest wymieniona w dokumentacji Sublime Text (`data/sublime-text.json`), że każda `var()` jest zdefiniowana, oraz kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze celowo tylko 3:1, czyli poniżej AA.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
