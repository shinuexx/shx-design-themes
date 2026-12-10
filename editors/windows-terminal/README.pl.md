# ShX Theme dla Windows Terminal

[English](README.md) | **Polski**

Schemat kolorów i motyw okna ShX dla Windows Terminal w stylu ShX Design System v1.0: tło w terminalowej czerni `#070D18`, tekst `#E5E7EB`, błękitny kursor i 16 kolorów ANSI ze wspólnej palety ShX, tych samych, których używają terminale w motywach VS Code, JetBrains i pozostałych. Motyw okna daje pasowi zakładek granat `#0B1020` z powłoki DS, łączy aktywną zakładkę z terminalem pod nią i rysuje neonową ramkę okna tam, gdzie Windows Terminal obsługuje kolory ramki (zob. niżej).

| Plik | Co to jest |
|---|---|
| `Fragments/ShX/shx.json` | [rozszerzenie JSON fragment](https://learn.microsoft.com/windows/terminal/json-fragment-extensions) ze schematem kolorów **ShX** |
| `settings-theme.json` | motyw okna **ShX** i dwa ustawienia, które go wybierają, do skopiowania do `settings.json` (fragmenty nie mogą dodawać motywów) |
| `buildinfo.json` | dokładny build: wersja, commit, hash źródeł |

## Instalacja

1. Skopiuj fragment do folderu fragmentów użytkownika (PowerShell, w rozpakowanym folderze `ShX-WindowsTerminal`):

   ```powershell
   $dest = "$env:LOCALAPPDATA\Microsoft\Windows Terminal\Fragments\ShX"
   New-Item -ItemType Directory -Force $dest | Out-Null
   Copy-Item .\Fragments\ShX\shx.json $dest
   ```

2. Uruchom ponownie Windows Terminal, potem **Ustawienia → Wartości domyślne → Wygląd → Schemat kolorów → ShX** (albo wybierz go tylko dla jednego profilu).
3. Opcjonalnie motyw okna (Windows Terminal 1.16+): **Ustawienia → Otwórz plik JSON**, dodaj obiekt z tablicy `themes` z `settings-theme.json` do tablicy `themes` w `settings.json` (jeśli jej nie ma, utwórz ją) i ustaw `"theme": "ShX"`.

   Kolory ramki okna (`window.frame` i `window.unfocusedFrame`) wymagają Windows 11 i, według [dokumentacji Microsoftu](https://learn.microsoft.com/windows/terminal/customize-settings/themes#window-border), [Windows Terminal Preview](https://aka.ms/terminal-preview). Wersja stabilna stosuje resztę motywu (zakładki, pas zakładek, ciemne kontrolki) i zostawia systemową ramkę.

Żeby usunąć schemat, skasuj folder `Fragments\ShX`; profile, które go używały, wrócą do domyślnego schematu.

## Co ustawia

- Schemat kolorów: tło, tekst, kursor, zaznaczenie i wszystkie 16 kolorów tabeli (`black` … `brightWhite`; Windows Terminal nazywa magentę `purple`).
- Motyw okna: aktywna i nieaktywne zakładki, pas zakładek, ciemne kontrolki aplikacji, bez Mica, oraz ramka okna (tylko Windows 11 z Windows Terminal Preview).

Motyw nie ustawia czcionki; DS używa do kodu Fira Code (`"font": { "face": "Fira Code" }` w profilu).

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only windows-terminal   # dist/ShX-Theme-WindowsTerminal-<wersja>.zip
```

Build sprawdza, że schemat definiuje każdy kolor tabeli i żadnego nieznanego klucza, a motyw używa tylko kluczy ze schematu ustawień Windows Terminal (`data/windows-terminal.json`, wzięte z `doc/cascadia/profiles.schema.json`), oraz kontrast: tekst i kolory ANSI co najmniej 4,5:1 na tle (WCAG AA), bright black 3:1.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
