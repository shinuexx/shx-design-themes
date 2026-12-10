# ShX Theme for JetBrains IDEs

**English** | [Polski](README.pl.md)

<!-- Plugin description -->
A dark Islands theme for JetBrains IDEs (IntelliJ IDEA, CLion, PyCharm, WebStorm, Rider, GoLand, RustRover…) in the style of the ShX Design System: terminal-black editor (`#070D18`), `#111827` tool windows, a slate main window and neon accents. It is the twin of the ShX themes for Visual Studio 2026 and VS Code: the same palette and the same code colours.

- UI theme based on **Islands Dark**: tool windows, popups, buttons, tabs, notifications and the status bar in the ShX palette.
- **ShX** editor colour scheme: keywords in violet, types in cyan, functions in green, strings in yellow, numbers in red, preprocessor and macros in pink, operators in teal, local and global variables in peach and orange.
- Language colours for C and C++, Kotlin, Java, Python, JavaScript and TypeScript, Rust, Go, markup, CSS, JSON, YAML and Markdown; ANSI console colours from the same accents.
<!-- Plugin description end -->

| Role | Colour |
|---|---|
| accent, buttons, links, types, current line number | primary `#38BDF8` |
| keywords | secondary `#A78BFA` |
| functions and methods | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, macros, annotations, TODO | highlight `#F472B6` |
| operators, `::`, `.`, `->` | teal `#50BFC2` (between primary and success) |
| local / global variables | peach `#EDCAAC` / orange `#FA9F4D` (between warning and danger) |

Every colour comes from the shared palette [`palette/shx.json`](../palette), the same file the Visual Studio and VS Code themes read.

## Install

IntelliJ-based IDEs 2025.3 or newer (build 253+; Islands Dark is the parent theme).

1. **Settings → Plugins → ⚙ → Install Plugin from Disk…** and pick `ShX-Theme-JetBrains-<version>.zip` (from `build/distributions/` or a GitHub Release).
2. **Settings → Appearance & Behavior → Appearance → Theme → ShX**. The theme switches the editor to the **ShX** colour scheme (**Settings → Editor → Color Scheme**).

The theme does not set fonts; the DS uses Fira Code (or JetBrains Mono) for code.

## Layout

An Islands theme: the editor and tool windows are rounded islands on the main window.

- Editor, consoles and the Run/Terminal output: the DS terminal colour `#070D18`, as in Visual Studio and VS Code.
- Tool windows and dialogs: `surface` `#111827`. Popups, the main toolbar, stripes and the status bar: `surface2` `#1F2937`, so islands stand out from the main window at 1.2:1 or more (JetBrains' recommendation).
- Selected editor tab: a primary-tinted pill with a primary underline. Default buttons in the accent with page-colour text, other buttons as a violet tint (the DS secondary button).

## Build

```bash
./gradlew build                          # build/distributions/ShX-Theme-JetBrains-<version>.zip
./gradlew build -PreleaseVersion=1.0.0   # release
./gradlew verifyPlugin                   # JetBrains Plugin Verifier on IDEA 2025.3 and 2026.3
./gradlew -p buildSrc test               # tests of the theme generator
./gradlew runIde                         # IDEA 2025.3 with the plugin installed
```

Java 21 (the foojay plugin downloads it if missing). The Gradle wrapper (9.8.1), `buildSrc/` with `shx.build-info` and the IntelliJ Platform Gradle Plugin 2.x do the rest; the first build downloads IntelliJ IDEA 2025.3 to compile against.

`generateTheme` (`buildSrc/src/main/kotlin/pl/shinuexx/gradle/theme/`) evaluates the shared palette and fails the build unless:

- the palette evaluates exactly as in the other builds (`../palette/shx.resolved.json`),
- every UI key and editor scheme key is one the IDE knows (`data/known-keys.json`: the platform's theme metadata and every key of the bundled Darcula, Dark, Islands Dark (2025.3, 2026.1, 2026.2 and the current development version) and High Contrast themes and schemes, plus language keys of plugins outside intellij-community),
- contrast holds: text and syntax at least 4.5:1 (WCAG AA) against what they are drawn on, comments, line numbers and other de-emphasised text deliberately only 3:1, below AA; islands at least 1.2:1 against the main window.

It writes `themes/ShX.theme.json` and `themes/ShX.xml` into the plugin and `build/preview.html`, a mock-up of the IDE painted with the generated values (the same C++ sample as the other previews).

BuildInfo follows `shx.build-info`: the build generates `pl.shinuexx.themes.jetbrains.BuildInfo` and logs its `summary()` first; the plugin writes `summary()` to `idea.log` when the IDE starts. `SOURCE_HASH` covers every input: `src/main`, the build scripts and `buildSrc/`, the Gradle wrapper (scripts, properties, JAR), the shared palette, `data/known-keys.json`, `README.md`, `CHANGELOG.md` (description and change notes) and the repository `LICENSE`. The wrapper checks the downloaded Gradle distribution against its official SHA-256 (`distributionSha256Sum`), and CI validates the wrapper JAR (`setup-gradle`). `BuildInfo.VERSION` is `X.Y.Z-SNAPSHOT+<sha>[.dirty]` for snapshots (`+src-<hash>` without git), `X.Y.Z` for releases; file names carry no sha.

### Versions and upgrades

The IDE orders plugin versions with its own comparator, where `SNAPSHOT` ranks below `rc` and both below a plain release, so `plugin.xml` gets:

- releases `X.Y.Z`, release candidates `X.Y.Z-rc.K`,
- snapshots `X.Y.Z-SNAPSHOT.<commit count>` (a sha would not sort),

i.e. `SNAPSHOT.N` < `rc` < release for one `X.Y.Z`, and every later commit installs over the previous snapshot. **Install Plugin from Disk** replaces the installed version in any order. `PluginMetaTest` checks the order against a port of the IDE's comparator.

The plugin `<description>` is the part of this README between the `Plugin description` markers; `<change-notes>` is the `[Unreleased]` section of `CHANGELOG.md` for snapshots and RCs, the `[X.Y.Z]` section for releases.

### Before a release

The key list and the Plugin Verifier prove that the IDE accepts the plugin and knows every key, not how the theme looks; the Verifier also runs on IntelliJ IDEA only. Before tagging a release, install the ZIP from the CI artifact by hand:

1. IntelliJ IDEA 2025.3 and the newest release: pick **ShX**, check the main window, tool windows, popups, Search Everywhere, notifications, a diff and the Run and Terminal tool windows.
2. CLion (newest release): a C++ file with the classic engine and with CLion Nova, the console and the debugger.
3. If you can, another IDE the description names (PyCharm, WebStorm, Rider…) with a file in its main language.
