"""Read compressed and XML draw.io pages without rewriting untouched models."""

import base64
import copy
import hashlib
import html
import math
import os
import re
import shutil
import subprocess
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from uuid import uuid4


def model(page):
    node = page.find("mxGraphModel")
    if node is not None:
        return node
    payload = zlib.decompress(base64.b64decode(page.text), -15).decode()
    return ET.fromstring(urllib.parse.unquote(payload))


def styles(cell):
    return dict(
        part.split("=", 1) for part in cell.get("style", "").split(";") if "=" in part
    )


def plain(cell):
    value = cell.get("value", "")
    if styles(cell).get("html") == "1":
        value = html.unescape(
            re.sub(
                "<[^>]+>", "", re.sub(r"<(?:br\s*/?|/div|/p)>", "\n", value, flags=re.I)
            )
        )
    return value.strip()


class Book:
    def __init__(self, path=None):
        self.root = (
            ET.parse(path).getroot() if path else ET.Element("mxfile", type="device")
        )
        if self.root.tag == "mxGraphModel":
            node = self.root
            self.root = ET.Element("mxfile")
            ET.SubElement(
                self.root, "diagram", name=Path(path).stem, id=uuid4().hex
            ).append(node)
        if self.root.tag != "mxfile" or (path and not self.pages):
            raise ValueError("Expected draw.io XML")
        for page in self.pages:
            if not page.get("id"):
                page.set("id", uuid4().hex)
        if len(set(self.ids)) != len(self.pages):
            raise ValueError("Duplicate page IDs")

    @property
    def pages(self):
        return self.root.findall("diagram")

    @property
    def ids(self):
        return [page.get("id") for page in self.pages]

    def page(self, uid):
        return self.pages[self.ids.index(uid)]

    def inspect(self):
        for page in self.pages:
            m = model(page)
            cells = list(m.iter("mxCell"))
            yield dict(
                id=page.get("id"),
                name=page.get("name"),
                nodes=sum(c.get("vertex") == "1" for c in cells),
                edges=sum(c.get("edge") == "1" for c in cells),
                images=sum("image=" in c.get("style", "") for c in cells),
                sha256=hashlib.sha256(ET.tostring(m)).hexdigest(),
            )

    def diff(self, other):
        def mapping(book):
            return {
                r["id"]: (i, r["name"], r["sha256"])
                for i, r in enumerate(book.inspect())
            }

        a, b = mapping(self), mapping(other)
        return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))

    def merge(self, other):
        conflicts = set(self.ids) & set(other.ids)
        if conflicts:
            raise ValueError(f"Page ID collision: {conflicts}")
        self.root.extend(copy.deepcopy(other.pages))

    def split(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        for i, page in enumerate(self.pages, 1):
            single = Book()
            single.root.attrib.update(self.root.attrib)
            single.root.append(copy.deepcopy(page))
            single.save(folder / f"{i:03}.drawio")

    def edit(self, uid, changes=None, colors=None):
        """Patch explicit cells and/or exact style colors on one page."""
        page = self.page(uid)
        m = copy.deepcopy(model(page))
        changes = changes or {}
        colors = {a.lower(): b for a, b in (colors or {}).items()}
        missing = set(changes)
        for c in m.iter("mxCell"):
            key = c.get("id")
            patch = changes.get(key, {})
            missing.discard(key)
            if not patch and not colors:
                continue
            if set(patch) - {"text", "geometry", "style"}:
                raise ValueError(patch)
            geom = patch.get("geometry", {})
            if set(geom) - {"x", "y", "width", "height"}:
                raise ValueError(geom)
            if geom:
                c.find("mxGeometry").attrib.update({k: str(v) for k, v in geom.items()})
            parts = c.get("style", "").split(";")
            extra = dict(patch.get("style", {}))
            for i, s in enumerate(parts):
                k, sep, v = s.partition("=")
                if (
                    sep
                    and k
                    in (
                        "fillColor",
                        "strokeColor",
                        "fontColor",
                        "gradientColor",
                        "labelBackgroundColor",
                    )
                    and v.lower() in colors
                ):
                    parts[i] = k + "=" + colors[v.lower()]
            if extra:
                parts = (
                    [s for s in parts if s and s.split("=", 1)[0] not in extra]
                    + [f"{k}={v}" for k, v in extra.items()]
                    + [""]
                )
            if extra or "style" in c.attrib:
                c.set("style", ";".join(parts))
            if "text" in patch:
                text = patch["text"]
                c.set(
                    "value",
                    html.escape(text).replace("\n", "<br>")
                    if styles(c).get("html") == "1"
                    else text,
                )
        if missing:
            raise KeyError(missing)
        page.text = None
        page[:] = [m]
        self.root.attrib.pop("compressed", None)

    def save(self, path):
        if not self.pages:
            raise ValueError("Empty document")
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            ET.ElementTree(self.root).write(f, encoding="utf-8", xml_declaration=True)

    def check(self, font=None):
        """Heuristics on absolute top-level cells. Deliberate overlaps may be valid."""
        for uid in self.ids:
            m = model(self.page(uid))
            cells = list(m.iter("mxCell"))
            ids = {c.get("id") for c in m.iter() if c.get("id")}
            rects = []
            for c in cells:
                key = c.get("id")
                for k in ("source", "target", "parent"):
                    if c.get(k) and c.get(k) not in ids:
                        yield uid, key, "missing " + k
                g = c.find("mxGeometry")
                if g is None or c.get("vertex") != "1" or g.get("relative") == "1":
                    continue
                x, y, w, h = (
                    float(g.get(k, "0")) for k in ("x", "y", "width", "height")
                )
                text = plain(c)
                if font and text and w > 0:
                    from PIL import ImageFont

                    size = max(1, round(float(styles(c).get("fontSize", "12"))))
                    face = ImageFont.truetype(str(font), size)
                    rows = sum(
                        max(1, math.ceil(face.getlength(line) / w))
                        for line in text.splitlines()
                    )
                    if (
                        styles(c).get("whiteSpace") != "wrap"
                        and rows > len(text.splitlines())
                    ) or rows * size * 1.2 > h + 2:
                        yield uid, key, "possible text overflow"
                if c.get("parent") != "1":
                    continue
                if (
                    x < 0
                    or y < 0
                    or x + w > float(m.get("pageWidth", "inf"))
                    or y + h > float(m.get("pageHeight", "inf"))
                ):
                    yield uid, key, "outside first page"
                if text:
                    for other, l, t, r, b in rects:
                        if (
                            min(x + w, r) - max(x, l) > 1
                            and min(y + h, b) - max(y, t) > 1
                        ):
                            yield uid, key, "label overlap " + str(other)
                    rects.append((key, x, y, x + w, y + h))


def svg_check(path):
    root = ET.parse(path).getroot()
    if root.tag.split("}")[-1] != "svg":
        raise ValueError(path)
    tags = [n.tag.split("}")[-1] for n in root.iter()]
    return dict(
        foreignObject=tags.count("foreignObject"),
        switch=tags.count("switch"),
        images=tags.count("image"),
        fallback=bool(
            re.search(
                "viewer does not support|not supported by viewer|Text is not SVG|cannot display",
                " ".join(root.itertext()),
                re.I,
            )
        ),
    )


def export(src, out, uid=None, exe=None, scale=2):
    """Render one selected source page with draw.io Desktop."""
    src, out = Path(src).resolve(), Path(out).resolve()
    book = Book(src)
    if uid is None and len(book.pages) != 1:
        raise ValueError("Specify page ID for a collection")
    index = book.ids.index(uid) if uid is not None else 0
    fmt = out.suffix.lower().lstrip(".")
    if fmt not in ("png", "svg", "pdf"):
        raise ValueError(fmt)
    if out.exists():
        raise FileExistsError(out)
    exe = (
        exe
        or os.getenv("DRAWIO_EXE")
        or shutil.which("drawio")
        or shutil.which("draw.io")
    )
    if not exe:
        raise FileNotFoundError(
            "Install draw.io Desktop and set DRAWIO_EXE to its executable."
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        tmp = Path(folder) / out.name
        # draw.io changed the CLI page index base. Render only the selected page.
        if len(book.pages) > 1:
            single = Book()
            single.root.attrib.update(book.root.attrib)
            single.root.append(copy.deepcopy(book.pages[index]))
            src = Path(folder) / "selected.drawio"
            single.save(src)
        args = [
            str(exe),
            "--export",
            "--format",
            fmt,
            "--border",
            "10",
            "--output",
            str(tmp),
        ]
        if fmt == "png":
            args += ["--scale", str(scale)]
        elif fmt == "pdf":
            args += ["--crop"]
        subprocess.run(
            args + [str(src)],
            check=True,
            timeout=120,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if fmt == "svg":
            svg_check(tmp)
        elif fmt == "png":
            from PIL import Image

            with Image.open(tmp) as im:
                im.verify()
        elif not tmp.read_bytes().startswith(b"%PDF"):
            raise ValueError(tmp)
        with out.open("xb") as f:
            f.write(tmp.read_bytes())
    return out


def remove_svg_notice(src, out):
    """Remove only draw.io's standalone support link, keeping all label fallbacks."""
    from xml.dom import minidom

    dom = minidom.parseString(Path(src).read_bytes())
    root = dom.documentElement
    if root.localName != "svg":
        raise ValueError(src)
    for node in list(root.childNodes):
        if node.localName != "switch":
            continue
        links = node.getElementsByTagNameNS("*", "a")
        if len(links) != 1 or len(node.getElementsByTagNameNS("*", "text")) != 1:
            continue
        href = links[0].getAttribute("xlink:href") or links[0].getAttribute("href")
        if not href.endswith("/doc/faq/svg-export-text-problems"):
            continue
        if node.getElementsByTagNameNS(
            "*", "foreignObject"
        ) or node.getElementsByTagNameNS("*", "image"):
            continue
        if "Text is not SVG - cannot display" in links[0].toxml():
            root.removeChild(node)
    with Path(out).open("xb") as f:
        f.write(dom.toxml(encoding="utf-8"))
    return svg_check(out)
