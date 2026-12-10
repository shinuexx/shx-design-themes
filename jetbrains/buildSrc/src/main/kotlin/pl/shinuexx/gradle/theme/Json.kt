package pl.shinuexx.gradle.theme

/**
 * A small JSON reader and writer, enough for the palette, the key lists and the generated theme.
 *
 * Objects become [LinkedHashMap]s (key order is kept), arrays [List]s, numbers [Long] when they have no
 * fraction or exponent and [Double] otherwise. Writing accepts the same types plus [Int].
 */
object Json {
    fun parse(text: String): Any? {
        val parser = Parser(text)
        val value = parser.value()
        parser.skipWhitespace()
        if (!parser.atEnd()) parser.fail("unexpected text after the JSON value")
        return value
    }

    /** Pretty-printed with two-space indentation and a final newline. */
    fun write(value: Any?): String = buildString {
        write(value, "", this)
        append('\n')
    }

    private fun write(value: Any?, indent: String, out: StringBuilder) {
        when (value) {
            null -> out.append("null")
            is String -> quote(value, out)
            is Boolean, is Int, is Long -> out.append(value.toString())
            is Double -> {
                require(value.isFinite()) { "JSON cannot represent $value" }
                out.append(if (value == Math.rint(value) && Math.abs(value) < 1e15) value.toLong().toString() else value.toString())
            }
            is Map<*, *> -> {
                if (value.isEmpty()) {
                    out.append("{}")
                    return
                }
                out.append("{\n")
                val inner = "$indent  "
                value.entries.forEachIndexed { i, (k, v) ->
                    out.append(inner)
                    quote(k as? String ?: error("JSON object keys must be strings, got $k"), out)
                    out.append(": ")
                    write(v, inner, out)
                    out.append(if (i < value.size - 1) ",\n" else "\n")
                }
                out.append(indent).append('}')
            }
            is List<*> -> {
                if (value.isEmpty()) {
                    out.append("[]")
                    return
                }
                out.append("[\n")
                val inner = "$indent  "
                value.forEachIndexed { i, v ->
                    out.append(inner)
                    write(v, inner, out)
                    out.append(if (i < value.size - 1) ",\n" else "\n")
                }
                out.append(indent).append(']')
            }
            else -> error("Cannot write ${value::class.simpleName} as JSON")
        }
    }

    private fun quote(s: String, out: StringBuilder) {
        out.append('"')
        for (ch in s) {
            when (ch) {
                '"' -> out.append("\\\"")
                '\\' -> out.append("\\\\")
                '\n' -> out.append("\\n")
                '\r' -> out.append("\\r")
                '\t' -> out.append("\\t")
                else -> if (ch < ' ') out.append("\\u%04x".format(ch.code)) else out.append(ch)
            }
        }
        out.append('"')
    }

    private class Parser(private val s: String) {
        private var i = 0

        fun atEnd() = i >= s.length

        fun fail(message: String): Nothing {
            val line = s.substring(0, minOf(i, s.length)).count { it == '\n' } + 1
            throw IllegalArgumentException("JSON line $line: $message")
        }

        fun skipWhitespace() {
            while (i < s.length && s[i] in " \t\r\n") i++
        }

        fun value(): Any? {
            skipWhitespace()
            if (atEnd()) fail("unexpected end")
            return when (s[i]) {
                '{' -> obj()
                '[' -> array()
                '"' -> string()
                't' -> literal("true", true)
                'f' -> literal("false", false)
                'n' -> literal("null", null)
                else -> number()
            }
        }

        private fun literal(word: String, value: Any?): Any? {
            if (!s.startsWith(word, i)) fail("unexpected character '${s[i]}'")
            i += word.length
            return value
        }

        private fun obj(): Map<String, Any?> {
            val map = LinkedHashMap<String, Any?>()
            i++ // {
            skipWhitespace()
            if (peek() == '}') {
                i++
                return map
            }
            while (true) {
                skipWhitespace()
                if (peek() != '"') fail("expected a key")
                val key = string()
                skipWhitespace()
                expect(':')
                if (key in map) fail("duplicate key \"$key\"")
                map[key] = value()
                skipWhitespace()
                when (peek()) {
                    ',' -> i++
                    '}' -> {
                        i++
                        return map
                    }
                    else -> fail("expected ',' or '}'")
                }
            }
        }

        private fun array(): List<Any?> {
            val list = ArrayList<Any?>()
            i++ // [
            skipWhitespace()
            if (peek() == ']') {
                i++
                return list
            }
            while (true) {
                list.add(value())
                skipWhitespace()
                when (peek()) {
                    ',' -> i++
                    ']' -> {
                        i++
                        return list
                    }
                    else -> fail("expected ',' or ']'")
                }
            }
        }

        private fun string(): String {
            i++ // "
            val sb = StringBuilder()
            while (true) {
                if (atEnd()) fail("unterminated string")
                when (val ch = s[i++]) {
                    '"' -> return sb.toString()
                    '\\' -> {
                        if (atEnd()) fail("unterminated escape")
                        when (val e = s[i++]) {
                            '"', '\\', '/' -> sb.append(e)
                            'b' -> sb.append('\b')
                            'f' -> sb.append('\u000C')
                            'n' -> sb.append('\n')
                            'r' -> sb.append('\r')
                            't' -> sb.append('\t')
                            'u' -> {
                                if (i + 4 > s.length) fail("short \\u escape")
                                sb.append(s.substring(i, i + 4).toIntOrNull(16)?.toChar() ?: fail("bad \\u escape"))
                                i += 4
                            }
                            else -> fail("bad escape \\$e")
                        }
                    }
                    else -> sb.append(ch)
                }
            }
        }

        private fun number(): Number {
            val start = i
            if (peek() == '-') i++
            while (i < s.length && (s[i].isDigit() || s[i] in ".eE+-")) i++
            val text = s.substring(start, i)
            if (text.isEmpty() || text == "-") fail("unexpected character '${s[start]}'")
            val isInteger = text.none { it in ".eE" }
            return (if (isInteger) text.toLongOrNull() else text.toDoubleOrNull()) ?: fail("bad number $text")
        }

        private fun peek(): Char = if (atEnd()) fail("unexpected end") else s[i]

        private fun expect(ch: Char) {
            if (peek() != ch) fail("expected '$ch'")
            i++
        }
    }
}
