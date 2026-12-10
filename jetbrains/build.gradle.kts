import org.jetbrains.intellij.platform.gradle.IntelliJPlatformType

plugins {
    java
    id("org.jetbrains.intellij.platform") version "2.20.1"
    id("shx.build-info")
    id("shx.jetbrains-theme")
}

// CI passes -PreleaseVersion=x.y.z for tag builds; otherwise the version comes from gradle.properties.
// Set before anything reads project.version (plugin.xml, zip name).
providers.gradleProperty("releaseVersion").orNull?.let { version = it }

val repositoryUrl = "https://github.com/shinuexx/shx-design-themes"
val platformVersion = providers.gradleProperty("platformVersion").get()
val sinceBuildNumber = providers.gradleProperty("sinceBuild").get()

repositories {
    mavenCentral()
    intellijPlatform {
        defaultRepositories()
    }
}

dependencies {
    intellijPlatform {
        intellijIdea(platformVersion)
        pluginVerifier()
    }
}

java {
    // 2025.3 runs on Java 21; newer IDEs run the same bytecode.
    toolchain.languageVersion = JavaLanguageVersion.of(21)
}

tasks.withType<JavaCompile>().configureEach {
    options.encoding = "UTF-8"
    options.release = 21
}

// Generates pl.shinuexx.themes.jetbrains.BuildInfo (version, commit, SOURCE_HASH); see buildSrc/.
buildInfo {
    packageName = "pl.shinuexx.themes.jetbrains"
    pluginName = "ShX Theme"
    javaTarget = 21
    targetPlatform = "IntelliJ Platform $sinceBuildNumber+"
    repoUrl = repositoryUrl
    // README.md and CHANGELOG.md become the plugin's description and change notes; LICENSE is packaged.
    sources.from(files("README.md", "CHANGELOG.md", "../LICENSE"))
}

intellijPlatform {
    projectName = "ShX-Theme"
    // A theme has no settings to index and no forms to instrument.
    buildSearchableOptions = false
    instrumentCode = false

    pluginConfiguration {
        version = shxTheme.pluginVersion
        description = shxTheme.description
        changeNotes = shxTheme.changeNotes
        ideaVersion {
            sinceBuild = sinceBuildNumber
            untilBuild = provider { null }
        }
        vendor {
            name = "ShInUeXx"
            url = repositoryUrl
        }
    }

    pluginVerification {
        ides {
            // The oldest supported release and the newest one.
            create(IntelliJPlatformType.IntellijIdea, platformVersion)
            create(IntelliJPlatformType.IntellijIdea, "2026.3")
        }
    }
}

tasks.jar {
    archiveBaseName = "ShX-Theme-JetBrains"
    from(rootProject.file("../LICENSE")) {
        into("META-INF")
    }
}

// build/distributions/ShX-Theme-JetBrains-<version>.zip: the plain version, without the commit.
tasks.buildPlugin {
    archiveBaseName = "ShX-Theme-JetBrains"
}

tasks.check {
    dependsOn(tasks.verifyPluginStructure)
}
