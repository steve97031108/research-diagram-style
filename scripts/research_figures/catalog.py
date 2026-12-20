"""Build a self-contained local index page with relative preview links."""

import json
from pathlib import Path

from .gallery import DEFAULT, entries


def build(root=DEFAULT):
    root = Path(root)
    cards = []
    for kind, item, path in entries(root):
        title = item.get("name") or item.get("title") or item["id"]
        preview = path.relative_to(root).as_posix()
        thumb = preview.replace("/view/", "/thumb/")
        if not (root / thumb).is_file():
            thumb = preview
        sub = item.get("fit") or item.get("use") or item.get("layout") or item["id"]
        link = ""
        if "pdf" in item:
            sub = "p. " + str(item["page"]) + " · " + " ".join(item["captions"])
            link = kind + "/" + item["pdf"] + "#page=" + str(item["page"])
        if "files" in item:
            src = item["files"].get("ink", {}).get("drawio")
            if src:
                link = kind + "/" + src
        cards.append(
            [
                kind,
                title,
                sub,
                thumb,
                preview,
                link,
                item.get("filename", ""),
                item.get("keywords", []),
            ]
        )
    data = json.dumps(cards, ensure_ascii=False).replace("<", r"\u003c")
    dest = root / "浏览图库.html"
    dest.write_text(PAGE.replace("/*items*/", data), encoding="utf8")
    return len(cards)


PAGE = """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>科研绘图参考库</title>
<style>
*{box-sizing:border-box}body{background:#f5f6fa;color:#232444;font:15px/1.5 system-ui;margin:0 auto;padding:2vw;max-width:1580px}
header{position:sticky;top:0;background:#f5f6fa;padding:12px 0}h1{margin:0 0 8px;font-size:24px}
button,input{font:inherit;padding:7px 12px;border:1px solid #d9dbe5;border-radius:8px;background:white;color:inherit;margin:3px}
input{width:min(94%,360px)}button{cursor:pointer}button.active{background:#42416f;color:white}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,285px),1fr));gap:16px}
article{padding:14px;background:white;border-radius:12px;overflow-wrap:anywhere}img{width:100%;height:232px;object-fit:contain}
small{color:#596582}a{color:#23695e}h3,p{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden;margin:7px 0}
h3{-webkit-line-clamp:2;font-size:15px}p{-webkit-line-clamp:3;color:#515471;font-size:13px}
footer{text-align:center;padding:20px}span{margin:8px}
</style>
<header><h1>科研绘图参考库</h1><div id="tabs"></div>
<input id="query" placeholder="按标题、关键词或原文图注搜索"><span id="count"></span><small>点击图片看大图 · 复用前核对来源与许可</small></header>
<main></main><footer><button id="prev">上一页</button><span id="pos"></span><button id="next">下一页</button></footer>
<script>
const rows=/*items*/, el=s=>document.querySelector(s), create=(tag,parent,text)=>{let n=document.createElement(tag);parent.append(n);if(text)n.textContent=text;return n};
let kind="本地论文",page=0;
for(let k of ["全部","本地论文","绘图模板画廊","真实论文参考图库","AI构图参考图"]){
 let b=create("button",el("#tabs"),k);b.onclick=()=>{kind=k;page=0;draw()}
}
function draw(){
 const terms=el("#query").value.toLowerCase().split(/\\s+/);
 let hits=rows.filter(r=>(kind==="全部"||r[0]===kind)&&terms.every(t=>r.join(" ").toLowerCase().includes(t)));
 el("#count").textContent=hits.length+" 项";
 for(let b of el("#tabs").children)b.classList.toggle("active",b.textContent===kind);
 let m=el("main");m.replaceChildren();
 for(let [k,t,s,th,src,l] of hits.slice(page*24,page*24+24)){
 let a=create("article",m),p=create("a",a);p.href=src;p.target="_blank";
 let im=create("img",p);im.src=th;im.alt=t;im.loading="lazy";create("small",a,k);
 create("h3",a,t).title=t;create("p",a,s).title=s;
 if(l){let x=create("a",a,l.includes(".pdf")?"查看论文原页":"可编辑源文件");x.href=l;x.target="_blank"}
 }
 el("#prev").disabled=page===0;el("#next").disabled=(page+1)*24>=hits.length;
 el("#pos").textContent=(page+1)+" / "+Math.max(1,Math.ceil(hits.length/24));window.scrollTo(0,0)
}
el("#query").oninput=()=>{page=0;draw()};el("#prev").onclick=()=>{page--;draw()};el("#next").onclick=()=>{page++;draw()};draw()
</script></html>"""
if __name__ == "__main__":
    print(build())
