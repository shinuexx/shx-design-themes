# ShX Theme dla Notepad++

[English](README.md) | **Polski**

Motyw Notepad++ w stylu ShX Design System v1.0: edytor w terminalowej czerni `#070D18`, tekst `#E5E7EB`, neonowe akcenty, dla każdego języka, który Notepad++ koloruje. Kolory składni są takie same jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains; powstają ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Rola | Kolor |
|---|---|
| słowa kluczowe (instruction words) | secondary `#A78BFA` |
| typy, klasy, tagi, nagłówki | primary `#38BDF8` |
| funkcje, wbudowane | success `#34D399` |
| stringi, znaki, wyrażenia regularne | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, makra, dekoratory, escape | highlight `#F472B6` |
| operatory | teal `#50BFC2` |
| kolejne listy słów kluczowych (*USER KEYWORDS 2*, *KEYWORD3*…) | po kolei typy, funkcje, stałe, makra… |

## Instalacja

1. Skopiuj `themes/ShX.xml` do `%AppData%\Notepad++\themes\` (jeśli nie ma folderu `themes`, utwórz go). W wersji przenośnej Notepad++ skopiuj go do folderu `themes` obok `notepad++.exe`.
2. Uruchom Notepad++ ponownie.
3. Jeśli chcesz ciemne okno wokół edytora, najpierw włącz **Ustawienia → Preferencje → Tryb ciemny** (*Settings → Preferences → Dark Mode*): Notepad++ przełączy się wtedy na swój domyślny ciemny motyw, a ShX wybierzesz w następnym kroku.
4. **Ustawienia → Konfigurator stylów… → Wybierz motyw: ShX → Zapisz i zamknij** (*Settings → Style Configurator… → Select theme → Save & Close*).

Motyw ustawia jako domyślną czcionkę *Consolas* 10 pt, jak ciemny motyw Notepad++; DS używa do kodu Fira Code, którą można wybrać w Konfiguratorze stylów (*Global Styles → Default Style*).

## Co obejmuje

- Każdy lekser i każdy styl z modelu stylów Notepad++ (`stylers.model.xml`): role wynikają z nazw stylów (*COMMENT LINE* → komentarz, *INSTRUCTION WORD* → słowo kluczowe, *TYPE WORD* → typ…), z kilkoma wyjątkami dla poszczególnych języków.
- Style ANSI leksera listy błędów i sekwencji escape w kolorach terminala z palety.
- Wszystkie style globalne: bieżąca linia, zaznaczenie, kursor, podświetlenie nawiasów, prowadnice wcięć, numery linii, zwijanie, historia zmian, znaczniki wyszukiwania i inteligentne podświetlanie, kolory zakładek, mapa dokumentu.

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only notepad-plus-plus   # dist/ShX-Theme-NotepadPlusPlus-<wersja>.zip
```

Build sprawdza, że motyw ma dokładnie te leksery, style i style globalne co model stylów (`data/notepad-plus-plus.json`: nazwy i identyfikatory stylów z `PowerEditor/src/stylers.model.xml`), oraz kontrast: każdy styl co najmniej 4,5:1 na tle (WCAG AA), komentarze celowo tylko 3:1, czyli poniżej AA.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
