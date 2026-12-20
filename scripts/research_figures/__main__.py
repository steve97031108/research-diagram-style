import argparse
import json
from pathlib import Path

from . import Book, contact_sheet, export, import_papers, search, svg_check
from .gallery import DEFAULT


def main():
    p = argparse.ArgumentParser(prog="research_figures")
    commands = p.add_subparsers(dest="cmd", required=True)
    pal = commands.add_parser("palette")
    pal.add_argument("content")
    pal.add_argument(
        "--sections", default="3", help="count or comma-separated section labels"
    )
    pal.add_argument("--scheme", default="auto")
    pal.add_argument("--tone", default="deep")
    pal.add_argument("--scale", default="categorical")
    for name in [
        "search",
        "import",
        "inspect",
        "diff",
        "check",
        "split",
        "merge",
        "edit",
        "export",
        "svg-clean",
        "svg-check",
    ]:
        c = commands.add_parser(name)
        if name in ("search", "import"):
            c.add_argument("--root", type=Path, default=DEFAULT)
        if name == "search":
            c.add_argument("query")
            c.add_argument("--limit", type=int, default=8)
            c.add_argument("--sheet")
        elif name in ("import", "merge"):
            c.add_argument("files", nargs="+", type=Path)
        else:
            c.add_argument("file", type=Path)
        if name in ("split", "merge", "edit", "export", "svg-clean"):
            c.add_argument("out", type=Path)
        if name in ("edit", "export"):
            c.add_argument("--id", required=name == "edit")
        if name == "edit":
            c.add_argument("--patch", type=Path, required=True)
        if name == "diff":
            c.add_argument("other")
        if name == "check":
            c.add_argument("--font")
    a = p.parse_args()
    if a.cmd == "palette":
        from .palette import choose_palette

        sections = (
            int(a.sections)
            if a.sections.isdigit()
            else [s.strip() for s in a.sections.replace("，", ",").split(",")]
        )
        result = choose_palette(
            a.content, sections, scheme=a.scheme, tone=a.tone, scale=a.scale
        )
    elif a.cmd == "search":
        result = search(a.query, a.limit, a.root)
        if a.sheet:
            contact_sheet(result, a.sheet)
    elif a.cmd == "import":
        result = import_papers(
            [
                f
                for x in a.files
                for f in (sorted(x.glob("*.pdf")) if x.is_dir() else [x])
            ],
            a.root,
        )
        from .catalog import build

        build(a.root)
    elif a.cmd == "svg-clean":
        from .drawio import remove_svg_notice

        result = remove_svg_notice(a.file, a.out)
    elif a.cmd == "svg-check":
        result = svg_check(a.file)
    elif a.cmd == "export":
        result = str(export(a.file, a.out, a.id))
    elif a.cmd == "merge":
        b = Book()
        for f in a.files:
            b.merge(Book(f))
        b.save(a.out)
        result = b.ids
    else:
        b = Book(a.file)
        if a.cmd == "inspect":
            result = list(b.inspect())
        elif a.cmd == "diff":
            result = b.diff(Book(a.other))
        elif a.cmd == "check":
            result = list(b.check(a.font))
        elif a.cmd == "split":
            b.split(a.out)
            result = b.ids
        elif a.cmd == "edit":
            b.edit(a.id, **json.loads(a.patch.read_text(encoding="utf-8-sig")))
            b.save(a.out)
            result = b.diff(Book(a.file))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
