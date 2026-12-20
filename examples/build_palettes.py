"""Refresh the local preview with python build_catalog.py."""

import json
from pathlib import Path
from research_figures.palette import choose_palette, library

base = Path(__file__).parent
groups = [
    "总体框架",
    "概念背景",
    "风险与控制",
    "流程步骤",
    "机制归因",
    "检测评估",
    "方案对比",
    "分类比较",
]
data = {
    k: {
        tone: [choose_palette(k, n, tone=tone) for n in range(1, 9)]
        for tone in ("deep", "soft", "original")
    }
    for k in groups
}

page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>科研配色库</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1190px;padding:40px 4%;background:#f6f7fa;color:#273647;font:15px/1.65 system-ui}h1{font-size:34px;margin:0}h2{margin:28px 0 12px;font-size:21px}p{margin:5px 0 15px;color:#526078}section,article,details{background:white;padding:20px;border-radius:12px;border:1px solid #e0e5ec}select,button{font:inherit;color:inherit;background:white;border:1px solid #cbd6df;border-radius:6px;padding:7px 12px;cursor:pointer}label{margin-right:18px;display:inline-block;margin-bottom:8px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px}
b{font-size:17px}small{display:block;color:#576379;margin:3px 0 12px}a{color:#3f6382}button{font:13px monospace;padding:0;overflow:hidden;flex:1;min-width:78px}button:hover{border-color:#32475a}i{height:46px;display:block;margin-bottom:4px}.row{display:flex;gap:6px;flex-wrap:wrap;margin:9px 0}.zone{flex:1;min-width:96px;border-top:6px solid;padding:12px;text-align:center;border-radius:6px}.zone code{display:block;font-size:13px}summary{cursor:pointer;font-weight:600}details{margin:10px 0}#msg{position:fixed;bottom:25px;right:24px;background:#29333e;color:white;border-radius:8px;padding:10px}#msg:empty{display:none}nav{margin:14px 0}nav a{margin-right:18px}</style>
<h1>科研配色库</h1><p>按图的表达目的选择主色，再按信息分区调整。点击色块复制 HEX 色值。</p>
<nav><a href="#pick">自动选色</a><a href="#ab">配色方案</a><a href="#refs">扩展色卡</a></nav>
<section id="pick"><label>图的内容　<select id="type"></select></label><label>分区　<select id="num"></select></label><label>风格　<select id="tone"><option value="deep">分区加深</option><option value="soft">低饱和浅色</option><option value="original">原方案优先</option></select></label>
<p id="note"></p><div class="row" id="zones"></div><div class="row" id="colors"></div><small>上方为浅底及对应标题色，下方为强调色。正文默认使用深灰蓝。分区超过六个时建议配合标记或分面。</small></section>
<h2 id="ab">配色方案与调色版本</h2><main id="combos"></main>
<h2 id="refs">扩展色卡</h2><p>前六张为 JPEG 色块近似值，第七张采用 HEX 标注。</p><nav id="links"></nav><main id="cards"></main>
<div id="msg"></div>
<script>
const [data,lib]=DATA_HERE, $=id=>document.getElementById(id), add=(p,tag,s)=>{const e=document.createElement(tag);if(s)e.textContent=s;p.append(e);return e};
function swatches(el,colors){
 const r=add(el,'div');r.className='row';
 for(const c of colors){let b=add(r,'button');add(b,'i').style.background=c;b.append(c);b.onclick=async()=>{try{await navigator.clipboard.writeText(c);$('msg').textContent='已复制 '+c;setTimeout(()=>$('msg').textContent='',1600)}catch{prompt('复制色值',c)}}}
}
for(const name of Object.keys(data))add($('type'),'option',name);
for(let n=1;n<=8;n++)add($('num'),'option',String(n));$('num').value='3';
function update(){
 const plan=data[$('type').value][$('tone').value][Number($('num').value)-1];
 $('note').textContent='方案 '+plan.scheme+'　'+plan.warning;
 $('zones').replaceChildren();$('colors').replaceChildren();
 for(const z of plan.zones){let a=add($('zones'),'div');a.className='zone';a.style.background=z.fill;a.style.color=z.ink;a.style.borderColor=z.accent;add(a,'b','分区 '+z.label);add(a,'code',z.fill);add(a,'code',z.ink)}
 swatches($('colors'),plan.zones.map(z=>z.accent));$('colors').firstChild.style.width='100%'
}
document.querySelectorAll('select').forEach(e=>e.onchange=update);update();

for(const [k,v] of Object.entries(lib)){
 let a=add($('ABCDEFGH'.split('').includes(k)||['soft','deep'].includes(k)?'combos':'cards'),'article');
 add(a,'b',k+'　'+v.name);add(a,'small',v.source);swatches(a,v.colors);
 if(v.original_use)add(a,'small',v.original_use);
}
</script></html>"""
(base / "palettes.html").write_text(
    page.replace(
        "DATA_HERE",
        json.dumps([data, library()], ensure_ascii=False).replace("<", r"\u003c"),
    ),
    encoding="utf8",
)
