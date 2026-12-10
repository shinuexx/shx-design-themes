package pl.shinuexx.gradle.theme

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.assertThrows

class PluginMetaTest {
    @Test
    fun versions() {
        assertEquals("1.2.3-SNAPSHOT.45", PluginMeta.version("1.2.3-SNAPSHOT", 45))
        assertEquals("1.2.3-rc.2", PluginMeta.version("1.2.3-rc.2", 45))
        assertEquals("1.2.3", PluginMeta.version("1.2.3", 45))
        for (bad in listOf("1.2", "1.2.3-beta", "1.2.3-rc.0", "1.2.3-SNAPSHOT+abc")) {
            assertThrows<IllegalArgumentException>(bad) { PluginMeta.version(bad, 1) }
        }
    }

    /** Each build of a release cycle must install over the previous one in the IDE's version order. */
    @Test
    fun `upgrade order`() {
        val cycle = listOf("1.0.0-SNAPSHOT" to 40, "1.0.0-SNAPSHOT" to 41, "1.0.0-rc.1" to 41, "1.0.0-rc.2" to 43,
            "1.0.0" to 43, "1.0.1-SNAPSHOT" to 44, "1.0.10-SNAPSHOT" to 50, "1.1.0" to 60)
        val versions = cycle.map { (base, count) -> PluginMeta.version(base, count) }
        for ((a, b) in versions.zipWithNext()) assertTrue(IdeVersions.compare(a, b) < 0, "$a < $b")
    }

    @Test
    fun `description and change notes`() {
        val readme = """
            # Title
            <!-- Plugin description -->
            A **dark** theme with `code` and [a link](https://example.com).

            - one
              continued
            - two
            <!-- Plugin description end -->
        """.trimIndent()
        assertEquals(
            "<p>A <b>dark</b> theme with <code>code</code> and <a href=\"https://example.com\">a link</a>.</p>\n" +
                "<ul>\n<li>one continued</li>\n<li>two</li>\n</ul>",
            PluginMeta.description(readme),
        )
        val changelog = "# Changelog\n\n## [Unreleased]\n\n### Added\n\n- new <b>\n\n## [1.0.0] - 2026-12-01\n\n- first\n"
        assertEquals("<h3>Added</h3>\n<ul>\n<li>new &lt;b&gt;</li>\n</ul>", PluginMeta.changeNotes(changelog, "1.1.0-SNAPSHOT"))
        assertEquals("<ul>\n<li>first</li>\n</ul>", PluginMeta.changeNotes(changelog, "1.0.0"))
        assertEquals("<ul>\n<li>first</li>\n</ul>", PluginMeta.changeNotes(changelog, "1.0.0-rc.2")) // falls back to [1.0.0]
        assertEquals("<h3>Added</h3>\n<ul>\n<li>new &lt;b&gt;</li>\n</ul>", PluginMeta.changeNotes(changelog, "1.1.0-rc.1"))
        assertThrows<IllegalArgumentException> { PluginMeta.changeNotes(changelog, "2.0.0") }
    }
}

/**
 * The ordering of com.intellij.util.text.VersionComparatorUtil (Apache 2.0, JetBrains), which the IDE uses for
 * plugin updates, reduced to what the test needs.
 */
private object IdeVersions {
    private val words = mapOf("snap" to 10, "snapshot" to 10, "m" to 20, "eap" to 25, "pre" to 25, "preview" to 25,
        "alpha" to 30, "a" to 30, "beta" to 40, "betta" to 40, "b" to 40, "rc" to 50, "sp" to 70, "rel" to 80,
        "release" to 80, "r" to 80, "final" to 80, "bundled" to 666)
    private const val WS = 60
    private const val WORD = 90
    private const val DIGITS = 100

    private fun priority(token: String?): Int = when {
        token.isNullOrBlank() -> WS
        token in words -> words.getValue(token)
        token.all { it == '0' } -> WS
        token.all { it.isDigit() } -> DIGITS
        else -> WORD
    }

    private fun split(v: String): List<String> =
        v.lowercase().split(Regex("[()._\\-;:/, +~]")).filter { it.isNotEmpty() }.flatMap { Regex("\\d+|\\D+").findAll(it).map { m -> m.value }.toList() }

    fun compare(v1: String, v2: String): Int {
        val a = split(v1)
        val b = split(v2)
        for (i in 0 until maxOf(a.size, b.size)) {
            val x = a.getOrNull(i)
            val y = b.getOrNull(i)
            val c = priority(x).compareTo(priority(y))
            if (c != 0) return c
            val p = priority(x)
            val r = when (p) {
                WORD -> x!!.compareTo(y!!)
                DIGITS -> x!!.trimStart('0').length.compareTo(y!!.trimStart('0').length).takeIf { it != 0 } ?: x.trimStart('0').compareTo(y.trimStart('0'))
                else -> 0
            }
            if (r != 0) return r
        }
        return 0
    }
}
