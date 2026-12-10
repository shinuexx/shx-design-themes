package pl.shinuexx.gradle.theme

import org.gradle.api.DefaultTask
import org.gradle.api.file.DirectoryProperty
import org.gradle.api.file.RegularFileProperty
import org.gradle.api.provider.Property
import org.gradle.api.tasks.CacheableTask
import org.gradle.api.tasks.Input
import org.gradle.api.tasks.InputFile
import org.gradle.api.tasks.OutputDirectory
import org.gradle.api.tasks.OutputFile
import org.gradle.api.tasks.PathSensitive
import org.gradle.api.tasks.PathSensitivity
import org.gradle.api.tasks.TaskAction

/**
 * Generates `themes/<name>.theme.json` and `themes/<name>.xml` (plugin resources) and `build/preview.html`
 * from the shared palette, after the self-checks: palette parity, known keys, contrast.
 */
@CacheableTask
abstract class GenerateTheme : DefaultTask() {
    @get:InputFile
    @get:PathSensitive(PathSensitivity.NONE)
    abstract val paletteFile: RegularFileProperty

    /** palette/shx.resolved.json: the palette as the Python and Node builds evaluate it. */
    @get:InputFile
    @get:PathSensitive(PathSensitivity.NONE)
    abstract val goldenFile: RegularFileProperty

    /** data/known-keys.json: UI and editor scheme keys the IDE knows. */
    @get:InputFile
    @get:PathSensitive(PathSensitivity.NONE)
    abstract val knownKeysFile: RegularFileProperty

    @get:Input
    abstract val themeName: Property<String>

    @get:Input
    abstract val author: Property<String>

    /** ideVersion of the editor scheme's metadata, e.g. 2025.3.0.0. */
    @get:Input
    abstract val ideVersion: Property<String>

    /** BuildInfo.summary(), shown in the preview footer. */
    @get:Input
    abstract val summary: Property<String>

    @get:OutputDirectory
    abstract val resourcesDirectory: DirectoryProperty

    @get:OutputFile
    abstract val previewFile: RegularFileProperty

    @TaskAction
    fun generate() {
        val name = themeName.get()
        val palette = Palette.load(paletteFile.get().asFile)
        val theme = buildUiTheme(palette)
        val scheme = buildEditorScheme(palette, name)

        logger.lifecycle(Checks.palette(palette, goldenFile.get().asFile))
        logger.lifecycle(Checks.keys(theme, scheme, knownKeysFile.get().asFile))
        logger.lifecycle(Checks.contrast(palette, theme, scheme))

        val themes = resourcesDirectory.get().asFile.resolve("themes")
        themes.deleteRecursively()
        themes.mkdirs()
        themes.resolve("$name.theme.json").writeText(Json.write(theme.toJson(name, author.get(), "/themes/$name.xml")))
        themes.resolve("$name.xml").writeText(scheme.toXml(ideVersion.get()))
        val preview = previewFile.get().asFile
        preview.parentFile.mkdirs()
        preview.writeText(Preview.render(theme, scheme, summary.get()))
        logger.lifecycle("Theme   ${themes.resolve("$name.theme.json")}")
        logger.lifecycle("Scheme  ${themes.resolve("$name.xml")}")
        logger.lifecycle("Preview $preview")
    }
}
