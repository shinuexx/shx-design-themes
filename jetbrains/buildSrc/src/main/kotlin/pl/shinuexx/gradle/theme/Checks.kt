package pl.shinuexx.gradle.theme

import java.io.File

/**
 * The build's self-checks. Each returns a one-line summary or throws with every failure listed, so a typo in a
 * key, a dangling colour name or an unreadable colour stops the build instead of shipping.
 */
object Checks {
    /** palette/shx.json must evaluate here exactly as in the Python and Node builds. */
    fun palette(p: Palette, golden: File): String {
        val expected = Json.parse(golden.readText(Charsets.UTF_8))
        if (p.toJson() != expected) {
            throw IllegalStateException(
                "palette/shx.json evaluates differently from ${golden.name}: run python3 palette/resolve.py after changing the palette",
            )
        }
        return "palette matches ${golden.name}"
    }

    /** Every key must be one the IDE knows (data/known-keys.json), every colour name must resolve. */
    fun keys(theme: UiTheme, scheme: EditorScheme, knownKeys: File): String {
        @Suppress("UNCHECKED_CAST")
        val known = Json.parse(knownKeys.readText(Charsets.UTF_8)) as Map<String, Any?>
        fun set(name: String) = (known[name] as List<*>).map { it as String }.toSet()
        val ui = set("ui")
        val schemeColors = set("schemeColors")
        val schemeAttributes = set("schemeAttributes")

        val failures = mutableListOf<String>()
        theme.ui.keys.filter { it !in ui }.forEach { failures += "unknown UI key $it" }
        scheme.colors.keys.filter { it !in schemeColors }.forEach { failures += "unknown scheme colour $it" }
        scheme.attributes.keys.filter { it !in schemeAttributes }.forEach { failures += "unknown scheme attributes $it" }
        scheme.attributes.values.mapNotNull { it.base }.filter { it !in scheme.attributes }
            .forEach { failures += "baseAttributes $it is not set in the scheme" }
        for ((name, value) in theme.colors) {
            runCatching { theme.resolve(value) }.onFailure { failures += "colour $name: ${it.message}" }
        }
        for ((key, value) in theme.ui) {
            if (value is String) runCatching { theme.resolve(value) }.onFailure { failures += "UI key $key: ${it.message}" }
        }
        if (failures.isNotEmpty()) throw IllegalStateException("Key check failed:\n  " + failures.joinToString("\n  "))
        return "${theme.ui.size} UI keys, ${theme.colors.size} named colours, ${scheme.colors.size} scheme colours and " +
            "${scheme.attributes.size} scheme attributes, all known to the IDE"
    }

    /**
     * Contrast: text and syntax colours at least `contrast.text` (4.5:1, WCAG AA) against what they are drawn on,
     * comments and other de-emphasised text `contrast.deemphasised` (3:1, a deliberate exception below AA).
     */
    fun contrast(p: Palette, theme: UiTheme, scheme: EditorScheme): String {
        val textMin = p.contrast.getValue("text")
        val lowMin = p.contrast.getValue("deemphasised")
        val failures = mutableListOf<String>()

        fun solid(c: Color, base: Color) = if (c.isOpaque) c else c.over(base)
        fun check(label: String, fg: Color, bg: Color, min: Double) {
            val back = solid(bg, p.terminal)
            val ratio = solid(fg, back).contrast(back)
            if (ratio < min) failures += "$label: %.2f < %.2f".format(ratio, min)
        }

        // UI: text on the surfaces it is drawn on
        val ui = { name: String -> theme.resolve(name) }
        val pairs = listOf(
            Triple("text on tool window", "text-default", "tool-window-bg") to 7.0,
            Triple("text on main window", "text-default", "main-window-bg") to 7.0,
            Triple("text on popup", "text-default", "popup-bg") to 7.0,
            Triple("text on editor", "editor-text", "editor-bg") to 7.0,
            Triple("muted text on main window", "text-muted", "main-window-bg") to textMin,
            Triple("muted text on tool window", "text-muted", "tool-window-bg") to textMin,
            Triple("link on tool window", "text-link", "tool-window-bg") to textMin,
            Triple("text on selection", "text-default", "selection-bg-active") to textMin,
            Triple("text on inactive selection", "text-default", "selection-bg-inactive") to textMin,
            Triple("text on selected tab", "text-default", "tab-selected-bg-active") to textMin,
            Triple("text on notification", "text-default", "feedback-bg") to textMin,
            Triple("text on Got It tooltip", "text-default", "got-it-bg") to textMin,
            Triple("text on primary button", "text-over-accent", "accent-brand-bg") to textMin,
            Triple("text on error badge", "text-over-accent", "accent-error-bg") to textMin,
            Triple("text on warning badge", "text-over-accent", "accent-warning-bg") to textMin,
            Triple("text on success badge", "text-over-accent", "accent-success-bg") to textMin,
            Triple("text on counter", "text-over-accent-inverted", "accent-neutral-bg") to textMin,
            Triple("secondary text on tool window", "text-secondary", "tool-window-bg") to lowMin,
        )
        for ((pair, min) in pairs) check(pair.first, ui(pair.second), ui(pair.third), min)

        // Islands: islands must stand out from the main window (JetBrains recommends at least 1.20:1)
        for (island in listOf("tool-window-bg", "editor-bg")) {
            val ratio = ui("main-window-bg").contrast(ui(island))
            if (ratio < 1.2) failures += "main window vs $island: %.2f < 1.20".format(ratio)
        }

        // Editor: every foreground on its own background, or on the editor background
        val editorBg = scheme.effective("TEXT").background ?: error("TEXT has no background")
        val low = setOf(p.role("comment"), p.role("excluded"), p.faint, p.dim)
        var checked = 0
        for (key in scheme.attributes.keys) {
            val a = scheme.effective(key)
            val fg = a.foreground ?: continue
            if (key.startsWith("CONSOLE_") && a.background == fg) continue // ANSI colours: fg and bg of one code
            if (key.startsWith("LINE_") && key.endsWith("_COVERAGE")) continue // gutter marks, not text
            check("scheme $key", fg, a.background ?: editorBg, if (fg in low) lowMin else textMin)
            checked++
        }
        check("line numbers", scheme.colors.getValue("LINE_NUMBERS_COLOR"), editorBg, lowMin)
        check("current line number", scheme.colors.getValue("LINE_NUMBER_ON_CARET_ROW_COLOR"), scheme.colors.getValue("CARET_ROW_COLOR"), textMin)
        check("text on selection", p.text, scheme.colors.getValue("SELECTION_BACKGROUND"), textMin)

        if (failures.isNotEmpty()) throw IllegalStateException("Contrast check failed:\n  " + failures.joinToString("\n  "))
        return "contrast OK (${pairs.size} UI pairs, $checked scheme foregrounds; text and syntax >= %.1f:1, WCAG AA; ".format(textMin) +
            "comments, line numbers and other de-emphasised text >= %.0f:1 by design, below AA)".format(lowMin)
    }
}
