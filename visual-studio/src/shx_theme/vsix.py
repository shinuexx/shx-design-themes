"""Packages the compiled theme as a VSIX (an OPC zip), the same layout Microsoft.VSSDK.BuildTools 18.x
produces for a pkgdef-only extension: extension.vsixmanifest, manifest.json, catalog.json,
[Content_Types].xml and the payload files.

CI packs the same manifest and payload with the real build tools and compares the JSON files
(.github/workflows/visual-studio.yml, job vssdk; vssdk-reference/)."""

from __future__ import annotations

import hashlib
import json
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

CONTENT_TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="vsixmanifest" ContentType="text/xml" />
  <Default Extension="json" ContentType="application/json" />
  <Default Extension="pkgdef" ContentType="text/plain" />
  <Default Extension="vstheme" ContentType="text/xml" />
  <Default Extension="png" ContentType="application/octet-stream" />
  <Default Extension="txt" ContentType="text/plain" />
</Types>
"""

CORE_EDITOR = "Microsoft.VisualStudio.Component.CoreEditor"
# The SDK marker the 18.x build tools write into manifest.json and catalog.json. The Marketplace rejects an
# extension for Visual Studio 2026 (API 18.0+) without it: "was not built with an up-to-date VSSDK".
SDK = "18.0"


@dataclass(frozen=True)
class VsixSpec:
    extension_id: str
    version: str              # numeric X.Y.Z.N
    publisher: str
    display_name: str
    description: str
    tags: str
    vs_target: str            # e.g. [18.0,19.0)
    more_info: str | None
    pkgdef_name: str
    icon_name: str | None
    preview_name: str | None
    license_name: str | None = None


def _extension_dir(extension_id: str) -> str:
    """VSSDK picks a random folder name; derive a stable one from the id instead."""
    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789"
    digest = hashlib.sha256(extension_id.encode("utf-8")).digest()
    name = "".join(alphabet[b % len(alphabet)] for b in digest[:8]) + "." + "".join(
        alphabet[b % len(alphabet)] for b in digest[8:11])
    return "[installdir]\\Common7\\IDE\\Extensions\\" + name


def _min_version(vs_target: str) -> str:
    """[18.0,19.0) -> [18.0,) (the Prerequisite range in extension.vsixmanifest)"""
    return vs_target.split(",")[0] + ",)"


def _min_bound(vs_target: str) -> str:
    """[18.0,19.0) -> 18.0 (how the 18.x build tools write the dependency in manifest.json and catalog.json)"""
    return vs_target.split(",")[0].lstrip("[(").strip()


def vsixmanifest(spec: VsixSpec) -> str:
    targets = "\n".join(
        f'    <InstallationTarget Id="Microsoft.VisualStudio.Community" Version="{spec.vs_target}">\n'
        f"      <ProductArchitecture>{arch}</ProductArchitecture>\n"
        f"    </InstallationTarget>"
        for arch in ("amd64", "arm64")
    )
    # The VSIX schema fixes the order: ... MoreInfo, License, GettingStartedGuide, ReleaseNotes, Icon, PreviewImage,
    # Tags. The VSSDK build tools reject a manifest that breaks it (VSSDK1062).
    optional = ""
    if spec.more_info:
        optional += f"    <MoreInfo>{escape(spec.more_info)}</MoreInfo>\n"
    if spec.license_name:
        optional += f"    <License>{spec.license_name}</License>\n"
    if spec.icon_name:
        optional += f"    <Icon>Resources\\{spec.icon_name}</Icon>\n"
    if spec.preview_name:
        optional += f"    <PreviewImage>Resources\\{spec.preview_name}</PreviewImage>\n"
    return f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Id="{escape(spec.extension_id)}" Version="{spec.version}" Language="en-US" Publisher="{escape(spec.publisher)}" />
    <DisplayName>{escape(spec.display_name)}</DisplayName>
    <Description xml:space="preserve">{escape(spec.description)}</Description>
{optional}    <Tags>{escape(spec.tags)}</Tags>
  </Metadata>
  <Installation>
{targets}
  </Installation>
  <Prerequisites>
    <Prerequisite Id="{CORE_EDITOR}" Version="{_min_version(spec.vs_target)}" DisplayName="Visual Studio core editor" />
  </Prerequisites>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.VsPackage" Path="{spec.pkgdef_name}" />
  </Assets>
</PackageManifest>
"""


def build_vsix(spec: VsixSpec, payload: dict[str, bytes], output: Path, timestamp: tuple[int, ...]) -> None:
    """``payload`` maps paths inside the VSIX (e.g. "ShX.pkgdef", "Resources/icon.png") to bytes."""
    files = {"extension.vsixmanifest": vsixmanifest(spec).encode("utf-8"), **payload}
    install_size = sum(len(data) for data in files.values())
    extension_dir = _extension_dir(spec.extension_id)
    dependencies = {CORE_EDITOR: _min_bound(spec.vs_target)}

    manifest = {
        "id": spec.extension_id,
        "version": spec.version,
        "type": "Vsix",
        "sdk": SDK,
        "vsixId": spec.extension_id,
        "extensionDir": extension_dir,
        "files": [{"fileName": "/" + name, "sha256": None} for name in files],
        "installSizes": {"targetDrive": install_size},
        "dependencies": dependencies,
    }

    def catalog(vsix_size: int) -> bytes:
        data = {
            "manifestVersion": "1.1",
            "info": {"id": f"{spec.extension_id},version={spec.version},sdk={SDK}", "manifestType": "Extension"},
            "packages": [
                {
                    "id": f"Component.{spec.extension_id}",
                    "version": spec.version,
                    "type": "Component",
                    "extension": True,
                    "dependencies": {spec.extension_id: spec.version, **dependencies},
                    "localizedResources": [
                        {"language": "en-US", "title": spec.display_name, "description": spec.description}
                    ],
                },
                {
                    "id": spec.extension_id,
                    "version": spec.version,
                    "type": "Vsix",
                    "sdk": SDK,
                    "payloads": [{"fileName": output.name, "size": vsix_size}],
                    "vsixId": spec.extension_id,
                    "extensionDir": extension_dir,
                    "installSizes": {"targetDrive": install_size},
                },
            ],
        }
        return json.dumps(data, separators=(",", ":")).encode("utf-8")

    def write(vsix_size: int) -> int:
        output.parent.mkdir(parents=True, exist_ok=True)
        entries = {
            "[Content_Types].xml": CONTENT_TYPES.encode("utf-8"),
            **files,
            "manifest.json": json.dumps(manifest, separators=(",", ":")).encode("utf-8"),
            "catalog.json": catalog(vsix_size),
        }
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for name, data in entries.items():
                info = zipfile.ZipInfo(name, date_time=timestamp)  # fixed time: reproducible output
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, data)
        return output.stat().st_size

    # catalog.json records the size of the VSIX that contains it: rewrite until the size is stable.
    size = 0
    for _ in range(5):
        new_size = write(size)
        if new_size == size:
            return
        size = new_size
    write(size)
