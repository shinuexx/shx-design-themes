"""Build metadata, generated on every build (never written by hand).

A port of the shx.build-info Gradle plugin (buildSrc/ in the ShX Minecraft plugins) to this
Python build: the same keys, the same version rules and the same SOURCE_HASH algorithm, so a
VSIX can be traced back to its commit exactly like a plugin jar.

- Snapshots: ``X.Y.Z-SNAPSHOT+<sha>[.dirty]`` (``+src-<hash>`` without git); releases: ``X.Y.Z``.
- Channel: ``local`` outside CI; on GitHub Actions ``release`` / ``prerelease`` for tag builds,
  ``snapshot`` otherwise.
- The artifact file name keeps the plain project version (no sha).
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

UNKNOWN = "unknown"


@dataclass(frozen=True)
class SourceInfo:
    channel: str
    git_sha: str
    git_sha_short: str
    git_dirty: bool
    git_ref: str
    commit_time: str | None
    commit_count: int
    source_hash: str


def _git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return None  # git is not installed
    return result.stdout.strip() if result.returncode == 0 else None


def _to_utc(iso_with_offset: str) -> str | None:
    try:
        moment = _dt.datetime.fromisoformat(iso_with_offset)
    except ValueError:
        return None
    return moment.astimezone(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _is_text(data: bytes) -> bool:
    """Same heuristic as git: a NUL byte in the first 8000 bytes means binary."""
    return b"\x00" not in data[:8000]


def lf(data: bytes) -> bytes:
    """Text with CRLF line endings normalised to LF (binary data unchanged): how SOURCE_HASH reads its inputs,
    and how text read from disk is packaged, so a checkout with core.autocrlf builds the same bytes."""
    return data.replace(b"\r\n", b"\n") if _is_text(data) else data


def source_hash(root: Path, files: list[Path]) -> str:
    """SHA-256 over sorted relative paths and contents, CRLF normalised to LF in text files,
    so a Windows checkout with autocrlf hashes the same as a Linux one."""
    digest = hashlib.sha256()
    # relpath, not relative_to: inputs may live outside the project (the monorepo's LICENSE).
    entries = sorted((Path(os.path.relpath(f, root)).as_posix(), f) for f in files if f.is_file())
    for rel, path in entries:
        data = lf(path.read_bytes())
        digest.update(rel.encode("utf-8"))
        digest.update(b"\x00")
        digest.update(str(len(data)).encode("utf-8"))
        digest.update(b"\x00")
        digest.update(data)
    return "src-" + digest.hexdigest()[:12]


def collect(root: Path, sources: list[Path]) -> SourceInfo:
    env = os.environ
    in_ci = env.get("GITHUB_ACTIONS") == "true"

    sha = (env.get("GITHUB_SHA") if in_ci else None) or _git(root, "rev-parse", "HEAD")
    commit_time = None
    if sha:
        shown = _git(root, "show", "-s", "--format=%cI", sha)
        commit_time = _to_utc(shown) if shown else None
    dirty = bool(sha) and bool(_git(root, "status", "--porcelain"))
    ref = (env.get("GITHUB_REF_NAME") if in_ci else None) or _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if ref == "HEAD":
        ref = None
    count_text = _git(root, "rev-list", "--count", "HEAD") if sha else None

    if not in_ci:
        channel = "local"
    elif env.get("GITHUB_REF_TYPE") == "tag" and "-rc." in (ref or ""):
        channel = "prerelease"
    elif env.get("GITHUB_REF_TYPE") == "tag":
        channel = "release"
    else:
        channel = "snapshot"

    return SourceInfo(
        channel=channel,
        git_sha=sha or UNKNOWN,
        git_sha_short=sha[:7] if sha else UNKNOWN,
        git_dirty=dirty,
        git_ref=ref or UNKNOWN,
        commit_time=commit_time,
        commit_count=int(count_text) if count_text and count_text.isdigit() else 0,
        source_hash=source_hash(root, sources),
    )


def full_version(base: str, info: SourceInfo) -> str:
    """X.Y.Z for releases; X.Y.Z-SNAPSHOT+<sha or source hash>[.dirty] for snapshots."""
    if not base.endswith("-SNAPSHOT"):
        return base
    ident = info.source_hash if info.git_sha_short == UNKNOWN else info.git_sha_short
    return f"{base}+{ident}{'.dirty' if info.git_dirty else ''}"


VERSION_PATTERN = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-SNAPSHOT|-rc\.([1-9]\d*))?$")
MAX_REVISION = 65535


def channel_rank(base: str) -> int:
    """Orders the builds of one commit: snapshot 0, rc.1..rc.8 -> 1..8 (rc.9+ count as 8), release 9."""
    match = VERSION_PATTERN.match(base)
    if not match:
        raise ValueError(f"Version must be X.Y.Z, X.Y.Z-SNAPSHOT or X.Y.Z-rc.N, got {base!r}")
    if base.endswith("-SNAPSHOT"):
        return 0
    if match.group(4):
        return min(int(match.group(4)), 8)
    return 9


def numeric_version(base: str, info: SourceInfo) -> str:
    """The VSIX Identity version, which Visual Studio requires to be numeric: X.Y.Z.R with
    R = commit count * 10 + channel rank.

    Upgrade strategy: a build from a later commit always has a higher R, and for the same commit a
    release outranks its release candidates, which outrank snapshots, so each of them installs over
    the one before. Two builds of the same commit and channel (a rebuild, or a dirty working tree)
    get the same version: uninstall the old one first. Without git the commit count is 0.
    """
    rank = channel_rank(base)
    revision = info.commit_count * 10 + rank
    if revision > MAX_REVISION:
        raise ValueError(f"VSIX revision {revision} exceeds {MAX_REVISION}: too many commits for X.Y.Z.R")
    match = VERSION_PATTERN.match(base)
    assert match
    return f"{match.group(1)}.{match.group(2)}.{match.group(3)}.{revision}"


@dataclass(frozen=True)
class BuildInfo:
    name: str
    version: str
    vsix_version: str
    channel: str
    git_sha: str
    git_sha_short: str
    git_dirty: bool
    git_ref: str
    commit_time: str | None
    source_hash: str
    vs_target: str
    repo_url: str

    def summary(self) -> str:
        details = [self.channel, self.git_sha_short + (" dirty" if self.git_dirty else ""), self.source_hash]
        if self.commit_time:
            details.append(self.commit_time)
        return f"{self.name} {self.version} ({', '.join(details)})"

    def to_json(self) -> str:
        data = asdict(self)
        data["summary"] = self.summary()
        return json.dumps(data, indent=2) + "\n"


def create(name: str, base_version: str, vs_target: str, repo_url: str, info: SourceInfo) -> BuildInfo:
    return BuildInfo(
        name=name,
        version=full_version(base_version, info),
        vsix_version=numeric_version(base_version, info),
        channel=info.channel,
        git_sha=info.git_sha,
        git_sha_short=info.git_sha_short,
        git_dirty=info.git_dirty,
        git_ref=info.git_ref,
        commit_time=info.commit_time,
        source_hash=info.source_hash,
        vs_target=vs_target,
        repo_url=repo_url,
    )


def render_module(info: BuildInfo) -> str:
    """The generated build_info.py: constants plus summary(), like the generated BuildInfo.java."""

    def lit(value: object) -> str:
        return repr(value)

    return f'''"""Build constants, generated by build.py on every build. Do not edit."""

# Project name.
NAME = {lit(info.name)}
# Full version: X.Y.Z for releases, X.Y.Z-SNAPSHOT+sha for snapshots.
VERSION = {lit(info.version)}
# VSIX manifest version X.Y.Z.R, R = commit count * 10 + channel rank (snapshot 0, rc.N N, release 9).
VSIX_VERSION = {lit(info.vsix_version)}
# release, prerelease, snapshot (CI without a tag) or local.
CHANNEL = {lit(info.channel)}
# Full git commit SHA, or "unknown" without git.
GIT_SHA = {lit(info.git_sha)}
# Short git commit SHA, or "unknown" without git.
GIT_SHA_SHORT = {lit(info.git_sha_short)}
# Whether the working tree had uncommitted changes.
GIT_DIRTY = {lit(info.git_dirty)}
# Tag or branch, or "unknown".
GIT_REF = {lit(info.git_ref)}
# Commit time in ISO-8601 UTC, or None without git.
COMMIT_TIME = {lit(info.commit_time)}
# Hash of the sources ("src-" + 12 hex chars), present also without git.
SOURCE_HASH = {lit(info.source_hash)}
# Visual Studio versions the theme targets (VSIX InstallationTarget range).
VS_TARGET = {lit(info.vs_target)}
# Source repository.
REPO_URL = {lit(info.repo_url)}


def summary() -> str:
    """One line for the build log: name, version, channel, commit, source hash and commit time."""
    details = [CHANNEL, GIT_SHA_SHORT + (" dirty" if GIT_DIRTY else ""), SOURCE_HASH]
    if COMMIT_TIME is not None:
        details.append(COMMIT_TIME)
    return f"{{NAME}} {{VERSION}} ({{', '.join(details)}})"
'''
