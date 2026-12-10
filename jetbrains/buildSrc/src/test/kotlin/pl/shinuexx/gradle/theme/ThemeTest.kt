package pl.shinuexx.gradle.theme

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.assertThrows
import java.io.File

/** Run with: ./gradlew -p buildSrc test (from jetbrains/). */
class ThemeTest {
    private val repo = generateSequence(File("").absoluteFile) { it.parentFile }.first { File(it, "palette/shx.json").isFile }
    private val palette = Palette.load(File(repo, "palette/shx.json"))
    private val theme = buildUiTheme(palette)
    private val scheme = buildEditorScheme(palette, "ShX")

    @Test
    fun `palette evaluates exactly as in the Visual Studio and VS Code builds`() {
        assertEquals(Json.parse(File(repo, "palette/shx.resolved.json").readText()), palette.toJson())
    }

    @Test
    fun `rounds half up like JavaScript and Python`() {
        assertEquals(77, Color.hex("#000000").alpha(0.3).a) // 76.5 -> 77
        assertEquals(Color.hex("#B9A6F6"), Color.hex("#A78BFA").mix(Color.hex("#E5E7EB"), 0.7))
    }

    @Test
    fun `palette expressions`() {
        val doc = mapOf(
            "tokens" to mapOf("bg" to "#000000", "text" to "#FFFFFF", "a" to "#FF0000"),
            "derived" to mapOf(
                "half" to mapOf("alpha" to listOf("a", 0.5)),
                "flat" to mapOf("over" to listOf("half", "bg")),
                "soft" to mapOf("soft" to listOf("a")),
                "tint" to mapOf("tint" to listOf("a", 0.25)),
            ),
            "syntax" to mapOf("list" to listOf("a", "#00FF00")),
            "contrast" to mapOf("text" to 4.5, "deemphasised" to 3.0),
        )
        val p = Palette.resolve(doc)
        assertEquals("#FF000080", p["half"].hex)
        assertEquals("#800000", p["flat"].hex)
        assertEquals("#FF7F7F", p["soft"].hex)
        assertEquals("#400000", p["tint"].hex)
        assertEquals(listOf("#FF0000", "#00FF00"), p.roles("list").map { it.hex })
        for (bad in listOf(mapOf("mix" to listOf("a")), mapOf("nope" to listOf("a")), "missing", mapOf("alpha" to listOf("a", "x")))) {
            assertThrows<IllegalArgumentException>(bad.toString()) { Palette.resolve(doc + ("derived" to mapOf("x" to bad))) }
        }
    }

    @Test
    fun `contrast thresholds are validated`() {
        // A missing or lowered threshold must fail, not silently weaken the contrast checks.
        val doc = mapOf("tokens" to mapOf("bg" to "#000000", "text" to "#FFFFFF"), "derived" to emptyMap<String, Any>(),
            "syntax" to emptyMap<String, Any>())
        assertEquals(mapOf("text" to 7.0, "deemphasised" to 4.5),
            Palette.resolve(doc + ("contrast" to mapOf("text" to 7L, "deemphasised" to 4.5))).contrast)
        val bad = listOf(null, listOf<Any>(), emptyMap<String, Any>(), mapOf("text" to 4.5), mapOf("deemphasised" to 3.0),
            mapOf("text" to "4.5", "deemphasised" to 3.0), mapOf("text" to true, "deemphasised" to 3.0),
            mapOf("text" to Double.NaN, "deemphasised" to 3.0), mapOf("text" to Double.POSITIVE_INFINITY, "deemphasised" to 3.0),
            mapOf("text" to 4.4, "deemphasised" to 3.0), mapOf("text" to 4.5, "deemphasised" to 2.9),
            mapOf("text" to 22.0, "deemphasised" to 3.0), mapOf("text" to 4.5, "deemphasised" to 5.0),
            mapOf("text" to 4.5, "deemphasised" to 3.0, "deemphasized" to 3.0))
        for (contrast in bad) {
            assertThrows<IllegalArgumentException>(contrast.toString()) { Palette.resolve(doc + ("contrast" to contrast)) }
        }
        assertThrows<IllegalArgumentException> { Palette.resolve(doc) }
    }

    @Test
    fun `shared validation cases`() {
        // palette/test-cases.json: the palettes the Python, Node and Kotlin evaluators must accept or reject alike.
        @Suppress("UNCHECKED_CAST")
        val cases = Json.parse(File(repo, "palette/test-cases.json").readText()) as Map<String, Any?>
        @Suppress("UNCHECKED_CAST")
        for (case in cases["cases"] as List<Map<String, Any?>>) {
            val doc = LinkedHashMap(cases["base"] as Map<String, Any?>)
            doc.putAll(case["set"] as Map<String, Any?>)
            (case["remove"] as List<String>? ?: emptyList()).forEach { doc.remove(it) }
            val name = case["name"] as String
            if (case["valid"] == true) {
                assertEquals((case["ansi"] as Number).toInt(), Palette.resolve(doc).ansi.size, name)
            } else {
                assertThrows<IllegalArgumentException>(name) { Palette.resolve(doc) }
            }
        }
    }

    @Test
    fun `the console uses the palette's 16 ANSI colours`() {
        assertEquals(Palette.ANSI_NAMES, palette.ansi.keys.toList())
        assertEquals(palette.ansi.getValue("red"), scheme.effective("CONSOLE_RED_OUTPUT").foreground)
        assertEquals(palette.ansi.getValue("brightWhite"), scheme.effective("CONSOLE_WHITE_OUTPUT").foreground)
        // Optional in the palette file, but the scheme needs the section
        @Suppress("UNCHECKED_CAST")
        val withoutAnsi = (Json.parse(File(repo, "palette/shx.json").readText()) as Map<String, Any?>) - "ansi"
        val error = assertThrows<IllegalArgumentException> { buildEditorScheme(Palette.resolve(withoutAnsi), "ShX") }
        assertTrue("\"ansi\" section" in error.message.orEmpty(), error.message)
    }

    @Test
    fun `self-checks pass`() {
        Checks.keys(theme, scheme, File(repo, "jetbrains/data/known-keys.json"))
        Checks.contrast(palette, theme, scheme)
    }

    @Test
    fun `islands theme essentials`() {
        val json = theme.toJson("ShX", "ShInUeXx", "/themes/ShX.xml")
        assertEquals("Islands Dark", json["parentTheme"])
        // Not inherited from the parent, and filled with JetBrains blue by the IDE when missing
        for (key in listOf("Island.borderColor", "ToolWindow.Button.selectedBackground", "ToolWindow.Button.selectedForeground")) {
            assertTrue(key in theme.ui, key)
        }
        // A child's wildcard would overwrite every key of the parent
        assertFalse(theme.ui.keys.any { it.startsWith("*") })
        assertEquals(palette.terminal, theme.resolve("editor-bg"))
        assertEquals(palette.surface, theme.resolve("tool-window-bg"))
        assertEquals(palette.primary, theme.resolve("text-link"))
    }

    @Test
    fun `editor scheme uses the shared syntax roles`() {
        assertEquals(palette.role("keyword"), scheme.effective("DEFAULT_KEYWORD").foreground)
        assertEquals(palette.role("operator"), scheme.effective("DEFAULT_OPERATION_SIGN").foreground)
        assertEquals(palette.role("local"), scheme.effective("DEFAULT_LOCAL_VARIABLE").foreground)
        assertEquals(palette.role("preprocessor"), scheme.effective("OC.DIRECTIVE").foreground)
        assertEquals(palette.role("string"), scheme.effective("HTML_ATTRIBUTE_VALUE").foreground)
        assertEquals(palette.terminal, scheme.effective("TEXT").background)
        val xml = scheme.toXml("2025.3.0.0")
        assertTrue(xml.startsWith("""<scheme name="ShX" version="142" parent_scheme="Darcula">"""))
    }

    @Test
    fun `json round trip`() {
        val value = linkedMapOf("a" to 1L, "b" to listOf("x", 0.5, true, null), "c" to linkedMapOf("d" to "q\"uote"))
        assertEquals(value, Json.parse(Json.write(value)))
        assertThrows<IllegalArgumentException> { Json.parse("""{"a": 1, "a": 2}""") }
        assertThrows<IllegalArgumentException> { Json.parse("""{"a": 1} x""") }
    }
}
