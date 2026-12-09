"""In-memory theme model and its .vstheme XML form.

The XML is the same format the Visual Studio Color Theme Designer and the VsixColorCompiler use,
so the generated ShX.vstheme can also be opened in Microsoft's tools.
"""

from __future__ import annotations

import uuid
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Union

from .palette import Color

AUTO = "CT_AUTOMATIC"
"""Marker for "keep the colour the text already has" (e.g. selected text keeps syntax colours)."""

Value = Union[Color, str, None]

# Base themes a custom theme falls back to for every token it does not set.
DARK_THEME = "{1ded0138-47ce-435e-84ef-9ec1f439b749}"
LIGHT_THEME = "{de3dbbcd-f642-433c-8353-8f1df4370aba}"


@dataclass
class Entry:
    name: str
    background: Value = None
    foreground: Value = None


@dataclass
class Category:
    name: str
    guid: str
    entries: dict[str, Entry] = field(default_factory=dict)

    def set(self, name: str, background: Value = None, foreground: Value = None) -> None:
        if name in self.entries:
            raise ValueError(f"{self.name}: '{name}' is set twice")
        if background is None and foreground is None:
            raise ValueError(f"{self.name}: '{name}' has no colour")
        self.entries[name] = Entry(name, background, foreground)

    def bg(self, name: str, color: Value) -> None:
        self.set(name, background=color)

    def fg(self, name: str, color: Value) -> None:
        self.set(name, foreground=color)


@dataclass
class Theme:
    name: str
    guid: str
    fallback_id: str
    categories: list[Category] = field(default_factory=list)

    def category(self, name: str, guid: str) -> Category:
        guid = normalize_guid(guid)
        for existing in self.categories:
            if existing.guid == guid:
                if existing.name != name:
                    raise ValueError(f"Category {guid} is named both {existing.name!r} and {name!r}")
                return existing
        created = Category(name, guid)
        self.categories.append(created)
        return created

    def entry_count(self) -> int:
        return sum(len(c.entries) for c in self.categories)


def normalize_guid(value: str) -> str:
    """Returns the {xxxxxxxx-...} form in lower case; raises on anything that is not a GUID."""
    return "{" + str(uuid.UUID(value.strip())) + "}"


def _value_element(parent: ET.Element, tag: str, value: Value) -> None:
    if value is None:
        return
    if value == AUTO:
        ET.SubElement(parent, tag, Type="CT_AUTOMATIC", Source="00000000")
    elif isinstance(value, Color):
        ET.SubElement(parent, tag, Type="CT_RAW", Source=value.argb)
    else:
        raise TypeError(f"Unsupported colour value {value!r}")


def to_xml(theme: Theme, header_comment: str | None = None) -> str:
    root = ET.Element("Themes")
    if header_comment:
        root.append(ET.Comment(f" {header_comment} "))
    t = ET.SubElement(root, "Theme", Name=theme.name, GUID=normalize_guid(theme.guid),
                      FallbackId=normalize_guid(theme.fallback_id))
    for category in theme.categories:
        c = ET.SubElement(t, "Category", Name=category.name, GUID=category.guid)
        for entry in category.entries.values():
            e = ET.SubElement(c, "Color", Name=entry.name)
            _value_element(e, "Background", entry.background)
            _value_element(e, "Foreground", entry.foreground)
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"
