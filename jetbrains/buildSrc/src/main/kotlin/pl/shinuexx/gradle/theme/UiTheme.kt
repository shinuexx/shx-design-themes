package pl.shinuexx.gradle.theme

/**
 * The ShX UI theme (`ShX.theme.json`): an Islands theme, `"parentTheme": "Islands Dark"`.
 *
 * Islands Dark (2026.1+) paints its UI from a small set of named colours: ramps (`gray-10` … `gray-160`,
 * `blue-*`, …) and semantic tokens (`tool-window-bg`, `text-muted`, `control-border`, …). A child theme's named
 * colours replace the parent's before any UI key is resolved, so redefining them recolours everything the parent
 * paints with them. Older parents use other names: Islands Dark 2025.3 (`PanelBackground`, `BorderDark`, …)
 * and the New UI it builds on (`Gray1` … `Gray14`, `Blue1` …), so those are mapped onto the same tokens.
 *
 * Wildcard keys (`*.background`) are deliberately not set: a child's wildcard is applied after every parent key
 * and would overwrite them all. Explicit UI keys cover what the parents paint with fixed hex values, the keys
 * every Islands theme must set itself (`Island.borderColor`, `ToolWindow.Button.selected*`), and the 2025.3
 * parent, which lacks the semantic tokens.
 *
 * Layout: editor island in the DS terminal colour, tool-window islands and dialogs in `surface`, the main
 * window (toolbar, stripes, status bar) and popups in `surface2`, so islands stand out at 1.2:1 or more as
 * the Islands guidelines ask.
 */
class UiTheme(val p: Palette) {
    /** Named colours: name to `#hex` or to another name. */
    val colors = LinkedHashMap<String, String>()

    /** UI keys: key to a colour name, `#hex` or a number. */
    val ui = LinkedHashMap<String, Any>()

    /** Icon colour palette: source colour or palette key to `#hex`. */
    val iconPalette = LinkedHashMap<String, String>()

    /** Follows named colours to a colour. */
    fun resolve(value: String): Color {
        var v = value
        repeat(16) {
            if (v.startsWith("#")) return Color.hex(v)
            v = colors[v] ?: error("\"$value\" refers to \"$v\", which this theme does not define")
        }
        error("Named colour cycle at \"$value\"")
    }

    fun toJson(name: String, author: String, editorScheme: String): Map<String, Any> = linkedMapOf(
        "name" to name,
        "dark" to true,
        "author" to author,
        "editorScheme" to editorScheme,
        "parentTheme" to PARENT_THEME,
        "colors" to colors,
        "ui" to ui,
        "icons" to linkedMapOf("ColorPalette" to iconPalette),
    )

    internal fun color(name: String, value: Color) = set(colors, name, value.hex)

    internal fun color(name: String, ref: String) = set(colors, name, ref)

    internal fun key(key: String, ref: String) = set(ui, key, ref)

    internal fun key(key: String, value: Color) = set(ui, key, value.hex)

    internal fun key(key: String, value: Number) = set(ui, key, value)

    private fun <V : Any> set(map: MutableMap<String, V>, key: String, value: V) {
        require(map.put(key, value) == null) { "\"$key\" is set twice" }
    }

    companion object {
        const val PARENT_THEME = "Islands Dark"
        val STEPS = (10..160 step 10).toList()
    }
}

fun buildUiTheme(p: Palette): UiTheme {
    val t = UiTheme(p)
    base(t, p)
    ramps(t, p)
    semantic(t, p)
    legacyNames(t)
    uiKeys(t, p)
    icons(t, p)
    return t
}

// ---------------------------------------------------------------------------------------------
// Named colours
// ---------------------------------------------------------------------------------------------

/** The DS tokens under their own names, so the JSON reads like the palette. */
private fun base(t: UiTheme, p: Palette) {
    for ((name, c) in p.tokens + p.derived) t.color("shx-" + kebab(name), c)
}

private fun kebab(name: String) = name.replace(Regex("([A-Z])")) { "-" + it.value.lowercase() }

/** One ramp of 16 steps per Islands family, tinted with the ShX colours (only parent keys that use a ramp directly read these). */
private fun ramps(t: UiTheme, p: Palette) {
    // Neutral ramp: DS surfaces at the dark end, muted and text where Islands puts its secondary and default text.
    val gray = mapOf(10 to p.terminal, 20 to p.bg, 30 to p.surface, 40 to p.surface2, 50 to p.surface3,
        100 to p.muted, 130 to p.text, 160 to Color.WHITE)
    for (step in UiTheme.STEPS) t.color("gray-$step", interpolate(gray, step))

    val accents = mapOf("blue" to p.primary, "purple" to p.secondary, "green" to p.success, "yellow" to p.warning,
        "red" to p.danger, "orange" to p.orange, "teal" to p.teal)
    // Below 100: the accent over the page colour, from a faint tint to almost full strength; 100 is the accent
    // itself (Islands' link and text colour step); above 100 it fades towards the text colour.
    val over = mapOf(10 to 0.07, 20 to 0.11, 30 to 0.15, 40 to 0.21, 50 to 0.29, 60 to 0.39, 70 to 0.52, 80 to 0.7, 90 to 0.86)
    val pale = mapOf(110 to 0.8, 120 to 0.64, 130 to 0.5, 140 to 0.36, 150 to 0.22, 160 to 0.1)
    for ((family, accent) in accents) {
        for (step in UiTheme.STEPS) {
            val c = when {
                step < 100 -> accent.mix(p.bg, over.getValue(step))
                step == 100 -> accent
                else -> accent.mix(p.text, pale.getValue(step))
            }
            t.color("$family-$step", c)
        }
    }
}

private fun interpolate(anchors: Map<Int, Color>, step: Int): Color {
    anchors[step]?.let { return it }
    val lo = anchors.keys.filter { it < step }.max()
    val hi = anchors.keys.filter { it > step }.min()
    return anchors.getValue(hi).mix(anchors.getValue(lo), (step - lo).toDouble() / (hi - lo))
}

/** The semantic tokens of Islands Dark 2026.1+, defined from the DS. */
private fun semantic(t: UiTheme, p: Palette) {
    fun c(name: String, value: Color) = t.color(name, value)
    fun r(name: String, ref: String) = t.color(name, ref)

    r("transparent", "#00000000")

    // Text
    r("text-default", "shx-text")
    r("text-muted", "shx-muted")
    r("text-secondary", "shx-faint")
    r("text-disabled", "shx-dim")
    r("text-over-accent", "shx-bg") // DS primary button: accent background, page-colour text
    r("text-over-accent-inverted", "shx-bg")
    r("text-link", "shx-primary")
    r("text-error", "shx-danger")
    r("text-warning", "shx-warning")
    r("text-success", "shx-success")
    r("editor-text", "shx-text")

    // Layers: 0 = tool-window islands and dialogs, 1 = main window and popups, 2 = notifications and tooltips
    r("layer-0-bg", "shx-surface")
    c("layer-0-border", p.border.over(p.surface))
    c("layer-0-bg-inline", p.surface2.mix(p.surface, 0.5))
    c("layer-0-border-inline", p.border.over(p.surface2.mix(p.surface, 0.5)))
    r("layer-1-bg", "shx-surface2")
    c("layer-1-border", p.border.over(p.surface2))
    c("layer-1-bg-inline", p.surface3.mix(p.surface2, 0.5))
    c("layer-1-border-inline", p.border.over(p.surface3.mix(p.surface2, 0.5)))
    r("layer-2-bg", "shx-surface3")
    c("layer-2-bg-inline", p.text.alpha(0.06).over(p.surface3))
    c("layer-2-border", p.border.over(p.surface3))
    c("layer-2-border-inline", p.border.over(p.text.alpha(0.06).over(p.surface3)))

    // Accents: solid for buttons and badges, DS tints for banners and secondary badges
    val accents = listOf("brand" to p.primary, "error" to p.danger, "warning" to p.warning, "success" to p.success)
    for ((name, accent) in accents) {
        c("accent-$name-bg", accent)
        c("accent-$name-border", accent)
        c("accent-$name-bg-secondary", p.tint(accent, 0.18, p.surface))
        c("accent-$name-border-secondary", p.tint(accent, 0.45, p.surface))
    }
    r("accent-neutral-bg", "shx-muted")
    c("accent-ai-bg", p.tint(p.secondary, 0.16, p.surface))
    c("accent-ai-border", p.tint(p.secondary, 0.45, p.surface))

    // Transparent overlays (VS Code theme: toolbar hover ink at 7%, pressed 12%)
    c("core-bg-transparent-hovered", p.text.alpha(0.07))
    c("core-bg-transparent-pressed", p.text.alpha(0.12))
    r("core-border-transparent", "shx-border")

    // Areas
    r("dialog-bg", "layer-0-bg")
    r("dialog-bg-inline", "layer-0-bg-inline")
    r("dialog-border", "layer-0-border")
    r("popup-bg", "layer-1-bg")
    r("popup-bg-inline", "layer-1-bg")
    r("popup-border", "layer-1-border")
    r("popup-border-inline", "layer-1-border")
    r("editor-bg", "shx-terminal") // every code surface uses the DS terminal colour
    r("editor-bg-inline", "shx-bg")
    c("editor-border", p.border.over(p.terminal))
    c("editor-border-inline", p.border.over(p.bg))
    r("editor-border-alt", "layer-1-border")
    r("tool-window-bg", "layer-0-bg")
    r("tool-window-bg-inline", "layer-0-bg-inline")
    r("tool-window-bg-alt", "shx-bg")
    r("tool-window-border", "layer-0-border")
    r("tool-window-border-inline", "layer-0-border-inline")
    r("main-window-bg", "layer-1-bg")
    r("main-window-bg-alt", "shx-surface3")
    r("main-window-border", "layer-1-border")

    // Controls (DS input: page-colour field, hairline border, primary focus)
    r("control-bg", "shx-bg")
    r("control-bg-disabled", "layer-0-bg")
    r("control-bg-raised", "layer-1-bg")
    c("control-border", p.muted.alpha(0.32).over(p.surface))
    r("control-border-disabled", "layer-0-border")
    c("control-border-raised", p.muted.alpha(0.32).over(p.surface2))
    c("control-border-over-accent", p.bg.alpha(0.4))
    r("control-bg-small", "shx-surface3")
    r("control-bg-small-disabled", "shx-surface2")
    r("control-border-small", "shx-dim")
    r("control-brand-bg", "accent-brand-bg")
    r("control-brand-border", "accent-brand-border")
    for ((name, accent) in listOf("error" to p.danger, "warning" to p.warning)) {
        r("control-$name-bg", "accent-$name-bg")
        r("control-$name-border", "accent-$name-border")
        c("control-$name-border-secondary", p.tint(accent, 0.6, p.surface))
    }
    r("control-success-bg", "accent-success-bg")
    r("control-success-border", "accent-success-border")

    // Toolbars
    r("toolbar-bg-hovered", "core-bg-transparent-hovered")
    r("toolbar-bg-pressed", "core-bg-transparent-pressed")
    r("toolbar-border", "core-border-transparent")
    c("toolbar-selected-bg", p.tint(p.primary, 0.22, p.surface2))
    c("toolbar-selected-bg-hovered", p.tint(p.primary, 0.3, p.surface2))
    r("toolbar-selected-bg-active", "accent-brand-bg")
    r("toolbar-run-bg", "accent-success-bg")
    c("toolbar-run-bg-hovered", p.soft(p.success, 0.8))
    r("toolbar-stop-bg", "accent-error-bg")
    c("toolbar-stop-bg-hovered", p.soft(p.danger, 0.8))

    // Feedback: notifications, banners, tooltips
    r("feedback-bg", "layer-2-bg")
    r("feedback-border", "layer-2-border")
    r("feedback-bg-inline", "layer-0-bg")
    for (name in listOf("brand", "success", "warning", "error")) {
        r("feedback-$name-bg", "accent-$name-bg-secondary")
        r("feedback-$name-border", "accent-$name-border-secondary")
    }
    r("feedback-control-border", "control-border-raised")
    r("feedback-ai-bg", "accent-ai-bg")
    r("feedback-ai-border", "accent-ai-border")

    // Selection (VS Code theme: active selection primary at 18-22%, inactive ink at 8%, hover ink at 5%)
    c("selection-bg-active", p.tint(p.primary, 0.22, p.surface))
    c("selection-bg-active-muted", p.tint(p.primary, 0.12, p.surface))
    c("selection-bg-inactive", p.text.alpha(0.08).over(p.surface))
    c("selection-bg-hovered", p.text.alpha(0.05))

    // Editor tabs: a primary-tinted pill with a primary underline
    c("tab-selected-bg-active", p.tint(p.primary, 0.14, p.terminal))
    c("tab-selected-bg-inactive", p.text.alpha(0.07).over(p.terminal))
    r("tab-selected-border-active", "shx-primary")
    r("tab-selected-border-inactive", "shx-surface3")
    r("tab-bg-hovered", "core-bg-transparent-hovered")
    c("tab-file-color-mask-bg", p.terminal.alpha(0.5))

    // "Got it" tooltips and onboarding
    c("got-it-bg", p.primary.mix(p.bg, 0.35))
    r("got-it-border", "got-it-bg")
    c("got-it-text-link", p.soft(p.primary, 0.5))
    r("got-it-text-step", "shx-muted")
    r("got-it-shortcut-bg", "accent-brand-bg-secondary")
    c("got-it-code-border", p.text.alpha(0.44))
    r("got-it-contrast-button-bg", "accent-brand-bg-secondary")

    // Inlays, toggles, misc
    c("inlay-bg", p.surface2.alpha(0.45))
    r("inlay-border", "shx-border")
    r("toggle-on-bg", "accent-brand-bg")
    r("toggle-off-bg", "shx-surface3")
    r("toggle-off-border", "transparent")
    r("toggle-on-border", "accent-brand-bg")
    r("toggle-on-disabled-bg", "transparent")
    r("toggle-off-disabled-bg", "transparent")
    r("toggle-on-disabled-border", "control-border-disabled")
    r("toggle-off-disabled-border", "control-border-disabled")
    r("toggle-focus-border", "control-brand-border")
    r("toggle-on-notch", "shx-bg")
    r("toggle-off-notch", "shx-text")
    r("toggle-on-disabled-notch", "icon-disabled")
    r("toggle-off-disabled-notch", "icon-disabled")
    r("editor-floating-toolbar-bg", "layer-2-bg")
    r("popup-completion-match-text", "shx-primary")
    r("presentation-assistant-bg", "got-it-bg")
    c("search-match-bg", p.warning.mix(p.bg, 0.7))
    r("tree-indent-guide-border", "shx-surface3")
    r("icon-default-stroke", "shx-muted")
    r("icon-disabled", "shx-dim")
    r("icon-over-accent", "shx-bg")
    r("icon-green-stroke", "shx-success")
}

/**
 * Names used by older parents. Islands Dark 2025.3 paints with its own names; the New UI (ExperimentalDark)
 * with `Gray1` … `Teal12`, each mapped to the Islands ramp step closest in lightness in JetBrains' own palette.
 */
private fun legacyNames(t: UiTheme) {
    val islands2025 = linkedMapOf(
        "ForegroundDefault" to "text-default",
        "BackgroundDark" to "tool-window-bg",
        "BackgroundMid" to "main-window-bg",
        "BackgroundLight" to "main-window-bg",
        "BackgroundLightest" to "layer-2-bg",
        "AltBackgroundLight" to "main-window-bg-alt",
        "BorderDark" to "tool-window-border",
        "BorderLight" to "layer-1-border",
        "BorderTransparent" to "transparent",
        "ToolWindowBackground" to "tool-window-bg",
        "PanelBackground" to "tool-window-bg",
        "InputBackground" to "control-bg",
        "ComboboxBackground" to "control-bg-raised",
        "ComponentBorder" to "control-border",
        "PopupBackground" to "popup-bg",
        "PopupBackgroundLight" to "popup-bg",
        "PopupBorder" to "popup-border",
        "TooltipBackground" to "feedback-bg",
        "TooltipBorder" to "feedback-border",
        "HoverBackgroundMid" to "toolbar-bg-hovered",
        "HoverBackgroundLight" to "toolbar-bg-pressed",
        "SelectionActive" to "selection-bg-active",
        "SelectionInactive" to "selection-bg-inactive",
    )
    for ((name, ref) in islands2025) t.color(name, ref)
    for ((name, ref) in NEW_UI_RAMP) t.color(name, ref)
}

/** New UI named colour to the Islands ramp step nearest in lightness (computed from JetBrains' palettes). */
private val NEW_UI_RAMP: Map<String, String> = run {
    val m = linkedMapOf<String, String>()
    fun family(prefix: String, ramp: String, vararg steps: Int) = steps.forEachIndexed { i, s -> m["$prefix${i + 1}"] = "$ramp-$s" }
    family("Gray", "gray", 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 130, 140, 150, 160)
    family("Blue", "blue", 40, 50, 60, 70, 80, 80, 90, 90, 100, 100, 110, 130, 140)
    family("Green", "green", 40, 40, 60, 70, 80, 90, 100, 110, 110, 130, 140, 150)
    family("Yellow", "yellow", 40, 60, 80, 90, 100, 110, 120, 130, 140, 150, 160)
    family("Red", "red", 40, 40, 50, 60, 70, 80, 90, 90, 100, 120, 130, 150)
    family("Orange", "orange", 40, 60, 70, 80, 90, 100, 100, 110, 120, 130, 150)
    family("Purple", "purple", 30, 40, 40, 60, 70, 70, 80, 90, 100, 110, 120, 130)
    family("Teal", "teal", 40, 40, 50, 70, 70, 80, 90, 100, 110, 120, 130, 140)
    // Islands Dark 2025.3's in-between greys
    m["Gray0"] = "gray-10"
    m["Gray0.25"] = "gray-10"
    m["Gray0.5"] = "gray-10"
    m["Gray0.75"] = "gray-10"
    m["Gray1.25"] = "gray-20"
    m["Gray1.5"] = "gray-30"
    m["Gray2.25"] = "gray-40"
    m["Gray2.5"] = "gray-40"
    m
}

// ---------------------------------------------------------------------------------------------
// UI keys
// ---------------------------------------------------------------------------------------------

private fun uiKeys(t: UiTheme, p: Palette) {
    fun k(key: String, ref: String) = t.key(key, ref)
    fun k(key: String, value: Color) = t.key(key, value)

    // Islands: required by every Islands theme (not inherited from the parent)
    k("Island.borderColor", "tool-window-bg")

    // Main window: toolbar, stripes and status bar share one frame colour, without separators
    k("MainWindow.background", "main-window-bg")
    k("MainToolbar.background", "main-window-bg")
    k("MainToolbar.inactiveBackground", "main-window-bg")
    k("MainToolbar.borderColor", "transparent")
    k("MainToolbar.Dropdown.transparentHoverBackground", "toolbar-bg-hovered")
    k("MainWindow.Tab.background", "shx-terminal")
    k("MainWindow.Tab.selectedBackground", "main-window-bg")
    k("MainWindow.Tab.hoverBackground", "toolbar-bg-hovered")
    k("MainWindow.Tab.separatorColor", "shx-border")
    k("MainWindow.Tab.foreground", "text-muted")
    k("MainWindow.FullScreeControl.Background", "layer-2-bg")
    k("StatusBar.background", "main-window-bg")
    k("StatusBar.borderColor", "transparent")
    k("StatusBar.Widget.foreground", "text-muted")
    k("StatusBar.Widget.hoverBackground", "toolbar-bg-hovered")
    k("StatusBar.Breadcrumbs.foreground", "text-muted")
    k("StatusBar.Breadcrumbs.hoverBackground", "toolbar-bg-hovered")
    k("StatusBar.Breadcrumbs.selectionBackground", "toolbar-bg-hovered")
    k("StatusBar.Breadcrumbs.selectionInactiveBackground", "toolbar-bg-hovered")
    k("StatusBar.LightEditBackground", "accent-brand-bg-secondary")

    // Tool windows
    k("ToolWindow.background", "tool-window-bg")
    k("ToolWindow.Header.background", "tool-window-bg")
    k("ToolWindow.Header.inactiveBackground", "tool-window-bg")
    k("ToolWindow.Header.borderColor", "tool-window-border")
    k("ToolWindow.HeaderTab.hoverBackground", "toolbar-bg-hovered")
    k("ToolWindow.HeaderTab.hoverInactiveBackground", "toolbar-bg-hovered")
    k("ToolWindow.HeaderTab.selectedBackground", "selection-bg-inactive")
    k("ToolWindow.HeaderTab.selectedInactiveBackground", "selection-bg-inactive")
    k("ToolWindow.Stripe.background", "main-window-bg")
    k("ToolWindow.Stripe.borderColor", "transparent")
    k("ToolWindow.Button.foreground", "text-muted")
    // The IDE adds JetBrains blue for these to any theme that leaves them out
    k("ToolWindow.Button.selectedBackground", "toolbar-selected-bg")
    k("ToolWindow.Button.selectedForeground", "text-default")
    k("ToolWindow.Button.DragAndDrop.buttonDropBackground", p.primary.alpha(0.5))
    k("ToolWindow.DragAndDrop.areaBackground", p.primary.alpha(0.3))
    k("ToolWindow.DragAndDrop.hintBackground", p.primary.alpha(0.1))

    // Editor tabs and editor widgets
    k("EditorTabs.background", "editor-bg")
    k("EditorTabs.underTabsBorderColor", "editor-border")
    k("EditorTabs.underlinedBorderColor", "tab-selected-border-active")
    k("EditorTabs.underlinedTabBackground", "tab-selected-bg-active")
    k("EditorTabs.inactiveUnderlinedTabBorderColor", "tab-selected-border-inactive")
    k("EditorTabs.inactiveUnderlinedTabBackground", "tab-selected-bg-inactive")
    k("EditorTabs.hoverBackground", "tab-bg-hovered")
    k("EditorTabs.hoverInactiveBackground", "tab-bg-hovered")
    k("EditorTabs.inactiveColoredFileBackground", "tab-file-color-mask-bg")
    k("Editor.SearchField.background", "editor-bg-inline")
    k("Editor.SearchField.borderColor", "editor-border-inline")
    k("Editor.Toolbar.borderColor", "editor-border-inline")
    k("Editor.ToolTip.background", "popup-bg")
    k("Editor.ToolTip.border", "popup-border")
    k("Editor.ToolTip.selectionBackground", "selection-bg-active-muted")
    k("Editor.ToolTip.iconHoverBackground", "toolbar-bg-hovered")
    k("EditorPane.inactiveBackground", "dialog-bg")
    k("Code.Block.borderColor", "editor-border")
    k("Code.Block.EditorPane.borderColor", "editor-border")

    // Popups, menus, completion, Search Everywhere
    k("Popup.background", "popup-bg")
    k("Popup.borderColor", "popup-border")
    k("Popup.inactiveBorderColor", "popup-border")
    k("Popup.Header.activeBackground", "popup-bg")
    k("Popup.Header.inactiveBackground", "popup-bg")
    k("Popup.Toolbar.background", "popup-bg")
    k("Popup.Toolbar.borderColor", "popup-border")
    k("Popup.Advertiser.background", "popup-bg")
    k("Popup.Advertiser.borderColor", "popup-bg")
    k("Popup.Advertiser.foreground", "text-secondary")
    k("PopupMenu.background", "popup-bg")
    k("PopupMenu.translucentBackground", "popup-bg")
    k("Menu.background", "popup-bg")
    k("Menu.borderColor", "popup-border")
    k("Menu.separatorColor", "popup-border")
    k("MenuItem.background", "popup-bg")
    k("MenuItem.acceleratorSelectionForeground", "text-default")
    k("MainMenu.transparentSelectionBackground", "toolbar-bg-hovered")
    k("ComplexPopup.Header.background", "popup-bg")
    k("CompletionPopup.foreground", "editor-text")
    k("CompletionPopup.matchForeground", "popup-completion-match-text")
    k("CompletionPopup.selectionBackground", "selection-bg-active")
    k("CompletionPopup.selectionInactiveBackground", "selection-bg-inactive")
    k("CompletionPopup.Advertiser.background", "popup-bg")
    k("CompletionPopup.Advertiser.foreground", "text-secondary")
    k("ParameterInfo.background", "popup-bg")
    k("ParameterInfo.borderColor", "popup-border")
    k("ParameterInfo.foreground", "text-default")
    k("SearchEverywhere.Header.background", "popup-bg")
    k("SearchEverywhere.SearchField.background", "popup-bg")
    k("SearchEverywhere.SearchField.borderColor", "popup-border")
    k("SearchEverywhere.SearchField.infoForeground", "text-secondary")
    k("SearchEverywhere.List.separatorColor", "popup-border")
    k("SearchEverywhere.List.settingsBackground", "popup-bg")
    k("SearchEverywhere.Advertiser.foreground", "text-secondary")
    k("SearchEverywhere.Tab.selectedBackground", "toolbar-selected-bg")
    k("SearchEverywhere.Tab.selectedForeground", "text-default")
    k("NewClass.Panel.background", "popup-bg")
    k("NewClass.SearchField.background", "popup-bg")
    k("AlertDialog.background", "popup-bg")
    k("SpeedSearch.background", "layer-2-bg")
    k("SpeedSearch.borderColor", "popup-border")
    k("SpeedSearch.foreground", "text-default")
    k("SpeedSearch.errorForeground", "text-error")

    // Tooltips, notifications, banners, badges
    k("ToolTip.background", "feedback-bg")
    k("ToolTip.borderColor", "feedback-border")
    k("ToolTip.foreground", "text-default")
    k("Notification.background", "feedback-bg")
    k("Notification.borderColor", "feedback-border")
    k("Notification.foreground", "text-default")
    k("Notification.linkForeground", "text-link")
    k("Notification.iconHoverBackground", "toolbar-bg-hovered")
    k("Notification.Button.background", "feedback-bg")
    k("Notification.Button.borderColor", "feedback-control-border")
    k("Notification.Button.foreground", "text-default")
    k("Notification.MoreButton.background", "feedback-bg-inline")
    k("Notification.MoreButton.foreground", "text-muted")
    for ((kind, token) in listOf("informative" to "feedback", "warning" to "feedback-warning", "error" to "feedback-error")) {
        k("Notification.ToolWindow.${kind}Background", "$token-bg")
        k("Notification.ToolWindow.${kind}BorderColor", "$token-border")
        k("Notification.ToolWindow.${kind}Foreground", "text-default")
    }
    k("NotificationsToolwindow.newNotification.background", "tool-window-bg-inline")
    k("NotificationsToolwindow.newNotification.hoverBackground", "toolbar-bg-hovered")
    k("GotItTooltip.background", "got-it-bg")
    k("GotItTooltip.borderColor", "got-it-border")
    k("GotItTooltip.foreground", "text-default")
    k("GotItTooltip.Header.foreground", "text-default")
    k("GotItTooltip.linkForeground", "got-it-text-link")
    k("GotItTooltip.codeBorderColor", "got-it-code-border")
    k("GotItTooltip.Button.foreground", "text-default")
    k("GotItTooltip.Button.startBorderColor", "got-it-code-border")
    k("GotItTooltip.Button.endBorderColor", "got-it-code-border")
    k("GotItTooltip.Button.contrastBackground", "got-it-contrast-button-bg")
    k("Tooltip.Learning.background", "got-it-bg")
    k("Tooltip.Learning.borderColor", "got-it-border")
    k("Tooltip.Learning.foreground", "text-default")
    k("Tooltip.Learning.Header.foreground", "text-default")
    k("Tooltip.Learning.spanBackground", "accent-brand-bg-secondary")
    k("Tooltip.Learning.spanForeground", "text-default")
    k("Tooltip.Learning.codeBorderColor", "got-it-code-border")
    for ((kind, token) in listOf("info" to "brand", "success" to "success", "warning" to "warning", "error" to "error")) {
        k("Banner.${kind}Background", "feedback-$token-bg")
        k("Banner.${kind}BorderColor", "feedback-$token-border")
    }
    k("Badge.blueBackground", "accent-brand-bg")
    k("Badge.blueForeground", "text-over-accent")
    k("Badge.blueSecondaryBackground", "accent-brand-bg-secondary")
    k("Badge.blueSecondaryForeground", "text-link")
    k("Badge.greenBackground", "accent-success-bg")
    k("Badge.greenForeground", "text-over-accent")
    k("Badge.greenSecondaryBackground", "accent-success-bg-secondary")
    k("Badge.greenSecondaryForeground", "text-success")
    k("Badge.greenOutlineForeground", "text-success")
    k("Badge.greenOutlineBorderColor", "accent-success-border")
    k("Badge.purpleSecondaryBackground", "accent-ai-bg")
    k("Badge.purpleSecondaryForeground", p.soft(p.secondary, 0.6))
    k("Badge.graySecondaryBackground", "toolbar-bg-pressed")
    k("Badge.graySecondaryForeground", "text-default")
    k("Badge.disabledBackground", "toolbar-bg-hovered")
    k("Badge.disabledForeground", "text-disabled")

    // Buttons (DS: primary button in the accent, secondary button as a violet tint) and other controls
    k("Button.default.startBackground", "control-brand-bg")
    k("Button.default.endBackground", "control-brand-bg")
    k("Button.default.startBorderColor", "control-brand-bg")
    k("Button.default.endBorderColor", "control-brand-bg")
    k("Button.default.foreground", "text-over-accent")
    k("Button.default.focusedBorderColor", "dialog-bg")
    k("Button.default.focusColor", p.primary.mix(p.surface, 0.5))
    k("Button.default.shadowColor", "transparent")
    k("Button.startBackground", p.tint(p.secondary, 0.16, p.surface))
    k("Button.endBackground", p.tint(p.secondary, 0.16, p.surface))
    k("Button.startBorderColor", p.tint(p.secondary, 0.4, p.surface))
    k("Button.endBorderColor", p.tint(p.secondary, 0.4, p.surface))
    k("Button.shadowColor", "transparent")
    k("Button.disabledBorderColor", "control-border-disabled")
    k("Button.disabledText", "text-disabled")
    k("Component.borderColor", "control-border")
    k("Component.disabledBorderColor", "control-border-disabled")
    k("Component.focusColor", "control-brand-border")
    k("Component.focusedBorderColor", "dialog-bg")
    k("Component.errorFocusColor", "control-error-border")
    k("Component.inactiveErrorFocusColor", "control-error-border-secondary")
    k("Component.warningFocusColor", "control-warning-border")
    k("Component.inactiveWarningFocusColor", "control-warning-border-secondary")
    k("Component.infoForeground", "text-secondary")
    for (field in listOf("TextField", "PasswordField", "FormattedTextField", "TextArea", "Spinner")) {
        k("$field.background", "control-bg")
    }
    k("TextField.disabledBackground", "control-bg-disabled")
    k("ComboBox.background", "popup-bg")
    k("ComboBox.nonEditableBackground", "control-bg-raised")
    k("ComboBox.disabledBackground", "control-bg-disabled")
    k("ComboBox.ArrowButton.background", "control-bg")
    k("ComboBox.ArrowButton.nonEditableBackground", "control-bg-raised")
    k("ComboBox.ArrowButton.iconColor", "text-muted")
    k("ComboBox.ArrowButton.disabledIconColor", "text-disabled")
    k("SegmentedButton.selectedButtonColor", "control-bg-raised")
    k("SegmentedButton.focusedSelectedButtonColor", "toolbar-selected-bg")
    k("SegmentedButton.selectedStartBorderColor", "control-border-raised")
    k("SegmentedButton.selectedEndBorderColor", "control-border-raised")
    k("ActionButton.hoverBackground", "toolbar-bg-hovered")
    k("ActionButton.hoverBorderColor", "transparent")
    k("ActionButton.pressedBackground", "toolbar-bg-pressed")
    k("ActionButton.pressedBorderColor", "transparent")
    k("ActionButton.focusedBorderColor", "control-brand-border")
    k("DisclosureButton.defaultBackground", "toolbar-bg-hovered")
    k("DisclosureButton.hoverOverlay", p.text.alpha(0.05))
    k("DisclosureButton.pressedOverlay", p.text.alpha(0.1))
    k("InlineBanner.hoverBackground", "toolbar-bg-hovered")
    k("InlineBanner.pressedBackground", "toolbar-bg-pressed")
    k("TabbedPane.underlineColor", "control-brand-bg")
    k("TabbedPane.disabledUnderlineColor", "text-disabled")
    k("TabbedPane.hoverColor", "toolbar-bg-hovered")
    k("ProgressBar.progressColor", "control-brand-bg")
    k("ProgressBar.indeterminateStartColor", p.soft(p.primary, 0.6))
    k("ProgressBar.indeterminateEndColor", "control-brand-bg")
    k("ProgressBar.passedColor", "accent-success-bg")
    k("ProgressBar.passedEndColor", p.soft(p.success, 0.6))
    k("ProgressBar.failedColor", "accent-error-bg")
    k("ProgressBar.failedEndColor", p.soft(p.danger, 0.6))
    k("ProgressBar.trackColor", "control-bg-small")
    k("ProgressBar.progressCounterBackground", "accent-brand-bg")
    k("ProgressBar.progressCounterForeground", "text-over-accent")
    k("Slider.buttonColor", "text-muted")
    k("Slider.buttonBorderColor", "tool-window-bg")
    k("Slider.trackColor", "control-bg-small")
    k("Slider.tickColor", "text-secondary")
    k("Counter.background", "accent-neutral-bg")
    k("Counter.foreground", "text-over-accent-inverted")
    k("MemoryIndicator.usedBackground", p.primary.alpha(0.3))
    k("MemoryIndicator.allocatedBackground", "control-bg-small")

    // Scroll bars (VS Code theme: slider muted at 20%, 32% on hover)
    for (prefix in listOf("ScrollBar", "ScrollBar.Transparent")) {
        k("$prefix.thumbColor", p.muted.alpha(0.2))
        k("$prefix.thumbBorderColor", p.muted.alpha(0.2))
        k("$prefix.hoverThumbColor", p.muted.alpha(0.32))
        k("$prefix.hoverThumbBorderColor", p.muted.alpha(0.32))
        k("$prefix.trackColor", "transparent")
        k("$prefix.hoverTrackColor", if (prefix == "ScrollBar") "transparent" else "selection-bg-hovered")
    }

    // Links, lists, tags, drag and drop
    for (state in listOf("active", "hover", "pressed", "visited", "secondary")) k("Link.${state}Foreground", "text-link")
    k("Link.focusedBorderColor", "control-brand-border")
    k("Link.Tag.background", "control-bg-raised")
    k("Link.Tag.foreground", "text-muted")
    k("Hyperlink.linkColor", "text-link")
    k("List.hoverBackground", "selection-bg-hovered")
    k("List.hoverInactiveBackground", "selection-bg-hovered")
    k("List.Button.hoverBackground", "toolbar-bg-hovered")
    k("List.Button.separatorColor", "toolbar-border")
    k("List.Tag.background", "control-bg-raised")
    k("List.Tag.foreground", "text-muted")
    k("DragAndDrop.borderColor", "control-brand-border")
    k("DragAndDrop.rowBackground", p.primary.alpha(0.15))
    k("DragAndDrop.areaBackground", p.primary.alpha(0.08))
    k("DragAndDrop.areaBorderColor", p.primary.alpha(0.6))
    k("DragAndDrop.areaForeground", "text-default")
    k("Borders.color", "dialog-border")
    k("Borders.ContrastBorderColor", "dialog-border")
    k("OnePixelDivider.background", "dialog-border")
    k("SplitPane.highlight", "tool-window-border")
    k("Toolbar.Floating.background", "layer-2-bg")
    k("Label.selectedForeground", "text-default")
    k("TitledBorder.titleColor", "text-default")
    k("OptionPane.messageForeground", "text-default")

    // Plugins, bookmarks, debugger
    k("Plugins.SectionHeader.background", "dialog-bg-inline")
    k("Plugins.SectionHeader.foreground", "text-muted")
    k("Plugins.hoverBackground", "selection-bg-hovered")
    k("Plugins.tagBackground", "control-bg-raised")
    k("Plugins.tagForeground", "text-muted")
    k("Plugins.Button.installForeground", "text-success")
    k("Plugins.Button.installBorderColor", "control-success-border")
    k("Plugins.Button.installFillBackground", "control-success-bg")
    k("Plugins.Button.installFillForeground", "text-over-accent")
    k("Plugins.Button.updateBackground", "control-brand-bg")
    k("Plugins.Button.updateBorderColor", "control-brand-bg")
    k("Plugins.Button.updateForeground", "text-over-accent")
    k("Bookmark.iconBackground", "shx-warning")
    k("Bookmark.Mnemonic.iconBackground", p.tint(p.warning, 0.25, p.surface))
    k("Bookmark.Mnemonic.iconBorderColor", "shx-warning")
    k("Bookmark.Mnemonic.iconForeground", "text-default")
    k("Bookmark.MnemonicAssigned.background", "control-warning-bg")
    k("Bookmark.MnemonicAssigned.foreground", "text-over-accent")
    k("Bookmark.MnemonicCurrent.background", "control-brand-bg")
    k("Bookmark.MnemonicCurrent.foreground", "text-over-accent")
    k("Bookmark.MnemonicAvailable.borderColor", "control-border")
    k("Debugger.Variables.valueForeground", p.role("local"))
    k("Debugger.Variables.changedValueForeground", "text-link")
    k("Debugger.Variables.modifyingValueForeground", "text-link")
    k("Debugger.Variables.collectingDataForeground", "text-secondary")
    k("Debugger.Variables.evaluatingExpressionForeground", "text-secondary")
    k("Debugger.Variables.typeForeground", "text-secondary")
    k("Debugger.Variables.errorMessageForeground", "text-error")
    k("Debugger.Variables.exceptionForeground", "text-error")
    k("Debugger.EvaluateExpression.background", "tool-window-bg")

    // File colours (project view, tabs): DS tints of the accents
    val files = listOf("Blue" to p.primary, "Green" to p.success, "Yellow" to p.warning, "Orange" to p.orange,
        "Rose" to p.danger, "Violet" to p.secondary)
    for ((name, accent) in files) k("FileColor.$name", p.tint(accent, 0.12, p.surface))
    k("FileColor.Gray", p.text.alpha(0.06).over(p.surface))

    // Version control and code review
    k("VersionControl.GitLog.headIconColor", "shx-warning")
    k("VersionControl.GitLog.localBranchIconColor", "shx-success")
    k("VersionControl.GitLog.remoteBranchIconColor", "shx-secondary")
    k("VersionControl.GitLog.tagIconColor", "text-muted")
    k("VersionControl.GitLog.otherIconColor", "text-muted")
    k("VersionControl.Log.Commit.currentBranchBackground", p.tint(p.primary, 0.08, p.surface))
    k("VersionControl.FileHistory.Commit.selectedBranchBackground", p.tint(p.primary, 0.08, p.surface))
    k("VersionControl.Log.Commit.Reference.foreground", "text-secondary")
    k("VersionControl.Log.Commit.unmatchedForeground", "text-secondary")
    k("VersionControl.MarkerPopup.borderColor", "popup-border")
    k("VersionControl.Merge.Status.NoConflicts.foreground", "text-success")
    k("VersionControl.RefLabel.foreground", "text-muted")
    k("CombinedDiff.BlockBorder.selectedActiveColor", "shx-primary")
    k("CombinedDiff.BlockBorder.selectedInactiveColor", "shx-surface3")
    k("Review.Branch.Background", "control-bg-raised")
    k("Review.Branch.Background.Hover", "layer-2-bg")
    k("Review.State.Background", "layer-2-bg")
    k("Review.State.Foreground", "text-muted")
    k("Review.ChatItem.Hover", "toolbar-bg-hovered")
    k("Review.Timeline.Thread.Diff.AnchorLine", p.tint(p.warning, 0.3, p.surface))
    k("WelcomeScreen.Projects.actions.background", "tool-window-bg-inline")
    k("WelcomeScreen.Projects.actions.selectionBackground", "accent-brand-bg-secondary")
    k("WelcomeScreen.Projects.actions.selectionBorderColor", "control-brand-border")

    // Swing system colours, still read by some dialogs
    k("control", "tool-window-bg")
    k("window", "tool-window-bg")
    k("controlText", "text-default")
    k("text", "text-default")
    k("textText", "text-default")
    k("infoText", "text-default")
    k("textInactiveText", "text-disabled")
    k("activeCaption", "main-window-bg")
    k("inactiveCaption", "main-window-bg")

    // "Alternative" Islands background (the IDE's setting for a different tool window background)
    for (key in listOf("MainWindow.background", "MainToolbar.background", "ToolWindow.Stripe.background", "StatusBar.background")) {
        k("alt.$key", "main-window-bg-alt")
    }
    k("alt.ToolWindow.background", "tool-window-bg-alt")
    k("alt.ToolWindow.Header.inactiveBackground", "tool-window-bg-alt")
    k("alt.Island.borderColor", "tool-window-bg-alt")
    for (key in listOf("Borders.color", "Borders.ContrastBorderColor", "ToolWindow.Header.borderColor")) {
        k("alt.$key", "editor-border-alt")
    }
}

/** Icons: the New UI default stroke and the check box colours. */
private fun icons(t: UiTheme, p: Palette) {
    val ip = t.iconPalette
    ip["#CED0D6"] = t.resolve("icon-default-stroke").hex
    ip["Checkbox.Background.Default"] = t.resolve("control-bg").hex
    ip["Checkbox.Border.Default"] = t.resolve("control-border").hex
    ip["Checkbox.Background.Selected"] = p.primary.hex
    ip["Checkbox.Border.Selected"] = p.primary.hex
    ip["Checkbox.Foreground.Selected"] = p.bg.hex
    ip["Checkbox.Focus.Wide"] = p.primary.mix(p.surface, 0.5).hex
    ip["Checkbox.Background.Disabled"] = t.resolve("control-bg-disabled").hex
    ip["Checkbox.Border.Disabled"] = t.resolve("control-border-disabled").hex
    ip["Checkbox.Foreground.Disabled"] = p.dim.hex
}
