// Generates <packageName>.BuildInfo with the version, git commit and source hash (see the release standard).
// Copied from the plugin repositories (shinuexx/shx-mc-arcanum buildSrc). Additions here, all optional and
// backwards compatible: targetPlatform (TARGET_PLATFORM) for non-Paper plugins, paperApi made optional,
// commitCount in the source info, buildInfo.sourceInfo / buildInfo.summary for other build logic, and the Gradle
// wrapper (scripts, properties, JAR) among the default sources, since it decides which Gradle runs the build.
import pl.shinuexx.gradle.buildinfo.BuildInfoExtension
import pl.shinuexx.gradle.buildinfo.GenerateBuildInfo
import pl.shinuexx.gradle.buildinfo.SourceInfo

plugins {
    java
}

val buildInfo = extensions.create<BuildInfoExtension>("buildInfo")
buildInfo.javaTarget.convention(25)
buildInfo.repoUrl.convention("https://github.com/shinuexx/${layout.projectDirectory.asFile.name}")
buildInfo.sources.from(
    fileTree("src/main"),
    fileTree("buildSrc") { include("build.gradle.kts", "settings.gradle.kts", "src/**") },
    files("build.gradle.kts", "settings.gradle.kts", "gradle.properties", "gradle/libs.versions.toml"),
    files("gradlew", "gradlew.bat", "gradle/wrapper/gradle-wrapper.properties", "gradle/wrapper/gradle-wrapper.jar"),
)

val sourceValues = providers.of(SourceInfo::class) {
    parameters {
        root = layout.projectDirectory
        sources.from(buildInfo.sources)
    }
}

// project.version is read lazily: the build script may still replace it with -PreleaseVersion.
val baseVersion = provider { project.version.toString() }
buildInfo.sourceInfo = sourceValues
buildInfo.version = baseVersion.zip(sourceValues) { base, info ->
    if (!base.endsWith("-SNAPSHOT")) {
        base
    } else {
        val sha = info.getValue("gitShaShort")
        val id = if (sha == SourceInfo.UNKNOWN) info.getValue("sourceHash") else sha
        val dirty = if (info.getValue("gitDirty").toBoolean()) ".dirty" else ""
        "$base+$id$dirty"
    }
}

// Same line as BuildInfo.summary(): name, version, channel, commit, source hash and commit time.
buildInfo.summary = buildInfo.version.zip(sourceValues) { version, info ->
    val details = StringBuilder(info.getValue("channel")).append(", ").append(info.getValue("gitShaShort"))
    if (info.getValue("gitDirty").toBoolean()) details.append(" dirty")
    details.append(", ").append(info.getValue("sourceHash"))
    info.getValue("commitTime").takeIf { it.isNotEmpty() }?.let { details.append(", ").append(it) }
    "${buildInfo.pluginName.get()} $version ($details)"
}

val generateBuildInfo = tasks.register<GenerateBuildInfo>("generateBuildInfo") {
    group = "build"
    description = "Generates the BuildInfo class with the version, git commit and source hash."
    packageName = buildInfo.packageName
    pluginName = buildInfo.pluginName
    version = buildInfo.version
    javaTarget = buildInfo.javaTarget
    paperApi = buildInfo.paperApi
    targetPlatform = buildInfo.targetPlatform
    repoUrl = buildInfo.repoUrl
    sourceInfo = sourceValues
    outputDirectory = layout.buildDirectory.dir("generated/sources/buildInfo/java")
}

sourceSets.main {
    java.srcDir(generateBuildInfo.flatMap { it.outputDirectory })
}
