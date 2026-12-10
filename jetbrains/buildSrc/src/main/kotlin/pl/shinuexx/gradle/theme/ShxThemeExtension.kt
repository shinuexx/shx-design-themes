package pl.shinuexx.gradle.theme

import org.gradle.api.file.RegularFileProperty
import org.gradle.api.provider.Property
import org.gradle.api.provider.Provider

/** The `shxTheme { }` block of the shx.jetbrains-theme plugin. */
abstract class ShxThemeExtension {
    /** Theme and editor scheme name; also the resource file names. Defaults to ShX. */
    abstract val themeName: Property<String>

    abstract val author: Property<String>

    /** Defaults to ../palette/shx.json. */
    abstract val paletteFile: RegularFileProperty

    /** Defaults to ../palette/shx.resolved.json. */
    abstract val goldenFile: RegularFileProperty

    /** Defaults to data/known-keys.json. */
    abstract val knownKeysFile: RegularFileProperty

    /** ideVersion written into the editor scheme's metadata. */
    abstract val ideVersion: Property<String>

    /** plugin.xml `<version>`: see [PluginMeta.version]. */
    lateinit var pluginVersion: Provider<String>
        internal set

    /** plugin.xml `<description>`, from the README. */
    lateinit var description: Provider<String>
        internal set

    /** plugin.xml `<change-notes>`, from the CHANGELOG. */
    lateinit var changeNotes: Provider<String>
        internal set
}
