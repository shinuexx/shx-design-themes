package pl.shinuexx.gradle.theme

/** One `<option>` of a scheme's `<attributes>`: text attributes, or a reference to other attributes. */
data class Attr(
    val foreground: Color? = null,
    val background: Color? = null,
    val fontType: Int? = null,
    val effectColor: Color? = null,
    val effectType: Int? = null,
    val errorStripe: Color? = null,
    val base: String? = null,
) {
    companion object {
        const val PLAIN = 0
        const val BOLD = 1
        const val ITALIC = 2

        const val BOXED = 0
        const val UNDERLINE = 1
        const val WAVE = 2
        const val STRIKEOUT = 3
        const val BOLD_DOTTED = 5
    }
}

/**
 * The ShX editor colour scheme (`ShX.xml`), a child of the bundled Darcula scheme like Islands Dark.
 *
 * Syntax colours come from the palette's "syntax" roles, the same as in Visual Studio and VS Code. The
 * language-neutral `DEFAULT_*` keys cover every language whose plugin inherits them; keys of languages
 * whose Darcula colours are explicit (C/C++ in CLion, Kotlin, Python, JavaScript, Rust, Go, markup…) are set
 * on top. Translucent DS colours are flattened onto the editor background, since most scheme colours are
 * opaque.
 */
class EditorScheme(val name: String, val parent: String = "Darcula") {
    val colors = LinkedHashMap<String, Color>()
    val attributes = LinkedHashMap<String, Attr>()

    internal fun color(key: String, value: Color) {
        require(value.isOpaque || key in TRANSLUCENT_COLORS) { "$key: scheme colours must be opaque" }
        require(colors.put(key, value) == null) { "colour $key is set twice" }
    }

    internal fun attr(key: String, value: Attr) {
        require(attributes.put(key, value) == null) { "attributes $key are set twice" }
    }

    /** The attributes of [key] after following `baseAttributes` references within this scheme. */
    fun effective(key: String): Attr {
        var k = key
        repeat(16) {
            val a = attributes[k] ?: error("$key: the scheme does not set $k")
            k = a.base ?: return a
        }
        error("baseAttributes cycle at $key")
    }

    fun toXml(ideVersion: String): String = buildString {
        appendLine("""<scheme name="${esc(name)}" version="142" parent_scheme="${esc(parent)}">""")
        appendLine("  <metaInfo>")
        appendLine("""    <property name="ide">idea</property>""")
        appendLine("""    <property name="ideVersion">$ideVersion</property>""")
        appendLine("""    <property name="originalScheme">${esc(name)}</property>""")
        appendLine("  </metaInfo>")
        appendLine("  <colors>")
        for ((key, c) in colors) appendLine("""    <option name="${esc(key)}" value="${c.rgb}${if (c.isOpaque) "" else "%02X".format(c.a)}" />""")
        appendLine("  </colors>")
        appendLine("  <attributes>")
        for ((key, a) in attributes) {
            if (a.base != null) {
                appendLine("""    <option name="${esc(key)}" baseAttributes="${esc(a.base)}" />""")
                continue
            }
            appendLine("""    <option name="${esc(key)}">""")
            appendLine("      <value>")
            fun opt(n: String, v: String?) {
                if (v != null) appendLine("""        <option name="$n" value="$v" />""")
            }
            opt("FOREGROUND", a.foreground?.rgb)
            opt("BACKGROUND", a.background?.rgb)
            opt("FONT_TYPE", a.fontType?.toString())
            opt("EFFECT_COLOR", a.effectColor?.rgb)
            opt("EFFECT_TYPE", a.effectType?.toString())
            opt("ERROR_STRIPE_COLOR", a.errorStripe?.rgb)
            appendLine("      </value>")
            appendLine("    </option>")
        }
        appendLine("  </attributes>")
        appendLine("</scheme>")
    }

    companion object {
        /** Scheme colours the IDE reads with alpha (RRGGBBAA). */
        val TRANSLUCENT_COLORS = setOf("ScrollBar.Mac.thumbColor", "ScrollBar.Mac.hoverThumbColor")

        private fun esc(s: String) = s.replace("&", "&amp;").replace("\"", "&quot;").replace("<", "&lt;").replace(">", "&gt;")
    }
}

fun buildEditorScheme(p: Palette, name: String): EditorScheme {
    val s = EditorScheme(name)
    val e = p.terminal // editor background: the DS terminal colour
    fun on(c: Color) = if (c.isOpaque) c else c.over(e)
    fun fg(c: Color, font: Int? = null) = Attr(foreground = c, fontType = font)
    fun bg(c: Color, stripe: Color? = null) = Attr(background = on(c), errorStripe = stripe)
    fun base(key: String) = Attr(base = key)

    val text = p.role("text")
    val operator = p.role("operator")
    val local = p.role("local")
    val global = p.role("global")
    val comment = p.role("comment")
    val docTag = p.role("docTag")
    val keyword = p.role("keyword")
    val preprocessor = p.role("preprocessor")
    val macro = p.role("macro")
    val type = p.role("type")
    val function = p.role("function")
    val parameter = p.role("parameter")
    val field = p.role("field")
    val enumMember = p.role("enumMember")
    val namespace = p.role("namespace")
    val string = p.role("string")
    val escape = p.role("escape")
    val number = p.role("number")
    val label = p.role("label")
    val excluded = p.role("excluded")
    val brace = p.roles("brace")
    val error = p.role("error")

    // ----- Editor colours (VS Code theme values) -----
    with(s) {
        color("CARET_COLOR", p.primary)
        color("CARET_ROW_COLOR", p.surface.mix(e, 0.55))
        color("SELECTION_BACKGROUND", on(p.primary.alpha(0.3)))
        color("SELECTION_BACKGROUND_INACTIVE", on(p.muted.alpha(0.18)))
        color("LINE_NUMBERS_COLOR", p.dim)
        color("LINE_NUMBER_ON_CARET_ROW_COLOR", p.primary)
        color("GUTTER_BACKGROUND", e)
        color("CONSOLE_BACKGROUND_KEY", e)
        color("INDENT_GUIDE", p.surface2)
        color("VISUAL_INDENT_GUIDE", p.surface2)
        color("SELECTED_INDENT_GUIDE", on(p.muted.alpha(0.35)))
        color("MATCHED_BRACES_INDENT_GUIDE_COLOR", on(p.primary.alpha(0.4)))
        color("STRING_CONTENT_INDENT_GUIDE", p.surface2)
        color("RIGHT_MARGIN_COLOR", p.surface2)
        color("METHOD_SEPARATORS_COLOR", p.surface2)
        color("TEARLINE_COLOR", p.surface2)
        color("SELECTED_TEARLINE_COLOR", p.surface3)
        color("SOFT_WRAP_SIGN_COLOR", p.surface3)
        color("WHITESPACES", p.surface3)
        color("WHITESPACES_MODIFIED_LINES_COLOR", p.tint(p.warning, 0.3, e))
        color("FOLDED_TEXT_BORDER_COLOR", p.surface3)
        color("ADDED_LINES_COLOR", p.success.mix(e, 0.75))
        color("MODIFIED_LINES_COLOR", p.primary.mix(e, 0.75))
        color("DELETED_LINES_COLOR", p.danger.mix(e, 0.75))
        color("IGNORED_ADDED_LINES_BORDER_COLOR", p.success.mix(e, 0.75))
        color("IGNORED_MODIFIED_LINES_BORDER_COLOR", p.primary.mix(e, 0.75))
        color("IGNORED_DELETED_LINES_BORDER_COLOR", p.danger.mix(e, 0.75))
        color("ANNOTATIONS_COLOR", p.muted)
        color("ANNOTATIONS_LAST_COMMIT_COLOR", p.text)
        for ((i, strength) in listOf(0.30, 0.22, 0.15, 0.10, 0.06).withIndex()) {
            color("VCS_ANNOTATIONS_COLOR_${i + 1}", p.tint(p.primary, strength, e))
        }
        color("DOCUMENTATION_COLOR", p.surface)
        color("LOOKUP_COLOR", p.surface2)
        color("INFORMATION_HINT", p.surface2)
        color("QUESTION_HINT", p.tint(p.primary, 0.18, p.surface2))
        color("ERROR_HINT", p.tint(p.danger, 0.18, p.surface2))
        color("HINT_BORDER", p.border.over(p.surface2))
        color("NOTIFICATION_BACKGROUND", p.tint(p.primary, 0.16, p.surface))
        color("PROMOTION_PANE", p.tint(p.primary, 0.16, p.surface))
        color("DOC_COMMENT_GUIDE", p.surface3)
        color("DOC_COMMENT_LINK", p.primary)
        color("DIFF_SEPARATORS_BACKGROUND", p.surface)
        color("RECENT_LOCATIONS_SELECTION", p.surface2)
        color("INLINE_REFACTORING_SETTINGS_DEFAULT", p.surface2)
        color("INLINE_REFACTORING_SETTINGS_FOCUSED", p.surface3)
        color("INLINE_REFACTORING_SETTINGS_HOVERED", p.surface3)
        color("ScrollBar.Mac.thumbColor", p.muted.alpha(0.2))
        color("ScrollBar.Mac.hoverThumbColor", p.muted.alpha(0.32))
        // VCS file status (VS Code theme: added green, modified blue, conflicts red, ignored faint)
        for (key in listOf("ADDED", "COPIED", "addedOutside")) color("FILESTATUS_$key", p.success)
        for (key in listOf("MODIFIED", "NOT_CHANGED_IMMEDIATE", "NOT_CHANGED_RECURSIVE", "modifiedOutside")) color("FILESTATUS_$key", p.primary)
        color("FILESTATUS_RENAMED", p.teal)
        color("FILESTATUS_MERGED", p.secondary)
        color("FILESTATUS_UNKNOWN", p.orange)
        for (key in listOf("DELETED", "IDEA_FILESTATUS_DELETED_FROM_FILE_SYSTEM", "IDEA_FILESTATUS_IGNORED")) color("FILESTATUS_$key", p.faint)
        for (key in listOf("IDEA_FILESTATUS_MERGED_WITH_CONFLICTS", "IDEA_FILESTATUS_MERGED_WITH_BOTH_CONFLICTS",
            "IDEA_FILESTATUS_MERGED_WITH_PROPERTY_CONFLICTS", "changelistConflict")) color("FILESTATUS_$key", p.danger)
    }

    // ----- Language defaults: every language inherits these -----
    with(s) {
        attr("TEXT", Attr(foreground = text, background = e))
        attr("DEFAULT_IDENTIFIER", fg(text))
        attr("DEFAULT_KEYWORD", fg(keyword))
        attr("DEFAULT_NUMBER", fg(number))
        attr("DEFAULT_STRING", fg(string))
        attr("DEFAULT_VALID_STRING_ESCAPE", fg(escape))
        attr("DEFAULT_INVALID_STRING_ESCAPE", Attr(foreground = string, effectColor = error, effectType = Attr.WAVE))
        attr("DEFAULT_LINE_COMMENT", fg(comment))
        attr("DEFAULT_BLOCK_COMMENT", fg(comment))
        attr("DEFAULT_DOC_COMMENT", fg(comment))
        attr("DEFAULT_DOC_COMMENT_TAG", fg(docTag))
        attr("DEFAULT_DOC_COMMENT_TAG_VALUE", fg(parameter))
        attr("DEFAULT_DOC_MARKUP", fg(docTag))
        attr("DEFAULT_OPERATION_SIGN", fg(operator))
        attr("DEFAULT_DOT", fg(operator))
        for (key in listOf("DEFAULT_BRACES", "DEFAULT_BRACKETS", "DEFAULT_PARENTHS", "DEFAULT_SEMICOLON", "DEFAULT_COMMA")) attr(key, fg(text))
        attr("DEFAULT_LABEL", fg(label))
        attr("DEFAULT_CONSTANT", fg(enumMember))
        attr("DEFAULT_LOCAL_VARIABLE", fg(local))
        attr("DEFAULT_REASSIGNED_LOCAL_VARIABLE", Attr(foreground = local, effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("DEFAULT_GLOBAL_VARIABLE", fg(global))
        attr("DEFAULT_PARAMETER", fg(parameter))
        attr("DEFAULT_REASSIGNED_PARAMETER", Attr(foreground = parameter, effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("DEFAULT_FUNCTION_DECLARATION", fg(function))
        attr("DEFAULT_FUNCTION_CALL", fg(function))
        attr("DEFAULT_INSTANCE_METHOD", fg(function))
        attr("DEFAULT_STATIC_METHOD", fg(function))
        attr("DEFAULT_INSTANCE_FIELD", fg(field))
        attr("DEFAULT_STATIC_FIELD", fg(field))
        attr("DEFAULT_CLASS_NAME", fg(type))
        attr("DEFAULT_INTERFACE_NAME", fg(type))
        attr("DEFAULT_CLASS_REFERENCE", fg(type))
        attr("DEFAULT_METADATA", fg(macro))
        attr("DEFAULT_PREDEFINED_SYMBOL", fg(keyword))
        attr("DEFAULT_HIGHLIGHTED_REFERENCE", Attr(effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("DEFAULT_TAG", fg(type))
        attr("DEFAULT_ATTRIBUTE", fg(keyword))
        attr("DEFAULT_ENTITY", fg(escape))
        attr("DEFAULT_TEMPLATE_LANGUAGE_COLOR", Attr(background = p.bg))
        attr("CUSTOM_KEYWORD1_ATTRIBUTES", fg(keyword))
        attr("CUSTOM_KEYWORD2_ATTRIBUTES", fg(type))
        attr("CUSTOM_KEYWORD3_ATTRIBUTES", fg(function))
        attr("CUSTOM_KEYWORD4_ATTRIBUTES", fg(macro))
        attr("CUSTOM_STRING_ATTRIBUTES", base("DEFAULT_STRING"))
        attr("CUSTOM_VALID_STRING_ESCAPE_ATTRIBUTES", base("DEFAULT_VALID_STRING_ESCAPE"))
        attr("ANNOTATION_NAME_ATTRIBUTES", base("DEFAULT_METADATA"))
        attr("ANNOTATION_ATTRIBUTE_NAME_ATTRIBUTES", fg(parameter))
        attr("TYPE_PARAMETER_NAME_ATTRIBUTES", fg(type))
        attr("STATIC_FINAL_FIELD_ATTRIBUTES", fg(enumMember))
        attr("IMPLICIT_ANONYMOUS_CLASS_PARAMETER_ATTRIBUTES", Attr(foreground = parameter, effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("TEMPLATE_VARIABLE_ATTRIBUTES", fg(p.secondary))
        for ((i, c) in listOf(brace[0], brace[1], brace[2], function, global).withIndex()) attr("RAINBOW_COLOR$i", fg(c))
    }

    // ----- Diagnostics, search, navigation -----
    with(s) {
        attr("ERRORS_ATTRIBUTES", Attr(effectColor = error, effectType = Attr.WAVE, errorStripe = error))
        attr("WARNING_ATTRIBUTES", Attr(effectColor = p.warning, effectType = Attr.WAVE, errorStripe = p.warning))
        attr("INFO_ATTRIBUTES", Attr(effectColor = p.faint, effectType = Attr.WAVE, errorStripe = p.faint))
        attr("TYPO", Attr(effectColor = p.teal, effectType = Attr.WAVE))
        attr("RUNTIME_ERROR", Attr(effectColor = p.warning, effectType = Attr.BOLD_DOTTED, errorStripe = error))
        attr("TEXT_STYLE_ERROR", Attr(effectColor = error, effectType = Attr.BOLD_DOTTED))
        attr("TEXT_STYLE_WARNING", Attr(effectColor = p.warning, effectType = Attr.BOLD_DOTTED))
        attr("BAD_CHARACTER", Attr(foreground = error, effectColor = error, effectType = Attr.WAVE))
        attr("WRONG_REFERENCES_ATTRIBUTES", fg(error))
        attr("UNMATCHED_BRACE_ATTRIBUTES", fg(error))
        attr("DEPRECATED_ATTRIBUTES", Attr(effectColor = text, effectType = Attr.STRIKEOUT))
        attr("MARKED_FOR_REMOVAL_ATTRIBUTES", Attr(effectColor = error, effectType = Attr.STRIKEOUT))
        attr("NOT_USED_ELEMENT_ATTRIBUTES", fg(comment))
        attr("Unresolved reference access", Attr(foreground = comment, effectColor = p.faint, effectType = Attr.BOLD_DOTTED))
        attr("MATCHED_BRACE_ATTRIBUTES", Attr(background = on(p.primary.alpha(0.22)), effectColor = on(p.primary.alpha(0.55)), effectType = Attr.BOXED))
        attr("MATCHED_TAG_NAME", bg(p.primary.alpha(0.14)))
        attr("IDENTIFIER_UNDER_CARET_ATTRIBUTES", bg(p.primary.alpha(0.18), p.primary))
        attr("WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES", bg(p.secondary.alpha(0.22), p.secondary))
        attr("SEARCH_RESULT_ATTRIBUTES", bg(p.primary.alpha(0.14), p.primary))
        attr("WRITE_SEARCH_RESULT_ATTRIBUTES", bg(p.secondary.alpha(0.22), p.secondary))
        attr("TEXT_SEARCH_RESULT_ATTRIBUTES", Attr(background = on(p.warning.alpha(0.35)), errorStripe = p.warning))
        attr("FOLDED_TEXT_ATTRIBUTES", Attr(foreground = p.muted, background = p.surface2))
        attr("HYPERLINK_ATTRIBUTES", Attr(foreground = p.primary, effectColor = p.primary, effectType = Attr.UNDERLINE))
        attr("FOLLOWED_HYPERLINK_ATTRIBUTES", Attr(foreground = p.secondary, effectColor = p.secondary, effectType = Attr.UNDERLINE))
        attr("INACTIVE_HYPERLINK_ATTRIBUTES", Attr(effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("CTRL_CLICKABLE", Attr(foreground = p.primary, effectColor = p.primary, effectType = Attr.UNDERLINE))
        attr("TODO_DEFAULT_ATTRIBUTES", Attr(foreground = p.highlight, fontType = Attr.ITALIC, errorStripe = p.highlight))
        attr("BOOKMARKS_ATTRIBUTES", Attr(errorStripe = p.warning))
        attr("INJECTED_LANGUAGE_FRAGMENT", Attr(background = p.tint(p.teal, 0.08, e)))
        attr("LIVE_TEMPLATE_ATTRIBUTES", Attr(effectColor = p.primary, effectType = Attr.BOXED))
        attr("LIVE_TEMPLATE_INACTIVE_SEGMENT", Attr(effectColor = p.faint, effectType = Attr.BOXED))
        attr("CODE_LENS_BORDER_COLOR", Attr(effectColor = p.surface3, effectType = Attr.BOXED))
        attr("INLAY_DEFAULT", Attr(foreground = p.muted, background = on(p.surface2.alpha(0.45))))
        attr("INLINE_PARAMETER_HINT", Attr(foreground = p.muted, background = on(p.surface2.alpha(0.45))))
        attr("INLINE_PARAMETER_HINT_HIGHLIGHTED", Attr(foreground = p.text, background = p.surface3))
        attr("INLINE_PARAMETER_HINT_CURRENT", Attr(foreground = p.soft(p.primary), background = p.tint(p.primary, 0.25, e)))
        attr("INLAY_TEXT_WITHOUT_BACKGROUND", fg(comment))
        attr("BREADCRUMBS_DEFAULT", fg(p.muted))
        attr("BREADCRUMBS_HOVERED", Attr(foreground = p.text, background = p.surface2))
        attr("BREADCRUMBS_CURRENT", Attr(foreground = p.text, background = p.surface2))
        attr("BREADCRUMBS_INACTIVE", fg(comment))
        attr("DOC_CODE_BLOCK", Attr(foreground = p.text, background = e, effectColor = p.surface3))
        attr("DOC_CODE_INLINE", Attr(foreground = p.text, background = p.surface2))
        attr("DOC_TIPS_SHORTCUT", Attr(foreground = p.text, effectColor = p.faint))
    }

    // ----- Debugger, diff, coverage -----
    with(s) {
        attr("BREAKPOINT_ATTRIBUTES", bg(p.danger.alpha(0.16), p.danger))
        attr("EXECUTIONPOINT_ATTRIBUTES", bg(p.warning.alpha(0.18)))
        attr("NOT_TOP_FRAME_ATTRIBUTES", bg(p.success.alpha(0.16)))
        attr("DEBUGGER_INLINED_VALUES", fg(comment, Attr.ITALIC))
        attr("DEBUGGER_INLINED_VALUES_EXECUTION_LINE", fg(p.soft(p.primary, 0.6), Attr.ITALIC))
        attr("DEBUGGER_INLINED_VALUES_MODIFIED", fg(p.warning, Attr.ITALIC))
        attr("DEBUGGER_SMART_STEP_INTO_TARGET", bg(p.secondary.alpha(0.2)))
        attr("DEBUGGER_SMART_STEP_INTO_SELECTION", Attr(background = on(p.secondary.alpha(0.35)), effectColor = p.secondary, effectType = Attr.BOXED))
        attr("DIFF_INSERTED", bg(p.success.alpha(0.12), p.success))
        attr("DIFF_DELETED", bg(p.danger.alpha(0.12), p.danger))
        attr("DIFF_MODIFIED", bg(p.primary.alpha(0.12), p.primary))
        attr("DIFF_CONFLICT", bg(p.warning.alpha(0.14), p.warning))
        attr("LINE_FULL_COVERAGE", fg(p.success.mix(e, 0.6), Attr.BOLD))
        attr("LINE_PARTIAL_COVERAGE", fg(p.warning.mix(e, 0.6), Attr.BOLD))
        attr("LINE_NONE_COVERAGE", fg(p.danger.mix(e, 0.6), Attr.BOLD))
    }

    // ----- Console and logs (ANSI colours as in the VS Code terminal) -----
    with(s) {
        attr("CONSOLE_NORMAL_OUTPUT", fg(p.text))
        attr("CONSOLE_SYSTEM_OUTPUT", fg(p.muted))
        attr("CONSOLE_ERROR_OUTPUT", fg(p.danger))
        attr("CONSOLE_USER_INPUT", fg(p.success, Attr.ITALIC))
        attr("CONSOLE_RANGE_TO_EXECUTE", Attr(effectColor = p.success))
        // The palette's "ansi" section (optional in the palette file, needed here); JetBrains names ANSI white
        // "gray" and bright black "dark gray".
        require(p.ansi.keys.toList() == Palette.ANSI_NAMES) {
            "palette/shx.json needs the \"ansi\" section with the 16 terminal colours for the console"
        }
        fun ansi(key: String, name: String) {
            val c = p.ansi.getValue(name)
            attr(key, Attr(foreground = c, background = c))
        }
        ansi("CONSOLE_BLACK_OUTPUT", "black")
        ansi("CONSOLE_RED_OUTPUT", "red")
        ansi("CONSOLE_GREEN_OUTPUT", "green")
        ansi("CONSOLE_YELLOW_OUTPUT", "yellow")
        ansi("CONSOLE_BLUE_OUTPUT", "blue")
        ansi("CONSOLE_MAGENTA_OUTPUT", "magenta")
        ansi("CONSOLE_CYAN_OUTPUT", "cyan")
        ansi("CONSOLE_GRAY_OUTPUT", "white")
        ansi("CONSOLE_DARKGRAY_OUTPUT", "brightBlack")
        ansi("CONSOLE_RED_BRIGHT_OUTPUT", "brightRed")
        ansi("CONSOLE_GREEN_BRIGHT_OUTPUT", "brightGreen")
        ansi("CONSOLE_YELLOW_BRIGHT_OUTPUT", "brightYellow")
        ansi("CONSOLE_BLUE_BRIGHT_OUTPUT", "brightBlue")
        ansi("CONSOLE_MAGENTA_BRIGHT_OUTPUT", "brightMagenta")
        ansi("CONSOLE_CYAN_BRIGHT_OUTPUT", "brightCyan")
        ansi("CONSOLE_WHITE_OUTPUT", "brightWhite")
        attr("LOG_ERROR_OUTPUT", fg(p.danger))
        attr("LOG_WARNING_OUTPUT", fg(p.warning))
        attr("LOG_INFO_OUTPUT", fg(p.success))
        attr("LOG_VERBOSE_OUTPUT", fg(p.primary))
        attr("LOG_DEBUG_OUTPUT", fg(p.teal))
        attr("LOG_EXPIRED_ENTRY", fg(comment))
    }

    // ----- C and C++ (CLion, classic engine; CLion Nova reads the DEFAULT_* keys) -----
    with(s) {
        attr("OC.CPP_KEYWORD", fg(keyword))
        attr("OC.DIRECTIVE", fg(preprocessor))
        attr("OC.MACRONAME", fg(macro))
        attr("OC.MACRO_PARAMETER", fg(parameter))
        attr("OC.STRUCT_LIKE", fg(type))
        attr("OC.CLASS_REFERENCE", fg(type))
        attr("OC.TYPEDEF", fg(type))
        attr("OC.PROTOCOL_REFERENCE", fg(type))
        attr("OC.ENUM_CONST", fg(enumMember))
        attr("OC.STRUCT_FIELD", fg(field))
        attr("OC.PROPERTY", fg(field))
        attr("OC.PROPERTY_ATTRIBUTE", fg(keyword))
        attr("OC.METHOD_DECLARATION", fg(function))
        attr("OC.OVERLOADED_OPERATOR", fg(function))
        attr("OC.MESSAGE_ARGUMENT", fg(parameter))
        attr("OC.LABEL", fg(label))
        attr("OC.CONDITIONALLY_NOT_COMPILED", fg(excluded))
        attr("OC_FORMAT_TOKEN", fg(escape))
    }

    // ----- Other languages whose plugins set explicit Darcula colours -----
    with(s) {
        // Kotlin
        attr("KOTLIN_LABEL", fg(label))
        attr("KOTLIN_NAMED_ARGUMENT", fg(parameter))
        attr("KOTLIN_CLOSURE_DEFAULT_PARAMETER", fg(parameter))
        attr("KOTLIN_TYPE_PARAMETER", fg(type))
        attr("KOTLIN_CONSTRUCTOR", fg(type))
        attr("KOTLIN_ENUM_ENTRY", fg(enumMember))
        attr("KOTLIN_PACKAGE_FUNCTION_CALL", fg(function))
        attr("KOTLIN_DYNAMIC_FUNCTION_CALL", fg(function))
        attr("KOTLIN_VARIABLE_AS_FUNCTION", fg(function))
        attr("KOTLIN_VARIABLE_AS_FUNCTION_LIKE", fg(function))
        attr("KOTLIN_PACKAGE_PROPERTY", fg(global))
        attr("KOTLIN_PROPERTY_WITH_BACKING_FIELD", fg(field))
        attr("KOTLIN_BACKING_FIELD_VARIABLE", fg(field))
        attr("KOTLIN_DYNAMIC_PROPERTY_CALL", fg(field))
        attr("KOTLIN_MUTABLE_VARIABLE", Attr(effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("KOTLIN_SMART_CAST_VALUE", Attr(background = p.tint(p.success, 0.12, e)))
        attr("KOTLIN_SMART_CAST_RECEIVER", Attr(background = p.tint(p.success, 0.12, e)))
        attr("KOTLIN_SMART_CONSTANT", Attr(background = p.tint(p.success, 0.12, e)))
        for (key in listOf("KOTLIN_ARROW", "KOTLIN_EXCLEXCL", "KOTLIN_QUEST", "KOTLIN_FUNCTION_LITERAL_BRACES_AND_ARROW")) attr(key, fg(operator))

        // Java
        attr("CONSTRUCTOR_CALL_ATTRIBUTES", fg(function))
        attr("CONSTRUCTOR_DECLARATION_ATTRIBUTES", fg(function))

        // Python
        attr("PY.KEYWORD", fg(keyword))
        attr("PY.SELF_PARAMETER", fg(keyword))
        attr("PY.PREDEFINED_USAGE", fg(keyword))
        attr("PY.DECORATOR", fg(macro))
        attr("PY.ANNOTATION", fg(type))
        attr("PY.CLASS_DEFINITION", fg(type))
        attr("PY.BUILTIN_NAME", fg(function))
        attr("PY.PREDEFINED_DEFINITION", fg(function))
        attr("PY.FUNCTION_CALL", fg(function))
        attr("PY.METHOD_CALL", fg(function))
        attr("PY.KEYWORD_ARGUMENT", fg(parameter))
        attr("PY.FSTRING_FRAGMENT_BRACES", fg(escape))

        // JavaScript and TypeScript
        attr("JS.GLOBAL_VARIABLE", fg(global))
        attr("TS.GLOBAL_VARIABLE", fg(global))
        attr("JS.LOCAL_VARIABLE", fg(local))
        attr("JS.PARAMETER", fg(parameter))
        attr("JS.GLOBAL_FUNCTION", fg(function))
        attr("JS.INSTANCE_MEMBER_FUNCTION", fg(function))
        attr("JS.DECORATOR", fg(macro))
        attr("JS.REGEXP", fg(string))
        attr("JS.JSX_CLIENT_COMPONENT", fg(type))
        attr("TS.TYPE_PARAMETER", fg(type))
        attr("TS.MODULE_NAME", fg(namespace))
        attr("TS.TYPE_GUARD", fg(keyword))

        // Rust
        attr("org.rust.LIFETIME", fg(label))
        attr("org.rust.MACRO", fg(macro))
        attr("org.rust.ATTRIBUTE", fg(macro))
        attr("org.rust.CRATE", fg(namespace))
        attr("org.rust.MODULE", fg(namespace))
        for (key in listOf("STRUCT", "ENUM", "TRAIT", "TYPE_ALIAS", "UNION", "PRIMITIVE_TYPE", "TYPE_PARAMETER")) attr("org.rust.$key", fg(type))
        attr("org.rust.ENUM_VARIANT", fg(enumMember))
        attr("org.rust.CONSTANT", fg(enumMember))
        for (key in listOf("FUNCTION", "FUNCTION_CALL", "METHOD", "METHOD_CALL", "ASSOC_FUNCTION", "ASSOC_FUNCTION_CALL")) attr("org.rust.$key", fg(function))
        attr("org.rust.FIELD", fg(field))
        attr("org.rust.PARAMETER", fg(parameter))
        attr("org.rust.SELF_PARAMETER", fg(keyword))
        attr("org.rust.MUT_BINDING", Attr(foreground = local, effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("org.rust.STATIC", fg(global))
        attr("org.rust.MUT_STATIC", Attr(foreground = global, effectColor = p.faint, effectType = Attr.UNDERLINE))
        attr("org.rust.Q_OPERATOR", fg(operator))
        attr("org.rust.FORMAT_SPECIFIER", fg(escape))
        attr("org.rust.CFG_DISABLED_CODE", fg(excluded))

        // Go
        attr("GO_PACKAGE", fg(namespace))
        for (key in listOf("BUILTIN_FUNCTION", "BUILTIN_FUNCTION_CALL", "EXPORTED_FUNCTION_CALL", "LOCAL_FUNCTION_CALL")) attr("GO_$key", fg(function))
        for (key in listOf("TYPE_REFERENCE", "TYPE_SPECIFICATION", "BUILTIN_TYPE_REFERENCE", "EXPORTED_STRUCT_REFERENCE",
            "LOCAL_STRUCT_REFERENCE", "EXPORTED_INTERFACE_REFERENCE", "LOCAL_INTERFACE_REFERENCE")) attr("GO_$key", fg(type))
        attr("GO_FUNCTION_PARAMETER", fg(parameter))
        attr("GO_METHOD_RECEIVER", fg(parameter))
        attr("GO_STRUCT_EXPORTED_MEMBER", fg(field))
        attr("GO_STRUCT_LOCAL_MEMBER", fg(field))
        attr("GO_PACKAGE_EXPORTED_VARIABLE", fg(global))
        attr("GO_BUILTIN_CONSTANT", fg(keyword))
        attr("GO_LOCAL_CONSTANT", fg(enumMember))
        attr("GO_PACKAGE_LOCAL_CONSTANT", fg(enumMember))
        attr("GO_LABEL", fg(label))
        attr("GO_SHADOWING_VARIABLE", Attr(foreground = local, effectColor = p.warning, effectType = Attr.WAVE))

        // Shell
        attr("BASH.EXTERNAL_COMMAND", fg(function))
        attr("BASH.INTERNAL_COMMAND", fg(keyword))
    }

    // ----- Markup and data (VS Code theme: tags in the type colour, attributes in the keyword colour) -----
    with(s) {
        for (lang in listOf("XML", "HTML")) {
            attr("${lang}_TAG", fg(p.muted))
            attr("${lang}_TAG_NAME", fg(type))
            attr("${lang}_CUSTOM_TAG_NAME", fg(type))
            attr("${lang}_ATTRIBUTE_NAME", fg(keyword))
            attr("${lang}_ENTITY_REFERENCE", fg(escape))
        }
        attr("HTML_ATTRIBUTE_VALUE", base("DEFAULT_STRING"))
        attr("XML_PROLOGUE", fg(macro))
        attr("CSS.TAG_NAME", fg(type))
        attr("CSS.CLASS_NAME", fg(type))
        attr("CSS.HASH", fg(type))
        attr("CSS.PSEUDO", fg(type))
        attr("CSS.PROPERTY_NAME", fg(field))
        attr("CSS.PROPERTY_VALUE", fg(text))
        attr("CSS.IDENT", fg(text))
        attr("CSS.FUNCTION", fg(function))
        attr("CSS.KEYWORD", fg(keyword))
        attr("CSS.COLOR", fg(number))
        attr("CSS.URL", Attr(foreground = string, effectColor = string, effectType = Attr.UNDERLINE))
        attr("CSS.IMPORTANT", fg(keyword, Attr.BOLD))
        attr("JSON.PROPERTY_KEY", fg(type))
        attr("JSON.KEYWORD", fg(keyword))
        attr("YAML_SCALAR_KEY", fg(field))
        attr("YAML_ANCHOR", fg(macro))
        attr("PROPERTIES.KEY", fg(field))
        attr("PROPERTIES.KEY_VALUE_SEPARATOR", fg(operator))
        attr("PROPERTIES.INVALID_STRING_ESCAPE", Attr(foreground = string, effectColor = error, effectType = Attr.WAVE))
        for (level in 1..6) attr("MARKDOWN_HEADER_LEVEL_$level", fg(type, Attr.BOLD))
        attr("MARKDOWN_BOLD", fg(text, Attr.BOLD))
        attr("MARKDOWN_ITALIC", fg(text, Attr.ITALIC))
        attr("MARKDOWN_CODE_SPAN", fg(string))
        attr("MARKDOWN_CODE_BLOCK", Attr(foreground = string, background = p.bg))
        attr("MARKDOWN_CODE_FENCE", Attr(foreground = string, background = p.bg))
        attr("MARKDOWN_LINK_TEXT", Attr(foreground = p.primary, effectColor = p.primary, effectType = Attr.UNDERLINE))
        attr("MARKDOWN_AUTO_LINK", Attr(foreground = p.primary, effectColor = p.primary, effectType = Attr.UNDERLINE))
        attr("MARKDOWN_LINK_DESTINATION", fg(p.primary))
        attr("MARKDOWN_LIST_MARKER", fg(macro))
        attr("MARKDOWN_BLOCK_QUOTE", fg(p.muted, Attr.ITALIC))
        attr("MARKDOWN_BLOCK_QUOTE_MARKER", fg(comment))
        attr("REGEXP.META", fg(escape))
        attr("REGEXP.ESC_CHARACTER", fg(escape))
        attr("REGEXP.QUOTE_CHARACTER", fg(escape))
        attr("REGEXP.CHAR_CLASS", fg(keyword))
        attr("REGEXP.BRACES", fg(keyword))
        attr("REGEXP.BRACKETS", fg(keyword))
        attr("REGEXP.PARENTHS", fg(keyword))
        attr("REGEXP.REDUNDANT_ESCAPE", fg(comment))
    }
    return s
}
