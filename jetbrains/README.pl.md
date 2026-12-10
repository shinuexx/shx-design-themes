# ShX Theme dla IDE JetBrains

[English](README.md) | **Polski**

Ciemny motyw Islands dla IDE JetBrains (IntelliJ IDEA, CLion, PyCharm, WebStorm, Rider, GoLand, RustRover…) w stylu ShX Design System: edytor w terminalowej czerni (`#070D18`), okna narzędziowe w `#111827`, łupkowe okno główne i neonowe akcenty. To bliźniak motywów ShX dla Visual Studio 2026 i VS Code: ta sama paleta i te same kolory kodu.

- Motyw interfejsu oparty na **Islands Dark**: okna narzędziowe, popupy, przyciski, zakładki, powiadomienia i pasek stanu w palecie ShX.
- Schemat kolorów edytora **ShX**: słowa kluczowe fioletowe, typy cyjanowe, funkcje zielone, stringi żółte, liczby czerwone, preprocesor i makra różowe, operatory morskie, zmienne lokalne i globalne brzoskwiniowe i pomarańczowe.
- Kolory języków dla C i C++, Kotlina, Javy, Pythona, JavaScriptu i TypeScriptu, Rusta, Go, znaczników, CSS, JSON, YAML i Markdown; kolory ANSI konsoli z tych samych akcentów.

| Rola | Kolor |
|---|---|
| akcent, przyciski, linki, typy, numer bieżącej linii | primary `#38BDF8` |
| słowa kluczowe | secondary `#A78BFA` |
| funkcje i metody | success `#34D399` |
| stringi | warning `#FACC15` |
| liczby, błędy | danger `#FB7185` |
| preprocesor, makra, adnotacje, TODO | highlight `#F472B6` |
| operatory, `::`, `.`, `->` | morski `#50BFC2` (między primary a success) |
| zmienne lokalne / globalne | brzoskwiniowy `#EDCAAC` / pomarańczowy `#FA9F4D` (między warning a danger) |

Wszystkie kolory pochodzą ze wspólnej palety [`palette/shx.json`](../palette), tej samej, z której korzystają motywy Visual Studio i VS Code.

## Instalacja

IDE oparte na IntelliJ w wersji 2025.3 lub nowszej (build 253+; motywem nadrzędnym jest Islands Dark).

1. **Settings → Plugins → ⚙ → Install Plugin from Disk…** i wybierz `ShX-Theme-JetBrains-<wersja>.zip` (z `build/distributions/` albo z GitHub Release).
2. **Settings → Appearance & Behavior → Appearance → Theme → ShX**. Motyw przełącza edytor na schemat kolorów **ShX** (**Settings → Editor → Color Scheme**).

Motyw nie ustawia czcionek; DS używa do kodu Fira Code (albo JetBrains Mono).

## Układ

Motyw Islands: edytor i okna narzędziowe to zaokrąglone wyspy na oknie głównym.

- Edytor, konsole i wyjście Run/Terminal: terminalowy kolor DS `#070D18`, jak w Visual Studio i VS Code.
- Okna narzędziowe i dialogi: `surface` `#111827`. Popupy, główny pasek narzędzi, paski boczne i pasek stanu: `surface2` `#1F2937`, więc wyspy odcinają się od okna głównego co najmniej 1,2:1 (zalecenie JetBrains).
- Wybrana zakładka edytora: pigułka z odcieniem primary i podkreśleniem w primary. Przyciski domyślne w kolorze akcentu z tekstem w kolorze strony, pozostałe jako fioletowy odcień (przycisk secondary z DS).

## Budowanie

```bash
./gradlew build                          # build/distributions/ShX-Theme-JetBrains-<wersja>.zip
./gradlew build -PreleaseVersion=1.0.0   # wydanie
./gradlew verifyPlugin                   # JetBrains Plugin Verifier na IDEA 2025.3 i 2026.3
./gradlew -p buildSrc test               # testy generatora motywu
./gradlew runIde                         # IDEA 2025.3 z zainstalowanym pluginem
```

Java 21 (plugin foojay pobierze ją, jeśli jej brak). Resztę robią wrapper Gradle (9.8.1), `buildSrc/` z `shx.build-info` i IntelliJ Platform Gradle Plugin 2.x; pierwszy build pobiera IntelliJ IDEA 2025.3, żeby kompilować pod nią.

`generateTheme` (`buildSrc/src/main/kotlin/pl/shinuexx/gradle/theme/`) liczy wspólną paletę i przerywa build, jeśli:

- paleta wychodzi inaczej niż w pozostałych buildach (`../palette/shx.resolved.json`),
- któryś klucz UI albo schematu edytora jest nieznany IDE (`data/known-keys.json`: metadane motywów platformy i wszystkie klucze wbudowanych motywów i schematów Darcula, Dark, Islands Dark (2025.3, 2026.1, 2026.2 i bieżąca wersja rozwojowa) i High Contrast, plus klucze języków z pluginów spoza intellij-community),
- brakuje kontrastu: tekst i składnia co najmniej 4,5:1 (WCAG AA) względem tła, na którym są rysowane, komentarze, numery linii i inny przygaszony tekst celowo tylko 3:1, czyli poniżej AA; wyspy co najmniej 1,2:1 względem okna głównego.

Zapisuje `themes/ShX.theme.json` i `themes/ShX.xml` do pluginu oraz `build/preview.html`, makietę IDE pomalowaną wygenerowanymi wartościami (ten sam przykład C++ co w pozostałych podglądach).

BuildInfo według `shx.build-info`: build generuje `pl.shinuexx.themes.jetbrains.BuildInfo` i na początku loguje jego `summary()`; plugin zapisuje `summary()` do `idea.log` przy starcie IDE. `SOURCE_HASH` obejmuje wszystkie wejścia: `src/main`, skrypty builda i `buildSrc/`, wrapper Gradle (skrypty, properties, JAR), wspólną paletę, `data/known-keys.json`, `README.md`, `CHANGELOG.md` (opis i change notes) i `LICENSE` repozytorium. Wrapper sprawdza pobraną dystrybucję Gradle z jej oficjalnym SHA-256 (`distributionSha256Sum`), a CI waliduje JAR wrappera (`setup-gradle`). `BuildInfo.VERSION` to `X.Y.Z-SNAPSHOT+<sha>[.dirty]` dla snapshotów (`+src-<hash>` bez gita), `X.Y.Z` dla wydań; nazwy plików są bez sha.

### Wersje i aktualizacje

IDE porządkuje wersje pluginów własnym komparatorem, w którym `SNAPSHOT` jest niżej niż `rc`, a oba niżej niż zwykłe wydanie, więc `plugin.xml` dostaje:

- wydania `X.Y.Z`, kandydatów `X.Y.Z-rc.K`,
- snapshoty `X.Y.Z-SNAPSHOT.<liczba commitów>` (sha nie dałoby się posortować),

czyli dla jednego `X.Y.Z`: `SNAPSHOT.N` < `rc` < wydanie, a każdy kolejny commit instaluje się na poprzedni snapshot. **Install Plugin from Disk** zastępuje zainstalowaną wersję w dowolnej kolejności. `PluginMetaTest` sprawdza tę kolejność na porcie komparatora z IDE.

`<description>` pluginu to fragment angielskiego README między znacznikami `Plugin description`; `<change-notes>` to sekcja `[Unreleased]` z `CHANGELOG.md` dla snapshotów i RC, a sekcja `[X.Y.Z]` dla wydań.

### Przed wydaniem

Lista kluczy i Plugin Verifier dowodzą, że IDE przyjmuje plugin i zna każdy klucz, a nie tego, jak motyw wygląda; Verifier działa też tylko na IntelliJ IDEA. Przed otagowaniem wydania zainstaluj ręcznie ZIP z artefaktu CI:

1. IntelliJ IDEA 2025.3 i najnowsze wydanie: wybierz **ShX**, sprawdź okno główne, okna narzędziowe, popupy, Search Everywhere, powiadomienia, diff oraz okna Run i Terminal.
2. CLion (najnowsze wydanie): plik C++ na klasycznym silniku i na CLion Nova, konsolę i debugger.
3. Jeśli się da, inne IDE wymienione w opisie (PyCharm, WebStorm, Rider…) z plikiem w jego głównym języku.
