"""Compiles a .vstheme XML file into the .pkgdef registration Visual Studio loads.

This is a line-by-line port of the colour compiler in Microsoft's Theme Converter
(https://github.com/microsoft/theme-converter, MIT): XmlFileReader.cs, PkgDefWriter.cs,
PkgDefFileWriter.cs, VersionedBinaryWriter.cs, CategoryRecord.cs and ColorRecord.cs. Keeping the
port faithful means the output matches what Microsoft.VisualStudio.VsixColorCompiler produces, but
the build needs neither Windows nor the Visual Studio SDK.

Binary layout of one category's "Data" value (all integers little-endian):

    int32  total length in bytes, including this field
    int32  version (11)
    int32  number of categories (always 1 here)
    16 B   category GUID (.NET Guid.ToByteArray order)
    int32  number of colours
    per colour:
        int32  name length, then the UTF-8 name
        byte   background type (__VSCOLORTYPE), then uint32 value for RAW/COLORINDEX/SYSCOLOR/AUTOMATIC
        byte   foreground type, then uint32 value likewise

CT_RAW values are stored as 0xAABBGGRR, i.e. the bytes R, G, B, A.
"""

from __future__ import annotations

import io
import struct
import uuid
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

EXPECTED_VERSION = 11

CT_INVALID, CT_RAW, CT_COLORINDEX, CT_SYSCOLOR, CT_VSCOLOR, CT_AUTOMATIC, CT_TRACK_FOREGROUND, CT_TRACK_BACKGROUND = range(8)
COLOR_TYPES = {
    "CT_INVALID": CT_INVALID, "CT_RAW": CT_RAW, "CT_COLORINDEX": CT_COLORINDEX, "CT_SYSCOLOR": CT_SYSCOLOR,
    "CT_VSCOLOR": CT_VSCOLOR, "CT_AUTOMATIC": CT_AUTOMATIC, "CT_TRACK_FOREGROUND": CT_TRACK_FOREGROUND,
    "CT_TRACK_BACKGROUND": CT_TRACK_BACKGROUND,
}
_VALID_WITH_VALUE = {CT_RAW, CT_SYSCOLOR, CT_AUTOMATIC, CT_COLORINDEX}

# ColorManager.RequiredThemes: these are never re-registered by a custom theme package.
BUILT_IN_THEMES = {
    uuid.UUID("de3dbbcd-f642-433c-8353-8f1df4370aba"),  # Light
    uuid.UUID("1ded0138-47ce-435e-84ef-9ec1f439b749"),  # Dark
    uuid.UUID("a4d6a176-b948-4b29-8c66-53c97a1ed7d0"),  # Blue
    uuid.UUID("ce94d289-8481-498b-8ca9-9b6191a315b9"),  # AdditionalContrast
    uuid.UUID("a5c004b4-2d4b-494e-bf01-45fc492522c7"),  # HighContrast
}


@dataclass
class ColorEntry:
    name: str
    background_type: int = CT_INVALID
    background: int = 0
    foreground_type: int = CT_INVALID
    foreground: int = 0


@dataclass
class ParsedCategory:
    guid: uuid.UUID
    name: str


@dataclass
class ParsedTheme:
    guid: uuid.UUID
    name: str
    fallback_id: uuid.UUID | None
    # (category guid) -> ordered colour entries, in document order
    colors: dict[uuid.UUID, dict[str, ColorEntry]] = field(default_factory=dict)


def _swap_argb_to_abgr(argb: int, color_type: int) -> int:
    if color_type != CT_RAW:
        return argb
    alpha = (argb >> 24) & 0xFF
    r = (argb >> 16) & 0xFF
    g = (argb >> 8) & 0xFF
    b = argb & 0xFF
    return (alpha << 24) | (b << 16) | (g << 8) | r


def _parse_guid(value: str | None) -> uuid.UUID | None:
    if not value:
        return None
    try:
        return uuid.UUID(value.strip())
    except ValueError:
        return None


def read_vstheme(xml_text: str) -> tuple[list[ParsedTheme], dict[uuid.UUID, ParsedCategory]]:
    """XmlFileReader: walks Theme / Category / Color / Background / Foreground in document order."""
    themes: dict[uuid.UUID, ParsedTheme] = {}
    categories: dict[uuid.UUID, ParsedCategory] = {}
    current_theme: ParsedTheme | None = None
    current_category: ParsedCategory | None = None
    current_entry: ColorEntry | None = None

    for element in ET.fromstring(xml_text).iter():
        tag = element.tag
        if tag == "Theme":
            guid = _parse_guid(element.get("GUID"))
            if guid is not None:
                current_theme = themes.setdefault(guid, ParsedTheme(guid, "", None))
                current_theme.name = element.get("Name") or ""
                current_theme.fallback_id = _parse_guid(element.get("FallbackId"))
        elif tag == "Category":
            guid = _parse_guid(element.get("GUID"))
            if guid is not None:
                current_category = categories.setdefault(guid, ParsedCategory(guid, element.get("Name") or ""))
        elif tag == "Color":
            if current_theme is None or current_category is None:
                raise ValueError("<Color> outside a <Theme>/<Category>")
            name = element.get("Name") or ""
            bucket = current_theme.colors.setdefault(current_category.guid, {})
            current_entry = bucket.setdefault(name, ColorEntry(name))
        elif tag in ("Background", "Foreground"):
            if current_entry is None:
                raise ValueError(f"<{tag}> outside a <Color>")
            color_type = COLOR_TYPES.get(element.get("Type") or "", CT_INVALID)
            source_text = element.get("Source")
            try:
                source = int(source_text, 16) if source_text else None
            except ValueError:
                source = None
            if tag == "Background":
                current_entry.background_type = color_type
                if source is not None:
                    current_entry.background = _swap_argb_to_abgr(source, color_type)
            else:
                current_entry.foreground_type = color_type
                if source is not None:
                    current_entry.foreground = _swap_argb_to_abgr(source, color_type)
    return list(themes.values()), categories


def _write_color(out: io.BytesIO, entry: ColorEntry) -> None:
    name = entry.name.encode("utf-8")
    out.write(struct.pack("<i", len(name)))
    out.write(name)
    out.write(struct.pack("<B", entry.background_type))
    if entry.background_type in _VALID_WITH_VALUE:
        out.write(struct.pack("<I", entry.background))
    out.write(struct.pack("<B", entry.foreground_type))
    if entry.foreground_type in _VALID_WITH_VALUE:
        out.write(struct.pack("<I", entry.foreground))


def category_blob(category: uuid.UUID, entries: list[ColorEntry]) -> bytes:
    """PopulateThemeCategoryInfo + VersionedBinaryWriter.WriteVersioned."""
    body = io.BytesIO()
    body.write(struct.pack("<i", 1))          # CategoryCollectionRecord: one category
    body.write(category.bytes_le)            # Guid.ToByteArray()
    body.write(struct.pack("<i", len(entries)))
    for entry in entries:
        _write_color(body, entry)
    payload = body.getvalue()
    return struct.pack("<ii", 8 + len(payload), EXPECTED_VERSION) + payload


def compile_pkgdef(xml_text: str) -> str:
    """PkgDefWriter.SaveToFile: registration values first, then one Data value per (theme, category)."""
    themes, categories = read_vstheme(xml_text)
    lines: list[str] = []
    last_section = ""

    def write(section: str, value_name: str | None = None, value: str | None = None) -> None:
        nonlocal last_section
        if section != last_section:
            if last_section:
                lines.append("")
            lines.append(f"[{section}]")
            last_section = section
        if value_name:
            key = "@" if value_name == "@" else f'"{value_name}"'
            lines.append(f"{key}={value}")

    for theme in themes:
        if theme.guid in BUILT_IN_THEMES:
            continue
        section = f"$RootKey$\\Themes\\{{{theme.guid}}}"
        write(section, "@", f'"{theme.name}"')
        write(section, "Name", f'"{theme.name}"')
        if theme.fallback_id is not None:
            write(section, "FallbackId", f'"{{{theme.fallback_id}}}"')

    for theme in themes:
        for category_guid, entries in theme.colors.items():
            if not entries:
                continue
            category = categories[category_guid]
            section = f"$RootKey$\\Themes\\{{{theme.guid}}}\\{category.name}"
            write(section)
            blob = category_blob(category_guid, list(entries.values()))
            write(section, "Data", "hex:" + ",".join(f"{b:02x}" for b in blob))

    return "\r\n".join(lines) + "\r\n"


# --- Reading compiled output back (used by the build's self-check and the tests) ---

@dataclass
class DecodedColor:
    name: str
    background_type: int
    background: int | None
    foreground_type: int
    foreground: int | None

    @staticmethod
    def argb(abgr: int | None) -> str | None:
        """Turns a stored CT_RAW value back into the AARRGGBB text form."""
        if abgr is None:
            return None
        return f"{(abgr >> 24) & 0xFF:02X}{abgr & 0xFF:02X}{(abgr >> 8) & 0xFF:02X}{(abgr >> 16) & 0xFF:02X}"


def decode_blob(blob: bytes) -> tuple[uuid.UUID, list[DecodedColor]]:
    stream = io.BytesIO(blob)
    total, version = struct.unpack("<ii", stream.read(8))
    if total != len(blob):
        raise ValueError(f"Length field {total} != blob size {len(blob)}")
    if version != EXPECTED_VERSION:
        raise ValueError(f"Unexpected version {version}")
    (count,) = struct.unpack("<i", stream.read(4))
    if count != 1:
        raise ValueError(f"Expected one category per blob, got {count}")
    guid = uuid.UUID(bytes_le=stream.read(16))
    (colors,) = struct.unpack("<i", stream.read(4))
    out: list[DecodedColor] = []
    for _ in range(colors):
        (length,) = struct.unpack("<i", stream.read(4))
        name = stream.read(length).decode("utf-8")
        values: list[int | None] = []
        types: list[int] = []
        for _side in range(2):
            (kind,) = struct.unpack("<B", stream.read(1))
            types.append(kind)
            values.append(struct.unpack("<I", stream.read(4))[0] if kind in _VALID_WITH_VALUE else None)
        out.append(DecodedColor(name, types[0], values[0], types[1], values[1]))
    if stream.read():
        raise ValueError("Trailing bytes after the last colour")
    return guid, out


def decode_pkgdef(text: str) -> dict[str, dict[str, str]]:
    """Parses pkgdef text into {section: {value name: raw value}}."""
    sections: dict[str, dict[str, str]] = {}
    current: dict[str, str] | None = None
    for raw in text.lstrip("﻿").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            current = sections.setdefault(line[1:-1], {})
        elif current is not None and "=" in line:
            key, value = line.split("=", 1)
            current[key.strip('"')] = value
    return sections
