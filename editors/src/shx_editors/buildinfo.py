"""Build metadata, generated on every build (never written by hand).

The shx.build-info rules (buildSrc/ in the ShX Minecraft plugins), ported to this Python build
like the Visual Studio build does: the same keys, the same version rules and the same SOURCE_HASH
algorithm, so every editor package can be traced back to its commit.

- Snapshots: ``X.Y.Z-SNAPSHOT+<sha>[.dirty]`` (``+src-<hash>`` without git); releases: ``X.Y.Z``.
- Channel: ``local`` outside CI; on GitHub Actions ``release`` / ``prerelease`` for tag builds,
  ``snapshot`` otherwise.
- Artifact file names keep the plain project version (no sha).
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

UNKNOWN = "unknown"
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:-SNAPSHOT|-rc\.[1-9]\d*)?$")


@dataclass(frozen=True)
class SourceInfo:
    channel: str
    git_sha: str
    git_sha_short: str
    git_dirty: bool
    git_ref: str
    commit_time: str | None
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
    # relpath, not relative_to: inputs live outside the project too (the shared palette, the LICENSE).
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
        source_hash=source_hash(root, sources),
    )


def full_version(base: str, info: SourceInfo) -> str:
    """X.Y.Z for releases; X.Y.Z-SNAPSHOT+<sha or source hash>[.dirty] for snapshots."""
    if not VERSION_PATTERN.match(base):
        raise ValueError(f"Version must be X.Y.Z, X.Y.Z-SNAPSHOT or X.Y.Z-rc.N, got {base!r}")
    if not base.endswith("-SNAPSHOT"):
        return base
    ident = info.source_hash if info.git_sha_short == UNKNOWN else info.git_sha_short
    return f"{base}+{ident}{'.dirty' if info.git_dirty else ''}"


@dataclass(frozen=True)
class BuildInfo:
    name: str
    version: str
    base_version: str
    channel: str
    git_sha: str
    git_sha_short: str
    git_dirty: bool
    git_ref: str
    commit_time: str | None
    source_hash: str
    # Editors the packages target, by target id ("vim": "Vim 8.2+, Neovim 0.9+").
    targets: dict[str, str] = field(default_factory=dict)
    repo_url: str = ""

    def summary(self) -> str:
        details = [self.channel, self.git_sha_short + (" dirty" if self.git_dirty else ""), self.source_hash]
        if self.commit_time:
            details.append(self.commit_time)
        return f"{self.name} {self.version} ({', '.join(details)})"

    def to_json(self) -> str:
        data = asdict(self)
        data["summary"] = self.summary()
        return json.dumps(data, indent=2) + "\n"


def create(name: str, base_version: str, targets: dict[str, str], repo_url: str, info: SourceInfo) -> BuildInfo:
    return BuildInfo(
        name=name,
        version=full_version(base_version, info),
        base_version=base_version,
        channel=info.channel,
        git_sha=info.git_sha,
        git_sha_short=info.git_sha_short,
        git_dirty=info.git_dirty,
        git_ref=info.git_ref,
        commit_time=info.commit_time,
        source_hash=info.source_hash,
        targets=dict(targets),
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
# Version from project.properties or --release-version, without the sha (used in artifact names).
BASE_VERSION = {lit(info.base_version)}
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
# Editor versions each package targets, by target id.
TARGETS = {lit(info.targets)}
# Source repository.
REPO_URL = {lit(info.repo_url)}


def summary() -> str:
    """One line for the build log: name, version, channel, commit, source hash and commit time."""
    details = [CHANNEL, GIT_SHA_SHORT + (" dirty" if GIT_DIRTY else ""), SOURCE_HASH]
    if COMMIT_TIME is not None:
        details.append(COMMIT_TIME)
    return f"{{NAME}} {{VERSION}} ({{', '.join(details)}})"
'''
