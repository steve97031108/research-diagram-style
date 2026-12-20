"""Offline palette selection. No network or project-specific figure numbers."""

import json
import os
from functools import lru_cache
from pathlib import Path


@lru_cache
def library():
    folder = Path(
        os.getenv("RESEARCH_GALLERY", Path.home() / ".research-figures" / "gallery")
    )
    path = folder / "科研配色库" / "palettes.json"
    if not path.exists():
        path = Path(__file__).with_name("palettes.json")
    return json.loads(path.read_text("utf-8-sig"))


def rgb(s):
    return tuple(int(s[i : i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return "#%02X%02X%02X" % tuple(
        round(i * (1 - t) + j * t) for i, j in zip(rgb(a), rgb(b))
    )


def lum(s):
    v = [x / 255 for x in rgb(s)]
    return sum(
        a * (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4)
        for a, x in zip((0.2126, 0.7152, 0.0722), v)
    )


def contrast(a, b):
    lo, hi = sorted([lum(a), lum(b)])
    return (hi + 0.05) / (lo + 0.05)


def shade(c, bg, minimum):
    for i in range(21):
        d = mix(c, "#141927", i / 20)
        if contrast(d, bg) >= minimum:
            return d
    return "#141927"


RULES = {
    "C": ("风险", "威胁", "失效", "防护", "安全", "risk", "threat", "safety"),
    "H": (
        "分类比较",
        "分组柱",
        "柱状",
        "折线",
        "散点",
        "bar chart",
        "scatter",
        "line chart",
    ),
    "G": ("对比", "对照", "比较", "comparison", "versus"),
    "A": (
        "总体",
        "框架",
        "总览",
        "架构",
        "路线",
        "甘特",
        "进度",
        "overview",
        "architecture",
        "gantt",
    ),
    "F": (
        "检测",
        "评测",
        "验证",
        "性能",
        "评估",
        "evaluation",
        "detection",
        "validation",
    ),
    "E": ("机理", "机制", "归因", "因果", "分层", "mechanism", "causal"),
    "B": (
        "背景",
        "环境",
        "定义",
        "概念",
        "原理",
        "definition",
        "concept",
        "environment",
    ),
    "D": (
        "流程",
        "步骤",
        "时序",
        "调用",
        "管线",
        "process",
        "workflow",
        "sequence",
        "pipeline",
    ),
}
ORDER = {
    "A": "blue purple green warm",
    "B": "blue cyan warm cream",
    "C": "blue coral cyan cream",
    "D": "blue cyan warm",
    "E": "purple blue coral",
    "F": "green cyan cream",
    "G": "blue green warm purple",
    "H": "blue warm green purple",
}


def choose_palette(
    content="", sections=3, *, scheme="auto", tone="deep", scale="categorical"
):
    """sections is the number of independent groups or a sequence of stable group names."""
    if isinstance(sections, str):
        raise TypeError("Pass a count or list of group names")
    labels = (
        [str(i + 1) for i in range(sections)]
        if isinstance(sections, int)
        else [str(k) for k in sections]
    )
    n = len(labels)
    if not n or len(set(labels)) != n:
        raise ValueError("Expected positive count or unique group names")
    if scale not in ("categorical", "sequential", "diverging") or tone not in (
        "soft",
        "deep",
        "original",
    ):
        raise ValueError("Invalid scale or tone")
    lib = library()
    content = content.casefold()
    auto = scheme == "auto"
    if auto:
        if any(
            any(
                word in label.casefold()
                for word in ("风险", "威胁", "失效", "risk", "threat")
            )
            for label in labels
        ):
            content = "风险 " + content
        scheme = next(
            (k for k, terms in RULES.items() if any(t in content for t in terms)),
            {1: "B", 2: "G", 3: "A", 4: "A"}.get(n, "deep"),
        )
    if scheme not in lib:
        raise ValueError("Unknown palette " + scheme)
    roles = lib["soft" if tone == "soft" else "deep"]["roles"]
    if scale != "categorical":
        if auto:
            scheme = "card6" if scale == "diverging" else "B"
            anchors = (
                ["#295F92", "#F5F6F7", "#AE4545"]
                if scale == "diverging"
                else ["#EFF5FA", "#295F92"]
            )
        else:
            anchors = lib[scheme]["colors"]
            if scale == "sequential":
                anchors = sorted(anchors, key=lum, reverse=True)
            elif len(anchors) == 2:
                anchors = [anchors[0], "#F5F6F7", anchors[-1]]

        def interp(t):
            x = t * (len(anchors) - 1)
            j = min(int(x), len(anchors) - 2)
            return mix(anchors[j], anchors[j + 1], x - j)

        colors = [interp(i / (n - 1) if n > 1 else 0) for i in range(n)]
    elif tone == "original" or scheme not in ORDER and scheme != "deep":
        colors = list(lib[scheme]["colors"])
        if auto and tone == "original" and n == 2 and scheme in ("C", "D"):
            colors = [colors[0], colors[2], colors[1], colors[3]]
    else:
        names = ORDER.get(scheme, "blue purple green warm cyan coral cream").split()
        if n == 2 and scheme == "A":
            names = ["blue", "purple"]
        if n == 2 and scheme == "D":
            names = ["blue", "warm"]
        colors = [roles[k] for k in names]
    if scale == "categorical":
        for name in "blue purple green warm cyan coral cream".split():
            if len(colors) >= n:
                break
            if roles[name] not in colors:
                colors.append(roles[name])
        if len(colors) < n and n <= 8:
            colors.append("#838993")
        base = colors[:]
        colors = [base[i % len(base)] for i in range(n)]
        if (
            auto
            and scheme == "C"
            and any(
                any(
                    w in str(s).lower()
                    for w in ("风险", "威胁", "失效", "risk", "threat")
                )
                for s in labels
            )
        ):
            red = roles["coral"] if tone != "original" else "#DA6D6D"
            pool = [v for v in base if v != red]
            j = 0
            for i, s in enumerate(labels):
                if any(
                    w in str(s).lower()
                    for w in ("风险", "威胁", "失效", "risk", "threat")
                ):
                    colors[i] = red
                else:
                    colors[i] = pool[j % len(pool)]
                    j += 1
    zones = []
    for label, accent in zip(labels, colors):
        fill = mix("#FFFFFF", accent, 0.22) if scale == "categorical" else accent
        ink = shade(accent, fill, 5) if lum(fill) > 0.2 else "#FFFFFF"
        if contrast(ink, fill) < 4.5:
            ink = "#000000"
        zones.append(
            dict(
                label=label,
                accent=accent,
                fill=fill,
                ink=ink,
                stroke=shade(accent, "#FFFFFF", 3.2),
                on_accent="#FFFFFF" if lum(accent) < 0.179 else "#000000",
            )
        )
    return dict(
        scheme=scheme,
        tone=tone,
        scale=scale,
        zones=zones,
        ink=roles["ink"],
        note=roles["note"],
        warning="分组较多或共用语义色，增加标签、线型、标记或分面"
        if n > 6 or len(set(colors)) < n
        else "",
    )
