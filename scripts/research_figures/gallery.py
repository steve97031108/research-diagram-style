"""Local collection adapters and caption-page indexing."""

import hashlib
import json
import os
import re
import shutil
from pathlib import Path

DEFAULT = Path(
    os.environ.get("RESEARCH_GALLERY", Path.home() / ".research-figures" / "gallery")
)
CAP = re.compile(
    r"^(?:Fig(?:ure)?\.?\s*[A-Z]?\d+|图\s*\d+)(?:\s*[:.：．|\-–]\s*\S|\s+[A-Z]\w+\b)",
    re.I,
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def import_papers(files, root=DEFAULT):
    """Incremental, byte-deduplicated PDF copies. One preview per caption page."""
    import pymupdf

    base = Path(root) / "本地论文"
    for name in ("pdf", "view", "thumb"):
        (base / name).mkdir(exist_ok=True, parents=True)
    index = base / "index.json"
    data = read(index) if index.exists() else {"version": 1, "papers": {}, "items": []}
    for path in map(Path, files):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        papers = data["papers"]
        source = str(path.resolve())
        if digest in papers and (base / papers[digest]["pdf"]).is_file():
            if source not in papers[digest]["sources"]:
                papers[digest]["sources"].append(source)
            continue
        key = digest[:20]
        dest = f"pdf/{key}.pdf"
        records = []
        with pymupdf.open(path) as doc:
            title = (doc.metadata.get("title") or path.stem).strip()
            for page in doc:
                captions = []
                for block in page.get_text("blocks"):
                    text = " ".join(block[4].split())
                    if CAP.match(text):
                        captions.append(text[:350])
                if not captions:
                    continue
                ident = f"{key}-p{page.number + 1:03}"
                record = dict(
                    id=ident,
                    title=title,
                    filename=path.name,
                    page=page.number + 1,
                    pdf=dest,
                    captions=captions,
                    sha256=digest,
                )
                for folder, width in (("view", 1150), ("thumb", 285)):
                    record[folder] = f"{folder}/{ident}.png"
                    scale = width / page.rect.width
                    page.get_pixmap(
                        matrix=pymupdf.Matrix(scale, scale), alpha=False
                    ).save(str(base / record[folder]))
                records.append(record)
            if (base / dest).exists() and hashlib.sha256(
                (base / dest).read_bytes()
            ).hexdigest() != digest:
                raise FileExistsError(dest)
            shutil.copyfile(path, base / dest)
            papers[digest] = dict(
                title=title,
                sources=list(
                    dict.fromkeys(papers.get(digest, {}).get("sources", []) + [source])
                ),
                pdf=dest,
                pages=len(doc),
                preview_pages=len(records),
            )
            data["items"].extend(records)
    temp = index.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(index)
    return len(data["papers"]), len(data["items"])


def entries(root=DEFAULT):
    root = Path(root)
    if not root.is_dir():
        raise FileNotFoundError(root)
    for kind in ("绘图模板画廊", "真实论文参考图库", "AI构图参考图", "本地论文"):
        base = root / kind
        index = base / ("refs.json" if kind == "AI构图参考图" else "index.json")
        if not index.exists():
            continue
        data = read(index)
        if kind == "绘图模板画廊":
            for item in data["templates"]:
                files = item["files"]
                f = files.get("ink") or next(iter(files.values()))
                yield kind, item, base / f["thumb"]
        elif kind == "AI构图参考图":
            for key, item in data["refs"].items():
                yield kind, dict(item, layout=key), base / item["file"]
        else:
            for item in data["items"]:
                yield kind, item, base / item.get("view", f"view/{item['id']}.webp")


def search(query, limit=8, root=DEFAULT):
    terms = query.casefold().split()
    hits = []
    for kind, item, path in entries(root):
        haystack = (kind + " " + json.dumps(item, ensure_ascii=False)).casefold()
        if all(t in haystack for t in terms) and path.is_file():
            title = item.get("name") or item.get("title", "")
            score = sum(t in title.casefold() for t in terms)
            hits.append(
                (
                    score,
                    dict(collection=kind, id=item["id"], title=title, path=str(path)),
                )
            )
    return [hit for score, hit in sorted(hits, key=lambda x: -x[0])[:limit]]


def contact_sheet(hits, output):
    from PIL import Image, ImageDraw, ImageOps

    if not hits:
        raise ValueError("No matching previews")
    cols = min(3, len(hits))
    sheet = Image.new(
        "RGB", (cols * 390, ((len(hits) + cols - 1) // cols) * 320), "white"
    )
    for i, hit in enumerate(hits):
        x, y = i % cols * 390, i // cols * 320
        with Image.open(hit["path"]) as image:
            im = ImageOps.contain(image.convert("RGBA"), (376, 286))
            sheet.paste(im, (x + (390 - im.width) // 2, y + 6), im)
        ImageDraw.Draw(sheet).text((x + 8, y + 295), str(i + 1), fill="black")
    sheet.save(output)
