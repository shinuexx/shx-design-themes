package pl.shinuexx.gradle.buildinfo

import org.gradle.api.file.ConfigurableFileCollection
import org.gradle.api.file.DirectoryProperty
import org.gradle.api.provider.ValueSource
import org.gradle.api.provider.ValueSourceParameters
import org.gradle.process.ExecOperations
import java.io.ByteArrayOutputStream
import java.io.File
import java.security.MessageDigest
import javax.inject.Inject

/**
 * Reads git metadata and hashes the sources once per build.
 *
 * A ValueSource is evaluated again on every build, also when the configuration cache is reused, so the
 * values always describe the current checkout. Without git (or outside a repository) the git keys are
 * "unknown" and the build still succeeds.
 */
abstract class SourceInfo : ValueSource<Map<String, String>, SourceInfo.Parameters> {

    interface Parameters : ValueSourceParameters {
        /** Directory the hashed paths are relative to (the project directory). */
        val root: DirectoryProperty

        /** Files that make up SOURCE_HASH. */
        val sources: ConfigurableFileCollection
    }

    @get:Inject
    abstract val exec: ExecOperations

    override fun obtain(): Map<String, String> {
        val root = parameters.root.get().asFile
        val env = System.getenv()
        val inCi = env["GITHUB_ACTIONS"] == "true"

        val sha = env["GITHUB_SHA"].takeIf { inCi && !it.isNullOrBlank() } ?: git(root, "rev-parse", "HEAD")
        val commitTime = sha?.let { git(root, "show", "-s", "--format=%cI", it) }?.let(::toUtc)
        val dirty = sha != null && !git(root, "status", "--porcelain").isNullOrEmpty()
        val ref = env["GITHUB_REF_NAME"].takeIf { inCi && !it.isNullOrBlank() }
            ?: git(root, "rev-parse", "--abbrev-ref", "HEAD")?.takeIf { it != "HEAD" }

        val commitCount = sha?.let { git(root, "rev-list", "--count", it) }?.toIntOrNull() ?: 0

        val channel = when {
            !inCi -> "local"
            env["GITHUB_REF_TYPE"] == "tag" && ref.orEmpty().contains("-rc.") -> "prerelease"
            env["GITHUB_REF_TYPE"] == "tag" -> "release"
            else -> "snapshot"
        }

        return linkedMapOf(
            "channel" to channel,
            "gitSha" to (sha ?: UNKNOWN),
            "gitShaShort" to (sha?.take(7) ?: UNKNOWN),
            "gitDirty" to dirty.toString(),
            "gitRef" to (ref ?: UNKNOWN),
            "commitTime" to (commitTime ?: ""),
            "commitCount" to commitCount.toString(),
            "sourceHash" to sourceHash(root),
        )
    }

    /**
     * SHA-256 over the sorted relative paths and contents, CRLF normalised to LF in text files, so a
     * Windows checkout with autocrlf hashes the same as a Linux one.
     */
    private fun sourceHash(root: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        parameters.sources.files
            .filter { it.isFile }
            .map { it.relativeTo(root).invariantSeparatorsPath to it }
            .sortedBy { it.first }
            .forEach { (path, file) ->
                val bytes = file.readBytes()
                val content = if (isText(bytes)) normaliseLineEndings(bytes) else bytes
                digest.update(path.toByteArray(Charsets.UTF_8))
                digest.update(0)
                digest.update(content.size.toString().toByteArray(Charsets.UTF_8))
                digest.update(0)
                digest.update(content)
            }
        return "src-" + digest.digest().joinToString("") { "%02x".format(it) }.take(12)
    }

    /** Same heuristic as git: a NUL byte in the first 8000 bytes means binary. */
    private fun isText(bytes: ByteArray): Boolean =
        (0 until minOf(bytes.size, 8000)).none { bytes[it] == 0.toByte() }

    private fun normaliseLineEndings(bytes: ByteArray): ByteArray {
        val out = ByteArrayOutputStream(bytes.size)
        for (i in bytes.indices) {
            if (bytes[i] == '\r'.code.toByte() && i + 1 < bytes.size && bytes[i + 1] == '\n'.code.toByte()) continue
            out.write(bytes[i].toInt())
        }
        return out.toByteArray()
    }

    private fun git(root: File, vararg args: String): String? = try {
        val out = ByteArrayOutputStream()
        val result = exec.exec {
            workingDir = root
            commandLine(listOf("git") + args)
            standardOutput = out
            errorOutput = ByteArrayOutputStream()
            isIgnoreExitValue = true
        }
        if (result.exitValue == 0) out.toString(Charsets.UTF_8).trim() else null
    } catch (e: Exception) {
        null // git is not installed
    }

    private fun toUtc(isoWithOffset: String): String? = try {
        java.time.OffsetDateTime.parse(isoWithOffset).toInstant().toString()
    } catch (e: Exception) {
        null
    }

    companion object {
        const val UNKNOWN = "unknown"
    }
}
