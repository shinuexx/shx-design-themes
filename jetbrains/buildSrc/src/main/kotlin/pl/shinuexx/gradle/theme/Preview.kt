package pl.shinuexx.gradle.theme

/**
 * An HTML mock-up of an Islands IDE window painted with the generated theme's own values (UI keys, named
 * colours and editor scheme attributes, not the palette), so build/preview.html shows what the plugin
 * contains. The code sample is the one of the Visual Studio and VS Code previews, to compare all three.
 */
object Preview {
    private val SAMPLE = """
⟦pp|#include⟧ ⟦str|<cstdint>⟧
⟦pp|#include⟧ ⟦str|"nbt/tag.hpp"⟧

⟦kw|namespace⟧ ⟦ns|shx⟧⟦op|::⟧⟦ns|nbt⟧ ⟦b1|{⟧

⟦cm|/// Reads one named tag from a big-endian stream.⟧
⟦kw|template⟧ ⟦op|<⟧⟦kw|typename⟧ ⟦type|Stream⟧⟦op|>⟧
⟦type|Tag⟧ ⟦fn|read_named⟧⟦b1|(⟧⟦type|Stream⟧⟦op|&⟧ ⟦param|in⟧, ⟦ns|std⟧⟦op|::⟧⟦type|size_t⟧ ⟦param|depth⟧⟦b1|)⟧ ⟦b1|{⟧
    ⟦macro|SHX_ASSERT⟧⟦b2|(⟧⟦param|in⟧⟦op|.⟧⟦mfn|good⟧⟦b3|()⟧⟦b2|)⟧;
    ⟦ctl|if⟧ ⟦b2|(⟧⟦param|depth⟧ ⟦op|>⟧ ⟦macro|SHX_MAX_DEPTH⟧⟦b2|)⟧ ⟦b2|{⟧
        ⟦ctl|throw⟧ ⟦type|ParseError⟧⟦b3|(⟧⟦str|"nesting too deep⟧⟦esc|\n⟧⟦str|"⟧⟦b3|)⟧;
    ⟦b2|}⟧
    ⟦kw|const⟧ ⟦kw|auto⟧ ⟦sel|⟦local|id⟧ ⟦op|=⟧ ⟦kw|static_cast⟧⟦op|<⟧⟦type|TagId⟧⟦op|>⟧⟦b2|(⟧⟦param|in⟧⟦op|.⟧⟦mfn|read_u8⟧⟦b3|()⟧⟦b2|)⟧⟧;
    ⟦ns|std⟧⟦op|::⟧⟦type|string⟧ ⟦local|name⟧ ⟦op|=⟧ ⟦param|in⟧⟦op|.⟧⟦mfn|read_string⟧⟦b2|()⟧;  ⟦cm|// modified UTF-8⟧
    ⟦param|in⟧⟦op|.⟧⟦field|offset⟧ ⟦op|+=⟧ ⟦num|1⟧;
    ⟦ctl|switch⟧ ⟦b2|(⟧⟦local|id⟧⟦b2|)⟧ ⟦b2|{⟧
        ⟦ctl|case⟧ ⟦type|TagId⟧⟦op|::⟧⟦enum|Int⟧:    ⟦ctl|return⟧ ⟦type|Tag⟧⟦b3|{⟧⟦local|name⟧, ⟦param|in⟧⟦op|.⟧⟦mfn|read_i32⟧⟦b1|()⟧⟦b3|}⟧;
        ⟦ctl|case⟧ ⟦type|TagId⟧⟦op|::⟧⟦enum|String⟧: ⟦ctl|return⟧ ⟦type|Tag⟧⟦b3|{⟧⟦local|name⟧, ⟦param|in⟧⟦op|.⟧⟦mfn|read_string⟧⟦b1|()⟧⟦b3|}⟧;
        ⟦ctl|default⟧:             ⟦ctl|return⟧ ⟦fn|read_compound⟧⟦b3|(⟧⟦param|in⟧, ⟦param|depth⟧ ⟦op|+⟧ ⟦num|1⟧⟦b3|)⟧;
    ⟦b2|}⟧
⟦b1|}⟧

⟦kw|constexpr⟧ ⟦ns|std⟧⟦op|::⟧⟦type|uint8_t⟧ ⟦glob|kEndTag⟧ ⟦op|=⟧ ⟦num|0x00⟧;  ⟦err|kEndTagg⟧
⟦b1|}⟧ ⟦cm|// namespace shx::nbt⟧
""".trim('\n')

    /**
     * Sample role to the scheme attributes that colour it in CLion. JetBrains IDEs colour all brackets alike
     * (DEFAULT_BRACES); namespaces have no C++ key, so the namespace colour is shown as other languages use it.
     */
    private val ROLES = linkedMapOf(
        "kw" to "OC.CPP_KEYWORD",
        "ctl" to "OC.CPP_KEYWORD",
        "pp" to "OC.DIRECTIVE",
        "macro" to "OC.MACRONAME",
        "type" to "OC.STRUCT_LIKE",
        "fn" to "DEFAULT_FUNCTION_DECLARATION",
        "mfn" to "DEFAULT_INSTANCE_METHOD",
        "param" to "DEFAULT_PARAMETER",
        "field" to "OC.STRUCT_FIELD",
        "enum" to "OC.ENUM_CONST",
        "ns" to "org.rust.MODULE",
        "str" to "DEFAULT_STRING",
        "esc" to "DEFAULT_VALID_STRING_ESCAPE",
        "num" to "DEFAULT_NUMBER",
        "cm" to "DEFAULT_LINE_COMMENT",
        "op" to "DEFAULT_OPERATION_SIGN",
        "local" to "DEFAULT_LOCAL_VARIABLE",
        "glob" to "DEFAULT_GLOBAL_VARIABLE",
        "b1" to "DEFAULT_BRACES",
        "b2" to "DEFAULT_PARENTHS",
        "b3" to "DEFAULT_PARENTHS",
    )

    private val LEGEND = listOf("kw" to "keyword", "type" to "type", "fn" to "function", "param" to "parameter",
        "local" to "local", "glob" to "global", "field" to "field", "enum" to "enum member", "str" to "string",
        "num" to "number", "op" to "operator", "pp" to "preprocessor / macro", "ns" to "namespace", "cm" to "comment")

    private val TOKEN = Regex("⟦(\\w+)\\|((?:[^⟦⟧]|⟦[^⟧]*⟧)*)⟧")

    private fun esc(s: String) = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    private fun renderLine(line: String): String {
        val out = StringBuilder()
        var pos = 0
        for (m in TOKEN.findAll(line)) {
            out.append(esc(line.substring(pos, m.range.first)))
            val inner = m.groupValues[2]
            out.append("""<span class="${m.groupValues[1]}">${if ('⟦' in inner) renderLine(inner) else esc(inner)}</span>""")
            pos = m.range.last + 1
        }
        return out.append(esc(line.substring(pos))).toString()
    }

    private fun css(c: Color) = if (c.isOpaque) c.hex else "rgba(${c.r}, ${c.g}, ${c.b}, ${"%.3f".format(java.util.Locale.ROOT, c.a / 255.0)})"

    fun render(theme: UiTheme, scheme: EditorScheme, summary: String): String {
        fun u(key: String): String {
            val v = theme.ui[key] as? String ?: theme.colors[key] ?: error("Preview uses $key, which the theme does not set")
            return css(theme.resolve(v))
        }
        fun n(name: String) = css(theme.resolve(name))
        fun sc(key: String) = css(scheme.colors[key] ?: error("Preview uses scheme colour $key, which the scheme does not set"))
        fun fg(key: String) = css(scheme.effective(key).foreground ?: error("$key has no foreground"))
        fun bgOf(key: String) = css(scheme.effective(key).background ?: error("$key has no background"))
        fun console(key: String) = fg(key)

        val roleCss = ROLES.entries.joinToString("\n") { (role, key) -> "  .code .$role { color: ${fg(key)}; }" }
        val chipCss = ROLES.entries.joinToString("\n") { (role, key) -> "  .chip i.$role { background: ${fg(key)}; }" }
        val current = 13
        val rows = SAMPLE.lines().mapIndexed { i, line ->
            val num = i + 1
            val cur = num == current
            """<div class="row${if (cur) " current" else ""}"><span class="ln${if (cur) " cur" else ""}">$num</span><span class="src">${renderLine(line).ifEmpty { "&nbsp;" }}</span></div>"""
        }.joinToString("\n")
        val legend = LEGEND.joinToString("") { (role, label) -> """<span class="chip"><i class="$role"></i>$label</span>""" }
        val stripe = { active: Boolean -> """<div class="sbtn${if (active) " active" else ""}"><span></span></div>""" }
        val editorBg = bgOf("TEXT")
        val errorEffect = css(scheme.effective("ERRORS_ATTRIBUTES").effectColor ?: error("ERRORS_ATTRIBUTES has no effect colour"))

        return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ShX theme preview (JetBrains IDEs)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Source+Sans+3:wght@400;600&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 32px; background: ${n("shx-bg")}; font: 13px/1.45 "Inter", "Source Sans 3", system-ui, sans-serif; color: ${n("text-default")}; }
  .window { width: 1240px; margin: 0 auto; border-radius: 10px; overflow: hidden; background: ${u("MainWindow.background")}; box-shadow: 0 32px 80px rgba(0,0,0,.42); border: 1px solid ${n("main-window-border")}; }
  .toolbar { display: flex; align-items: center; gap: 16px; height: 40px; padding: 0 14px; background: ${u("MainToolbar.background")}; color: ${n("text-default")}; }
  .toolbar .widget { padding: 3px 10px; border-radius: 6px; }
  .toolbar .widget:hover, .toolbar .hover { background: ${n("toolbar-bg-hovered")}; }
  .toolbar .muted { color: ${n("text-muted")}; }
  .toolbar .run { margin-left: auto; display: flex; gap: 8px; align-items: center; }
  .toolbar .play { width: 26px; height: 26px; border-radius: 6px; background: ${n("toolbar-run-bg")}; display: grid; place-items: center; color: ${n("text-over-accent")}; font-size: 11px; }
  .wordmark { font-family: "Space Grotesk", sans-serif; font-weight: 700; letter-spacing: -.055em; font-size: 15px; }
  .wordmark b { color: ${n("text-link")}; }
  .body { display: grid; grid-template-columns: 40px 270px minmax(0, 1fr) 40px; grid-template-rows: minmax(0, 1fr) 200px; gap: ${ISLAND_GAP}px; height: 800px; padding: 0 0 ${ISLAND_GAP}px; }
  .stripe { grid-row: 1 / 3; grid-column: 1; background: ${u("ToolWindow.Stripe.background")}; padding-top: 4px; }
  .sbtn { height: 36px; margin: 2px 5px; display: grid; place-items: center; border-radius: 6px; }
  .sbtn span { width: 16px; height: 16px; border-radius: 4px; border: 2px solid ${n("icon-default-stroke")}; }
  .sbtn.active { background: ${u("ToolWindow.Button.selectedBackground")}; }
  .sbtn.active span { border-color: ${u("ToolWindow.Button.selectedForeground")}; }
  .stripe.right { grid-column: 4; }
  .project { grid-column: 2; grid-row: 1; }
  .editor { grid-column: 3; grid-row: 1; }
  .island { border-radius: 10px; overflow: hidden; min-width: 0; min-height: 0; box-shadow: 0 0 0 1px ${u("Island.borderColor")}; }
  .project { background: ${u("ToolWindow.background")}; }
  .twh { display: flex; align-items: center; height: 36px; padding: 0 12px; font-weight: 600; background: ${u("ToolWindow.Header.background")}; }
  .tree div { padding: 2px 12px; white-space: nowrap; height: 24px; }
  .tree .sel { background: ${n("selection-bg-active")}; }
  .tree .hover { background: ${n("selection-bg-hovered")}; }
  .tree .mod { color: ${sc("FILESTATUS_MODIFIED")}; }
  .tree .new { color: ${sc("FILESTATUS_UNKNOWN")}; }
  .tree .added { color: ${sc("FILESTATUS_ADDED")}; }
  .tree .ign { color: ${sc("FILESTATUS_IDEA_FILESTATUS_IGNORED")}; }
  .editor { background: ${editorBg}; display: grid; grid-template-rows: 38px minmax(0, 1fr) 26px; }
  .tabs { display: flex; gap: 2px; align-items: center; padding: 0 8px; background: ${u("EditorTabs.background")}; border-bottom: 1px solid ${u("EditorTabs.underTabsBorderColor")}; }
  .tab { padding: 4px 12px; border-radius: 6px; color: ${n("text-muted")}; position: relative; }
  .tab.active { background: ${u("EditorTabs.underlinedTabBackground")}; color: ${n("text-default")}; }
  .tab.active::after { content: ""; position: absolute; left: 10px; right: 10px; bottom: -6px; height: 3px; border-radius: 2px; background: ${u("EditorTabs.underlinedBorderColor")}; }
  .code { color: ${fg("TEXT")}; font: 13.5px/1.6 "JetBrains Mono", "Fira Code", Consolas, monospace; padding: 6px 0; overflow: hidden; }
  .row { display: flex; white-space: pre; }
  .row.current { background: ${sc("CARET_ROW_COLOR")}; }
  .ln { width: 56px; padding-right: 18px; text-align: right; color: ${sc("LINE_NUMBERS_COLOR")}; flex: none; }
  .ln.cur { color: ${sc("LINE_NUMBER_ON_CARET_ROW_COLOR")}; }
  .code .sel { background: ${sc("SELECTION_BACKGROUND")}; }
  .code .err { text-decoration: underline wavy $errorEffect; text-underline-offset: 3px; }
$roleCss
  .crumbs { display: flex; align-items: center; gap: 6px; padding: 0 14px; font-size: 12px; color: ${fg("BREADCRUMBS_DEFAULT")}; border-top: 1px solid ${n("editor-border")}; }
  .crumbs .cur { color: ${fg("BREADCRUMBS_CURRENT")}; background: ${bgOf("BREADCRUMBS_CURRENT")}; padding: 0 6px; border-radius: 4px; }
  .run-tw { grid-column: 2 / 4; grid-row: 2; background: ${u("ToolWindow.background")}; display: grid; grid-template-rows: 34px minmax(0, 1fr); }
  .run-tw .twh { gap: 14px; font-weight: 400; color: ${n("text-muted")}; }
  .run-tw .twh .active { color: ${n("text-default")}; font-weight: 600; }
  .console { background: ${sc("CONSOLE_BACKGROUND_KEY")}; padding: 8px 16px; font: 12.5px/1.6 "JetBrains Mono", "Fira Code", Consolas, monospace; color: ${console("CONSOLE_NORMAL_OUTPUT")}; white-space: pre; margin: 0 6px 6px; border-radius: 8px; }
  .console .g { color: ${console("CONSOLE_GREEN_OUTPUT")}; } .console .b { color: ${console("CONSOLE_BLUE_OUTPUT")}; } .console .y { color: ${console("CONSOLE_YELLOW_OUTPUT")}; }
  .console .m { color: ${console("CONSOLE_MAGENTA_OUTPUT")}; } .console .r { color: ${console("CONSOLE_RED_OUTPUT")}; } .console .c { color: ${console("CONSOLE_CYAN_OUTPUT")}; }
  .console .k { color: ${console("CONSOLE_DARKGRAY_OUTPUT")}; } .console .sys { color: ${console("CONSOLE_SYSTEM_OUTPUT")}; }
  .statusbar { display: flex; height: 28px; align-items: center; background: ${u("StatusBar.background")}; color: ${u("StatusBar.Widget.foreground")}; font-size: 12px; padding: 0 8px; }
  .statusbar span { padding: 2px 8px; border-radius: 4px; }
  .statusbar .right { margin-left: auto; display: flex; }
  .states { width: 1240px; margin: 18px auto 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .states div { height: 30px; border-radius: 6px; padding: 5px 12px; font-size: 12px; font-weight: 600; }
  .legend { width: 1240px; margin: 14px auto 0; display: flex; flex-wrap: wrap; gap: 8px; }
  .chip { display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px; border-radius: 999px; border: 1px solid ${n("tool-window-border")}; background: ${n("tool-window-bg")}; font: 12px "Fira Code", monospace; color: ${n("text-muted")}; }
  .chip i { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
$chipCss
  footer { width: 1240px; margin: 14px auto 0; color: ${n("text-secondary")}; font: 12px "Fira Code", monospace; }
</style>
</head>
<body>
<div class="window">
  <div class="toolbar">
    <span class="wordmark">Sh<b>X</b></span>
    <span class="widget hover">nbt &#9662;</span>
    <span class="widget muted">&#5833; main &#9662;</span>
    <span class="run"><span class="widget">tests &#9662;</span><span class="play">&#9654;</span></span>
  </div>
  <div class="body">
    <div class="stripe">${stripe(true)}${stripe(false)}${stripe(false)}${stripe(false)}</div>
    <div class="island project">
      <div class="twh">Project</div>
      <div class="tree">
        <div>&#9662; nbt</div>
        <div>&nbsp;&nbsp;&#9662; include/nbt</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tag.hpp</div>
        <div class="sel mod">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;reader.hpp</div>
        <div class="added">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;snbt.hpp</div>
        <div class="hover">&nbsp;&nbsp;&#9656; src</div>
        <div class="new">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;scratch.cpp</div>
        <div>&nbsp;&nbsp;&#9656; tests</div>
        <div class="ign">&nbsp;&nbsp;&#9656; cmake-build-debug</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;CMakeLists.txt</div>
      </div>
    </div>
    <div class="island editor">
      <div class="tabs"><span class="tab active">reader.hpp</span><span class="tab">tag.hpp</span><span class="tab">snbt.cpp</span></div>
      <div class="code">
$rows
      </div>
      <div class="crumbs">shx &rsaquo; nbt &rsaquo; <span class="cur">read_named</span></div>
    </div>
    <div class="stripe right">${stripe(false)}${stripe(false)}</div>
    <div class="island run-tw">
      <div class="twh"><span class="active">Run</span><span>Terminal</span><span>Problems</span></div>
      <div class="console"><span class="g">dev@workstation</span>:<span class="b">~/dev/nbt</span> <span class="m">(main)</span>${'$'} cmake --build cmake-build-debug
[<span class="c">1/3</span>] Building CXX object src/reader.cpp.o
<span class="y">warning:</span> implicit conversion loses integer precision <span class="k">[-Wshorten-64-to-32]</span>
[<span class="c">3/3</span>] Linking CXX static library libnbt.a
<span class="g">&#10003; build finished</span>, <span class="r">0 errors</span>
<span class="sys">Process finished with exit code 0</span></div>
    </div>
  </div>
  <div class="statusbar"><span>nbt &rsaquo; include &rsaquo; nbt &rsaquo; reader.hpp</span><div class="right"><span>13:52</span><span>LF</span><span>UTF-8</span><span>4 spaces</span><span>C++20</span></div></div>
</div>
<div class="states">
  <div style="background:${u("Button.default.startBackground")};color:${u("Button.default.foreground")}">Default button</div>
  <div style="background:${u("Button.startBackground")};color:${n("text-default")};box-shadow:inset 0 0 0 1px ${u("Button.startBorderColor")}">Secondary button</div>
  <div style="background:${n("feedback-bg")};color:${n("text-default")};box-shadow:inset 0 0 0 1px ${n("feedback-border")}">Notification</div>
  <div style="background:${n("got-it-bg")};color:${n("text-default")}">Got It tooltip</div>
</div>
<div class="legend">$legend</div>
<footer>${esc(summary)}</footer>
</body>
</html>
"""
    }

    /** Gap between islands in the mock-up (Island.borderWidth 6 is drawn about 1 px narrower). */
    private const val ISLAND_GAP = 5
}
