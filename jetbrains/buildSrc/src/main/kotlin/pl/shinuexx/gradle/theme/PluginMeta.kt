package pl.shinuexx.gradle.theme

/** plugin.xml metadata: the upgrade-safe version, the description and the change notes. */
object PluginMeta {
    private val BASE_VERSION = Regex("""(\d+)\.(\d+)\.(\d+)(-SNAPSHOT|-rc\.([1-9]\d*))?""")

    /**
     * The `<version>` for plugin.xml. The IDE orders versions with VersionComparatorUtil, where "snapshot"
     * ranks below "rc" and both below a plain release, and later numbers win:
     * `X.Y.Z-SNAPSHOT.<commit count>` < `X.Y.Z-rc.K` < `X.Y.Z`, so each build installs over the previous one.
     * (BuildInfo.VERSION keeps the `X.Y.Z-SNAPSHOT+<sha>` form; a sha would not sort.)
     */
    fun version(base: String, commitCount: Int): String {
        val m = BASE_VERSION.matchEntire(base)
            ?: throw IllegalArgumentException("Version must be X.Y.Z, X.Y.Z-rc.N or X.Y.Z-SNAPSHOT, got \"$base\"")
        require(commitCount >= 0) { "commit count must not be negative" }
        return if (m.groupValues[4] == "-SNAPSHOT") "${m.groupValues[1]}.${m.groupValues[2]}.${m.groupValues[3]}-SNAPSHOT.$commitCount" else base
    }

    /** The README part between `<!-- Plugin description -->` and `<!-- Plugin description end -->`, as HTML. */
    fun description(readme: String): String {
        val start = readme.indexOf(DESCRIPTION_START)
        val end = readme.indexOf(DESCRIPTION_END)
        require(start >= 0 && end > start) { "README.md must mark the plugin description with $DESCRIPTION_START and $DESCRIPTION_END" }
        return Markdown.toHtml(readme.substring(start + DESCRIPTION_START.length, end))
    }

    /**
     * The CHANGELOG section for a version, as HTML: `## [X.Y.Z]` for a release (required); for `X.Y.Z-rc.K` its own
     * section, else `## [X.Y.Z]`, else `## [Unreleased]` (as .github/scripts/release-notes.sh); for snapshots
     * `## [Unreleased]`.
     */
    fun changeNotes(changelog: String, base: String): String {
        val m = BASE_VERSION.matchEntire(base) ?: throw IllegalArgumentException("Unexpected version \"$base\"")
        val release = "${m.groupValues[1]}.${m.groupValues[2]}.${m.groupValues[3]}"
        val candidates = when {
            m.groupValues[4].isEmpty() -> listOf(release)
            m.groupValues[4] == "-SNAPSHOT" -> listOf("Unreleased")
            else -> listOf(base, release, "Unreleased")
        }
        val lines = changelog.lines()
        for (version in candidates) {
            val start = lines.indexOfFirst { it.startsWith("## [$version]") }
            if (start < 0) continue
            val end = (start + 1 until lines.size).firstOrNull { lines[it].startsWith("## ") } ?: lines.size
            return Markdown.toHtml(lines.subList(start + 1, end).joinToString("\n"))
        }
        throw IllegalArgumentException("CHANGELOG.md has no section for $base (looked for ${candidates.joinToString { "## [$it]" }})")
    }

    const val DESCRIPTION_START = "<!-- Plugin description -->"
    const val DESCRIPTION_END = "<!-- Plugin description end -->"
}

/** Just enough Markdown for the README description and the changelog: paragraphs, headings, lists, inline code, bold, links. */
object Markdown {
    fun toHtml(markdown: String): String {
        val out = StringBuilder()
        val paragraph = mutableListOf<String>()
        val items = mutableListOf<StringBuilder>()

        fun flushParagraph() {
            if (paragraph.isNotEmpty()) out.append("<p>").append(inline(paragraph.joinToString(" "))).append("</p>\n")
            paragraph.clear()
        }
        fun flushList() {
            if (items.isNotEmpty()) {
                out.append("<ul>\n")
                items.forEach { out.append("<li>").append(inline(it.toString())).append("</li>\n") }
                out.append("</ul>\n")
            }
            items.clear()
        }

        for (raw in markdown.lines()) {
            val line = raw.trimEnd()
            when {
                line.isBlank() -> {
                    flushParagraph()
                    flushList()
                }
                line.startsWith("#") -> {
                    flushParagraph()
                    flushList()
                    val level = line.takeWhile { it == '#' }.length.coerceIn(3, 4)
                    out.append("<h$level>").append(inline(line.trimStart('#').trim())).append("</h$level>\n")
                }
                line.startsWith("- ") || line.startsWith("* ") -> {
                    flushParagraph()
                    items += StringBuilder(line.substring(2).trim())
                }
                items.isNotEmpty() && raw.startsWith("  ") -> items.last().append(' ').append(line.trim())
                else -> {
                    flushList()
                    paragraph += line.trim()
                }
            }
        }
        flushParagraph()
        flushList()
        return out.toString().trimEnd()
    }

    private val CODE = Regex("`([^`]+)`")
    private val BOLD = Regex("""\*\*(.+?)\*\*""")
    private val LINK = Regex("""\[([^\]]+)]\(([^)\s]+)\)""")

    private fun inline(text: String): String {
        // Code spans first, so their content is not formatted; HTML is escaped everywhere.
        var last = 0
        val sb = StringBuilder()
        for (m in CODE.findAll(text)) {
            sb.append(format(escape(text.substring(last, m.range.first))))
            sb.append("<code>").append(escape(m.groupValues[1])).append("</code>")
            last = m.range.last + 1
        }
        return sb.append(format(escape(text.substring(last)))).toString()
    }

    private fun format(escaped: String): String =
        LINK.replace(BOLD.replace(escaped) { "<b>${it.groupValues[1]}</b>" }) { """<a href="${it.groupValues[2]}">${it.groupValues[1]}</a>""" }

    private fun escape(s: String) = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;")
}
