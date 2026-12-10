# ShX Theme dla Qt Creatora

[English](README.md) | **Polski**

Motyw Qt Creatora i schemat kolorów edytora tekstu w stylu ShX Design System v1.0: granatowe okno i pasek trybów `#0B1020`, panele w `#111827`, edytor i terminal w terminalowej czerni `#070D18`, neonowe akcenty. Kolory składni są takie same jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains; powstają ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Rola | Kolor |
|---|---|
| typy, akcent | primary `#38BDF8` |
| słowa kluczowe | secondary `#A78BFA` |
| funkcje | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, makra, atrybuty, etykiety | highlight `#F472B6` |
| operatory | teal `#50BFC2` |
| zmienne lokalne / globalne | `#EDCAAC` / `#FA9F4D` |
| pola / parametry | jasne odmiany secondary / primary |

| Plik | Co to jest |
|---|---|
| `themes/shx.creatortheme` | motyw: okno, panele, pasek trybów, panele wyjścia, ikony, terminal |
| `styles/shx.xml` | schemat kolorów edytora tekstu **ShX** |
| `buildinfo.json` | dokładny build: wersja, commit, hash źródeł |

## Instalacja

1. Skopiuj oba foldery do folderu ustawień Qt Creatora, `~/.config/QtProject/qtcreator/` na Linuksie i macOS albo `%APPDATA%\QtProject\qtcreator\` na Windows, tak żeby powstały `…/qtcreator/themes/shx.creatortheme` i `…/qtcreator/styles/shx.xml`.
2. **Edit → Preferences → Environment → Interface → Theme: ShX** (na macOS **Qt Creator → Settings…**), potem uruchom Qt Creatora ponownie.
3. **Edit → Preferences → Text Editor → Font & Colors → Color Scheme: ShX**. Qt Creator zapamiętuje schemat dla motywu.

Dopóki nie wybierzesz schematu, motyw używa własnego schematu Qt Creatora *Dark (2024)*: domyślnego schematu motywu Qt Creator szuka tylko w swoim folderze instalacyjnym. Schemat nie ustawia czcionek; DS używa do kodu Fira Code.

## Co obejmuje

- Motyw: każdy klucz koloru motywu Qt Creatora, czyli tokeny projektowe z 2024 roku (tła, tekst, akcenty, linie, powiadomienia) i wszystkie wcześniejsze klucze (pasek trybów, panele, menu, paleta Qt, ikony, ikony modelu kodu, panele wyjścia i wyniki testów, debuger, kontrola wersji, znaczniki na pasku przewijania, oś czasu), terminal z 16 kolorami ANSI i wszystkie flagi motywu.
- Schemat kolorów: każdy styl tekstu Qt Creatora: semantyczne podświetlanie C++ i QML (typy, przestrzenie nazw, zmienne lokalne i globalne, pola, parametry, funkcje, makra, elementy statyczne), komentarze i Doxygen, diagnostyka z falistym podkreśleniem, wyniki wyszukiwania, wystąpienia, diffy i konflikty scalania, logi kontroli wersji, Markdown, pokrycie Squish Coco.

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only qt-creator   # dist/ShX-Theme-QtCreator-<wersja>.zip
```

Build sprawdza motyw i schemat względem źródeł Qt Creatora (`data/qt-creator.json`: enumy `Color` i `Flag` z `theme.h` oraz nazwy stylów z `texteditorconstants.cpp`): każdy klucz koloru i flaga ustawione, żadnego nieznanego, każdy kolor da się rozwiązać, każdy styl tekstu obecny, oraz kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze, numery linii i wyłączony kod celowo tylko 3:1, czyli poniżej AA.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
