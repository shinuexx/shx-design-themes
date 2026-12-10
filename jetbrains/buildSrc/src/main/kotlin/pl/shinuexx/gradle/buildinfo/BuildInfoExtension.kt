package pl.shinuexx.gradle.buildinfo

import org.gradle.api.file.ConfigurableFileCollection
import org.gradle.api.provider.Property
import org.gradle.api.provider.Provider

/** The `buildInfo { }` block of the shx.build-info plugin. */
abstract class BuildInfoExtension {
    /** Package of the generated BuildInfo class, e.g. pl.shinuexx.minecraft.arcanum. */
    abstract val packageName: Property<String>

    /** Plugin name as in plugin.yml (or plugin.xml). */
    abstract val pluginName: Property<String>

    /** Paper API version (api-version in plugin.yml); optional, Paper plugins only. */
    abstract val paperApi: Property<String>

    /** Target platform for plugins of other hosts, e.g. "IntelliJ Platform 253+"; optional. */
    abstract val targetPlatform: Property<String>

    /** Java release; defaults to 25. */
    abstract val javaTarget: Property<Int>

    /** Repository URL; defaults to https://github.com/shinuexx/<directory name>. */
    abstract val repoUrl: Property<String>

    /** Files hashed into SOURCE_HASH; src/main and the build scripts are added by default. */
    abstract val sources: ConfigurableFileCollection

    /**
     * The version for plugin.yml and BuildInfo.VERSION: the project version, plus +<sha> (or +src-<hash>
     * without git, and .dirty for uncommitted changes) when it is a -SNAPSHOT. Jar file names keep the plain
     * project version.
     */
    lateinit var version: Provider<String>
        internal set

    /** Git metadata and SOURCE_HASH of this build (keys: channel, gitSha, gitShaShort, gitDirty, gitRef, commitTime, commitCount, sourceHash). */
    lateinit var sourceInfo: Provider<Map<String, String>>
        internal set

    /** The same line as BuildInfo.summary(), for build logs. */
    lateinit var summary: Provider<String>
        internal set
}
