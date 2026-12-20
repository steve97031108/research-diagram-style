"""Native shapes with independent layout, content and palette."""

import xml.etree.ElementTree as ET
from uuid import uuid4

from .drawio import Book
from .palette import choose_palette

THEMES = {
    "violet": dict(
        light="#AAA8BF",
        mid="#78799E",
        dark="#42416F",
        ink="#252747",
        soft="#EEEDF5",
        faint="#F7F6FA",
        white="#FFFFFF",
        orange="#C66A2E",
    ),
    "zones": dict(
        ink="#213448",
        mid="#526D86",
        white="#FFFFFF",
        soft="#E3EEF7",
        dark="#365773",
        teal="#23695E",
        mint="#DCF0EB",
        sand="#F9EBD8",
        brown="#854B24",
    ),
    "mono": dict(
        ink="#202020", mid="#555555", white="#FFFFFF", soft="#EEEEEE", dark="#222222"
    ),
}


class Figure:
    def __init__(
        self,
        name,
        width,
        height,
        *,
        uid=None,
        theme="auto",
        font="Arial",
        sections=3,
        content=None,
        tone="deep",
        scheme="auto",
    ):
        self.plan = None
        if theme == "auto":
            self.plan = choose_palette(
                content or name, sections, scheme=scheme, tone=tone
            )
            z = self.plan["zones"][0]
            self.palette = {
                **THEMES["violet"],
                "soft": z["fill"],
                "mid": z["stroke"],
                "dark": z["ink"],
                "ink": self.plan["ink"],
            }
        else:
            self.palette = THEMES[theme] if isinstance(theme, str) else theme
        self.font = font
        self.book = Book()
        page = ET.SubElement(
            self.book.root, "diagram", id=uid or uuid4().hex, name=name
        )
        model = ET.SubElement(
            page,
            "mxGraphModel",
            page="1",
            pageWidth=str(width),
            pageHeight=str(height),
            background="#FFFFFF",
        )
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.nodes = set()

    def color(self, key):
        return self.palette.get(key, key)

    def box(
        self,
        id,
        text,
        x,
        y,
        w,
        h,
        fill="soft",
        stroke="mid",
        color="ink",
        font=16,
        bold=False,
        radius=8,
        sw=1,
        dash=False,
        shape="rectangle",
        source=None,
        zone=None,
    ):
        if not id or id in self.nodes or id in ("0", "1") or min(w, h) <= 0:
            raise ValueError(id)
        if zone is not None:
            if self.plan is None:
                raise ValueError("zone requires theme=auto")
            z = next((z for z in self.plan["zones"] if z["label"] == str(zone)), None)
            if z is None:
                raise ValueError(f"Unknown section {zone}")
            if fill == "soft":
                fill = z["fill"]
            if stroke == "mid":
                stroke = z["stroke"]
            if color == "ink":
                color = z["ink"] if fill == z["fill"] else self.plan["ink"]
        self.nodes.add(id)
        style = (
            f"whiteSpace=nowrap;html=0;shape={shape};autosize=0;fillColor={self.color(fill)};"
            f"strokeColor={self.color(stroke)};strokeWidth={sw};fontColor={self.color(color)};"
            f"fontSize={font};fontFamily={self.font};fontStyle={int(bold)};align=center;"
            f"verticalAlign=middle;rounded={int(bool(radius))};absoluteArcSize=1;arcSize={radius * 2};dashed={int(dash)};"
        )
        cell = ET.SubElement(
            self.root, "mxCell", id=id, value=text, style=style, vertex="1", parent="1"
        )
        if source:
            cell.set("data-source", str(source))
        ET.SubElement(
            cell,
            "mxGeometry",
            {"as": "geometry"},
            x=str(x),
            y=str(y),
            width=str(w),
            height=str(h),
        )
        return id

    def label(self, id, text, x, y, w, h, **kw):
        return self.box(
            id, text, x, y, w, h, fill="none", stroke="none", radius=0, **kw
        )

    def edge(
        self, a, b, color="mid", width=2, dash=False, arrow=True, points=(), label=""
    ):
        if not {a, b} <= self.nodes:
            raise ValueError((a, b))
        style = f"edgeStyle={'none' if points else 'orthogonalEdgeStyle'};strokeColor={self.color(color)};strokeWidth={width};endArrow={'block' if arrow else 'none'};dashed={int(dash)};html=0;"
        cell = ET.SubElement(
            self.root,
            "mxCell",
            id=uuid4().hex,
            style=style,
            edge="1",
            parent="1",
            source=a,
            target=b,
            value=label,
        )
        geo = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
        if points:
            arr = ET.SubElement(geo, "Array", {"as": "points"})
            for x, y in points:
                ET.SubElement(arr, "mxPoint", x=str(x), y=str(y))

    def save(self, path):
        self.book.save(path)
