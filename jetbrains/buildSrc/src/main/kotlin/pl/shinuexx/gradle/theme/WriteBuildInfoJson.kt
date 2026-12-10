package pl.shinuexx.gradle.theme

import org.gradle.api.DefaultTask
import org.gradle.api.file.RegularFileProperty
import org.gradle.api.provider.MapProperty
import org.gradle.api.provider.Property
import org.gradle.api.tasks.Input
import org.gradle.api.tasks.OutputFile
import org.gradle.api.tasks.TaskAction

/** build/generated/build-info.json: the BuildInfo values for CI and scripts, as in the other theme builds. */
abstract class WriteBuildInfoJson : DefaultTask() {
    @get:Input
    abstract val values: MapProperty<String, Any>

    @get:OutputFile
    abstract val outputFile: RegularFileProperty

    @TaskAction
    fun write() {
        val file = outputFile.get().asFile
        file.parentFile.mkdirs()
        file.writeText(Json.write(values.get()))
    }
}
