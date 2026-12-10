package pl.shinuexx.gradle.theme

import java.io.File
import kotlin.math.floor

/** An sRGB colour with 8-bit alpha (255 = opaque). Same maths as the Python and Node builds. */
data class Color(val r: Int, val g: Int, val b: Int, val a: Int = 255) {
    init {
        require(listOf(r, g, b, a).all { it in 0..255 }) { "channel out of range: $this" }
    }

    /** The same colour with the given opacity (0..1). */
    fun alpha(opacity: Double) = Color(r, g, b, clamp(round(opacity * 255)))

    /** Composites this colour over an opaque base, giving an opaque colour. */
    fun over(base: Color): Color {
        val t = a / 255.0
        return Color(
            clamp(round(r * t + base.r * (1 - t))),
            clamp(round(g * t + base.g * (1 - t))),
            clamp(round(b * t + base.b * (1 - t))),
        )
    }

    /** Opaque blend: [weight] of this colour and `1 - weight` of [other]. */
    fun mix(other: Color, weight: Double) = alpha(weight).over(other.opaque())

    fun opaque() = Color(r, g, b)

    val isOpaque get() = a == 255

    /** `#RRGGBB` when opaque, `#RRGGBBAA` otherwise: theme JSON and palette notation. */
    val hex: String get() = "#" + rgb + (if (isOpaque) "" else "%02X".format(a))

    /** `RRGGBB`, the notation of editor scheme files. */
    val rgb: String get() = "%02X%02X%02X".format(r, g, b)

    fun luminance(): Double {
        fun channel(c: Int): Double {
            val s = c / 255.0
            return if (s <= 0.04045) s / 12.92 else Math.pow((s + 0.055) / 1.055, 2.4)
        }
        return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)
    }

    /** WCAG contrast ratio of two opaque colours. */
    fun contrast(other: Color): Double {
        val (hi, lo) = listOf(luminance(), other.luminance()).sortedDescending()
        return (hi + 0.05) / (lo + 0.05)
    }

    override fun toString() = hex

    companion object {
        val WHITE = Color(255, 255, 255)
        val BLACK = Color(0, 0, 0)

        /** Parses `#RRGGBB` or `#RRGGBBAA` (alpha last). */
        fun hex(value: String): Color {
            val v = value.removePrefix("#")
            require((v.length == 6 || v.length == 8) && v.all { it.isDigit() || it.lowercaseChar() in 'a'..'f' }) {
                "Expected #RRGGBB or #RRGGBBAA, got $value"
            }
            fun ch(i: Int) = v.substring(i, i + 2).toInt(16)
            return Color(ch(0), ch(2), ch(4), if (v.length == 8) ch(6) else 255)
        }

        /** Round half up, as JavaScript's Math.round (the Python build does the same). */
        internal fun round(x: Double): Int = floor(x + 0.5).toInt()

        private fun clamp(v: Int) = v.coerceIn(0, 255)
    }
}

/**
 * palette/shx.json with every expression evaluated (format: palette/README.md).
 *
 * [syntax] values are a [Color] or, for sequences such as bracket colours, a `List<Color>`.
 */
class Palette(
    val tokens: Map<String, Color>,
    val derived: Map<String, Color>,
    val syntax: Map<String, Any>,
    val ansi: Map<String, Color>,
    val contrast: Map<String, Double>,
) {
    private val colors = tokens + derived

    operator fun get(name: String): Color = colors[name] ?: error("The palette has no colour \"$name\"")

    fun role(name: String): Color = syntax[name] as? Color ?: error("The palette has no single-colour syntax role \"$name\"")

    @Suppress("UNCHECKED_CAST")
    fun roles(name: String): List<Color> = syntax[name] as? List<Color> ?: error("The palette has no list syntax role \"$name\"")

    val bg get() = this["bg"]
    val surface get() = this["surface"]
    val surface2 get() = this["surface2"]
    val surface3 get() = this["surface3"]
    val terminal get() = this["terminal"]
    val text get() = this["text"]
    val muted get() = this["muted"]
    val primary get() = this["primary"]
    val secondary get() = this["secondary"]
    val success get() = this["success"]
    val warning get() = this["warning"]
    val danger get() = this["danger"]
    val highlight get() = this["highlight"]
    val border get() = this["border"]
    val faint get() = this["faint"]
    val dim get() = this["dim"]
    val teal get() = this["teal"]
    val orange get() = this["orange"]

    /** A pale variant of an accent (by default blended half-way with the text colour). */
    fun soft(accent: Color, weight: Double = 0.5) = accent.mix(text, weight)

    /** An opaque status tint (DS: accent at .08-.12 over the background). */
    fun tint(accent: Color, strength: Double = 0.12, base: Color = bg) = accent.mix(base, strength)

    /** The shape of palette/shx.resolved.json. */
    fun toJson(): Map<String, Any> {
        fun out(v: Any): Any = when (v) {
            is Color -> v.hex
            is List<*> -> v.map { (it as Color).hex }
            else -> error("unexpected $v")
        }
        return linkedMapOf(
            "tokens" to tokens.mapValues { out(it.value) },
            "derived" to derived.mapValues { out(it.value) },
            "syntax" to syntax.mapValues { out(it.value) },
            "ansi" to ansi.mapValues { out(it.value) },
            "contrast" to contrast,
        )
    }

    companion object {
        fun load(file: File): Palette {
            @Suppress("UNCHECKED_CAST")
            val doc = Json.parse(file.readText(Charsets.UTF_8)) as? Map<String, Any?> ?: error("$file: not a JSON object")
            return resolve(doc)
        }

        /** The 16 terminal colours of the "ansi" section, in ANSI order (0-15). */
        val ANSI_NAMES = listOf("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white", "brightBlack", "brightRed",
            "brightGreen", "brightYellow", "brightBlue", "brightMagenta", "brightCyan", "brightWhite")

        /**
         * Lowest values the palette may set: WCAG AA for text and syntax, and the documented 3:1 exception for
         * comments, line numbers and other de-emphasised text. 21:1 is the highest contrast ratio there is.
         */
        val CONTRAST_FLOORS = linkedMapOf("text" to 4.5, "deemphasised" to 3.0)
        const val MAX_CONTRAST = 21.0

        /** Validates the "contrast" section: both thresholds, finite numbers within floor..21, de-emphasised <= text. */
        private fun contrast(raw: Any?): Map<String, Double> {
            val map = raw as? Map<*, *> ?: throw IllegalArgumentException("contrast: must be an object with \"text\" and \"deemphasised\"")
            val unknown = map.keys.map { it.toString() }.filter { it !in CONTRAST_FLOORS }.sorted()
            if (unknown.isNotEmpty()) throw IllegalArgumentException("contrast: unknown threshold(s) ${unknown.joinToString()}")
            val out = linkedMapOf<String, Double>()
            for ((name, floor) in CONTRAST_FLOORS) {
                val v = (map[name] as? Number)?.toDouble()?.takeIf { it.isFinite() }
                    ?: throw IllegalArgumentException("contrast.$name: must be a number, got ${map[name]}")
                if (v < floor || v > MAX_CONTRAST) throw IllegalArgumentException("contrast.$name: $v is outside $floor..$MAX_CONTRAST")
                out[name] = v
            }
            if (out.getValue("deemphasised") > out.getValue("text")) {
                throw IllegalArgumentException("contrast.deemphasised must not be higher than contrast.text")
            }
            return out
        }

        /** Evaluates a palette document; see palette/README.md for the expressions. */
        fun resolve(doc: Map<String, Any?>): Palette {
            val scope = LinkedHashMap<String, Color>()

            fun one(v: Any, where: String): Color = v as? Color ?: throw IllegalArgumentException("$where: expected one colour, got a list")

            fun ev(expr: Any?, where: String): Any = when {
                expr is List<*> -> expr.map { one(ev(it, where), where) }
                expr is String && expr.startsWith("#") -> Color.hex(expr)
                expr is String -> scope[expr] ?: throw IllegalArgumentException("$where: unknown colour \"$expr\"")
                expr is Map<*, *> && expr.size == 1 -> {
                    val (op, rawArgs) = expr.entries.single()
                    val args = rawArgs as? List<*> ?: throw IllegalArgumentException("$where: arguments of \"$op\" must be a list")
                    fun c(i: Int): Color {
                        if (i >= args.size) throw IllegalArgumentException("$where: \"$op\" needs argument ${i + 1}")
                        return one(ev(args[i], where), where)
                    }
                    fun num(i: Int, default: Double? = null): Double {
                        if (i >= args.size) return default ?: throw IllegalArgumentException("$where: \"$op\" needs argument ${i + 1}")
                        val n = args[i] as? Number ?: throw IllegalArgumentException("$where: argument ${i + 1} of \"$op\" must be a number")
                        return n.toDouble()
                    }
                    when (op) {
                        "alpha" -> c(0).alpha(num(1))
                        "over" -> c(0).over(c(1))
                        "opaque" -> c(0).opaque()
                        "mix" -> c(0).mix(c(1), num(2))
                        "soft" -> c(0).mix(one(ev("text", where), where), num(1, 0.5))
                        "tint" -> c(0).mix(if (args.size > 2) c(2) else one(ev("bg", where), where), num(1, 0.12))
                        else -> throw IllegalArgumentException("$where: unknown operation \"$op\"")
                    }
                }
                else -> throw IllegalArgumentException("$where: cannot evaluate $expr")
            }

            // "ansi" may be left out (no terminal colours), but when it is there, even as null, it must list all 16.
            val hasAnsi = doc.containsKey("ansi")
            val sections = LinkedHashMap<String, Map<String, Any>>()
            for (section in listOf("tokens", "derived", "syntax", "ansi")) {
                val raw = if (section == "ansi" && !hasAnsi) emptyMap<String, Any?>() else doc[section]
                @Suppress("UNCHECKED_CAST")
                val entries = raw as? Map<String, Any?> ?: throw IllegalArgumentException(
                    if (section == "ansi") "ansi: must be an object with the 16 terminal colours" else "missing section \"$section\"",
                )
                val values = LinkedHashMap<String, Any>()
                for ((name, expr) in entries) {
                    if (section == "tokens" && !(expr is String && expr.startsWith("#"))) {
                        throw IllegalArgumentException("tokens.$name: base tokens must be #RRGGBB literals")
                    }
                    val value = ev(expr, "$section.$name")
                    // Everything but syntax roles must be one colour; only tokens and derived colours enter the scope.
                    values[name] = if (section == "syntax") value else one(value, "$section.$name")
                    if (section == "tokens" || section == "derived") scope[name] = values.getValue(name) as Color
                }
                sections[section] = values
            }
            val ansi = sections.getValue("ansi")
            if (hasAnsi && ansi.keys.toList() != ANSI_NAMES) {
                throw IllegalArgumentException("ansi: expected the 16 colours ${ANSI_NAMES.joinToString()} in this order")
            }
            val contrast = contrast(doc["contrast"])
            @Suppress("UNCHECKED_CAST")
            return Palette(
                sections.getValue("tokens") as Map<String, Color>,
                sections.getValue("derived") as Map<String, Color>,
                sections.getValue("syntax"),
                ansi as Map<String, Color>,
                contrast,
            )
        }
    }
}
