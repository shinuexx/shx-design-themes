// Generates the ShX theme for JetBrains IDEs from the shared palette (../palette/shx.json): the UI theme and
// the editor scheme become plugin resources (themes/), build/preview.html shows them. See pl.shinuexx.gradle.theme.
import pl.shinuexx.gradle.buildinfo.BuildInfoExtension
import pl.shinuexx.gradle.theme.GenerateTheme
import pl.shinuexx.gradle.theme.PluginMeta
import pl.shinuexx.gradle.theme.ShxThemeExtension
import pl.shinuexx.gradle.theme.WriteBuildInfoJson

plugins {
    java
    id("shx.build-info")
}

val buildInfo = the<BuildInfoExtension>()
val shxTheme = extensions.create<ShxThemeExtension>("shxTheme")
shxTheme.themeName.convention("ShX")
shxTheme.author.convention("ShInUeXx")
shxTheme.paletteFile.convention(layout.projectDirectory.file("../palette/shx.json"))
shxTheme.goldenFile.convention(layout.projectDirectory.file("../palette/shx.resolved.json"))
shxTheme.knownKeysFile.convention(layout.projectDirectory.file("data/known-keys.json"))
shxTheme.ideVersion.convention("2025.3.0.0")

// The palette and the key list are build inputs, so they are part of SOURCE_HASH too.
buildInfo.sources.from(shxTheme.paletteFile, shxTheme.knownKeysFile)

// project.version is read lazily: the build script may still replace it with -PreleaseVersion.
val baseVersion = provider { project.version.toString() }
shxTheme.pluginVersion = baseVersion.zip(buildInfo.sourceInfo) { base, info ->
    PluginMeta.version(base, info.getValue("commitCount").toInt())
}
val readme = layout.projectDirectory.file("README.md")
val changelog = layout.projectDirectory.file("CHANGELOG.md")
fun utf8(file: RegularFile) = providers.fileContents(file).asBytes.map { String(it, Charsets.UTF_8) }
shxTheme.description = utf8(readme).map { PluginMeta.description(it) }
shxTheme.changeNotes = utf8(changelog).zip(baseVersion) { text, base -> PluginMeta.changeNotes(text, base) }

val generateTheme = tasks.register<GenerateTheme>("generateTheme") {
    group = "build"
    description = "Generates the UI theme, the editor scheme and build/preview.html from the shared palette."
    paletteFile = shxTheme.paletteFile
    goldenFile = shxTheme.goldenFile
    knownKeysFile = shxTheme.knownKeysFile
    themeName = shxTheme.themeName
    author = shxTheme.author
    ideVersion = shxTheme.ideVersion
    summary = buildInfo.summary
    resourcesDirectory = layout.buildDirectory.dir("generated/theme")
    previewFile = layout.buildDirectory.file("preview.html")
}

sourceSets.main {
    resources.srcDir(generateTheme.flatMap { it.resourcesDirectory })
}

// build/generated/build-info.json, read by CI (same keys as the VS Code build's).
val writeBuildInfoJson = tasks.register<WriteBuildInfoJson>("writeBuildInfoJson") {
    group = "build"
    description = "Writes build/generated/build-info.json with the BuildInfo values."
    values = buildInfo.sourceInfo.zip(buildInfo.version) { info, version -> info to version }
        .zip(shxTheme.pluginVersion) { (info, version), pluginVersion ->
            linkedMapOf<String, Any>(
                "NAME" to buildInfo.pluginName.get(),
                "VERSION" to version,
                "BASE_VERSION" to project.version.toString(),
                "PLUGIN_VERSION" to pluginVersion,
                "CHANNEL" to info.getValue("channel"),
                "GIT_SHA" to info.getValue("gitSha"),
                "GIT_SHA_SHORT" to info.getValue("gitShaShort"),
                "GIT_DIRTY" to info.getValue("gitDirty").toBoolean(),
                "GIT_REF" to info.getValue("gitRef"),
                "COMMIT_TIME" to info.getValue("commitTime"),
                "SOURCE_HASH" to info.getValue("sourceHash"),
                "JAVA_TARGET" to buildInfo.javaTarget.get(),
                "TARGET_PLATFORM" to buildInfo.targetPlatform.getOrElse(""),
                "REPO_URL" to buildInfo.repoUrl.get(),
                "summary" to buildInfo.summary.get(),
            )
        }
    outputFile = layout.buildDirectory.file("generated/build-info.json")
}

tasks.named("assemble") {
    dependsOn(writeBuildInfoJson)
}

// The build logs BuildInfo.summary() first, like the Visual Studio and VS Code builds.
gradle.taskGraph.whenReady {
    logger.lifecycle(buildInfo.summary.get())
}
