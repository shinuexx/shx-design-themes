# ShX Theme dla Eclipse

[English](README.md) | **Polski**

Kolory edytorów Eclipse IDE w stylu ShX Design System v1.0: edytory i konsola w terminalowej czerni `#070D18`, tekst `#E5E7EB`, neonowe akcenty, na bazie ciemnego motywu Eclipse. Kolory składni są takie same jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains; powstają ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Rola | Kolor |
|---|---|
| typy, klasy, interfejsy, tagi | primary `#38BDF8` |
| słowa kluczowe | secondary `#A78BFA` |
| metody i funkcje | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| adnotacje, makra, preprocesor, tagi zadań | highlight `#F472B6` |
| operatory | teal `#50BFC2` |
| zmienne lokalne / globalne | `#EDCAAC` / `#FA9F4D` |
| pola / parametry / stałe | jasne odmiany secondary / primary / highlight |

Paczka zawiera `ShX.epf`, plik preferencji, i `buildinfo.json` z dokładnym buildem.

## Instalacja

1. Opcjonalnie, ale warto: zrób kopię ustawień przez **File → Export… → General → Preferences**.
2. **Window → Preferences → General → Appearance → Theme: Dark** (na macOS **Eclipse → Settings…**), zatwierdź i uruchom Eclipse ponownie.
3. **File → Import… → General → Preferences**, wskaż `ShX.epf`, zostaw **Import all**, **Finish**.
4. Zamknij i otwórz ponownie edytory (albo uruchom Eclipse ponownie).

Żeby wrócić, zaimportuj preferencje wyeksportowane w kroku 1 albo użyj **Restore Defaults** na stronach **Colors and Fonts**, **Java → Editor → Syntax Coloring** i **C/C++ → Editor → Syntax Coloring**.

## Co obejmuje

- Edytory tekstu: tło, tekst, zaznaczenie, bieżąca linia, numery linii, margines wydruku, podświetlenia wystąpień i wyników wyszukiwania, kolory adnotacji (błędy, ostrzeżenia, informacje, zadania, zakładki, pisownia), wskaźniki instrukcji debugera.
- Java (JDT): kolorowanie składni, Javadoc i podświetlanie semantyczne (zmienne lokalne, pola, pola statyczne i stałe, parametry, metody, klasy, interfejsy, enumy, adnotacje, parametry typów, przestarzałe elementy przekreślone).
- C/C++ (CDT): kolorowanie składni, preprocesor, Doxygen, nieaktywny kod i podświetlanie semantyczne (w tym zmienne globalne, makra i przestrzenie nazw).
- Edytory XML, HTML, CSS i DTD (WST), Ant, PDE (manifest i plugin.xml), PyDev i konsola debugowania.

Sam workbench (widoki, zakładki, paski narzędzi) zostaje w motywie Dark; edytor ogólny (gramatyki TextMate) używa własnego motywu TextMate.

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only eclipse   # dist/ShX-Theme-Eclipse-<wersja>.zip
```

Klucze preferencji pochodzą z mapowań projektu [Eclipse Color Theme](https://github.com/eclipse-color-theme/eclipse-color-theme) (`data/eclipse.json`) plus nowsze klucze JDT i CDT. Build sprawdza, że żaden klucz nie jest ustawiony dwa razy, oraz kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
