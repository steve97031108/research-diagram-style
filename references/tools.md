# 科研绘图工具库

源码在 [scripts/research_figures](../scripts/research_figures)。用 `python -m research_figures --help`。新环境可在 scripts 目录运行 `python -m pip install -e ".[papers,plots]"`。Python 3.10+，Pillow 用于预览与文字估算，PyMuPDF 用于 PDF 入库，Matplotlib 用于数据图。draw.io Desktop 另装，可设 DRAWIO_EXE。命令行导出使用本机桌面程序，不上传资料。

## 选参考图

通过 RESEARCH_GALLERY 指定其他图库根目录，或对 search、import 使用 --root。默认根目录见 SKILL.md。也可直接打开根目录的「浏览图库.html」。索引按原文关键词检索，多个词取交集，不自动翻译。候选拼图上的序号对应返回列表。索引中的原论文来源和许可需单独核对。

```powershell
python -m research_figures search "技术路线" --limit 6 --sheet refs.png
python -m research_figures search "本地论文 overview" --limit 4
python -m research_figures import ./papers
python -m research_figures.catalog
```

import 只导入指定文件或目录第一层 PDF，按 SHA-256 去重，保留副本、索引和候选图注所在整页，自动刷新浏览页。catalog 可单独重建默认浏览页。扫描版或图注格式特殊的论文需要人工核对。只在要求增加资料时导入。文件名或元数据不是核实过的引用。

## 生成示意图

```python
from research_figures import Figure, export, svg_check
f = Figure("测量流程", 540, 120, uid="measurement", sections=["参考","测量","输出"], font="Microsoft YaHei")
f.box("a", "参考值", 20, 25, 130, 70, zone="参考", source="实验记录 §2")
f.box("b", "测量值", 205, 25, 130, 70, zone="测量")
f.box("c", "残差", 390, 25, 130, 70, zone="输出")
f.edge("a", "b")
f.edge("b", "c")
f.save("measurement.drawio")
export("measurement.drawio", "measurement.png")
print(svg_check(export("measurement.drawio", "measurement.svg")))
```

节点坐标为左上角 x、y、宽、高，单位为画布单位。新建图默认纯文本，长句请用显式换行。可用 label 添加无边框标签，edge 的 points 传入中间折点。默认使用 [自动选色](palette.md)，也可选 violet、zones、mono 或自定义颜色字典。draw.io 文件及导出目标需用新路径。绘图引擎不自动推断科学逻辑或规划布局。

## 校验和修改现有合集

```powershell
python -m research_figures inspect book.drawio
python -m research_figures check book.drawio --font ./fonts/your-font.ttf
python -m research_figures edit book.drawio revised.drawio --id measurement --patch changes.json
python -m research_figures diff book.drawio revised.drawio
python -m research_figures split revised.drawio pages
python -m research_figures merge pages/001.drawio pages/002.drawio combined.drawio
python -m research_figures export revised.drawio page.svg --id measurement
python -m research_figures svg-check page.svg
python -m research_figures svg-clean page.svg page-copy.svg
```

changes.json 示例，changes 按 mxCell ID 局部修改，colors 替换当前页明确指定的样式色。精确修改前从 drawio.model(book.page(uid)) 提取 mxCell。HTML 内联色、主题继承、嵌入图像及复杂对象须另行核查。指定 text 会替换该单元格的富文本。整套换色可在 Python 中遍历 book.ids 调用 book.edit(uid, colors=...)，最后另存并 diff。

```json
{"changes":{"b":{"text":"实测值","geometry":{"y":25},"style":{"fontStyle":"1"}}},"colors":{"#23695E":"#275E54"}}
```

inspect 返回页面名、ID、节点和连线数量及模型摘要。diff 对比页序、名称和模型，不比较渲染像素。无 ID 的旧页先用 Book(path).save(new_path) 固化 ID。合并拒绝重复页面 ID。拆分页不会自动修复跨页链接。check 对顶层文本框估算越界、冲突和文字溢出，检查缺失引用，旋转、组合及刻意叠放均可能造成误报或漏报。必须看真实预览。

SVG 清理只删除已识别的 draw.io 英文帮助提示。对含 foreignObject 的旧图仍要在目标软件中验证，若出现字形丢失，回到副本改为原生文本或另导高清 PNG。导出支持单页 PNG、SVG、PDF。合集按页面 ID 逐个导出。

## 数据图

使用真实数据和自己的统计代码，保留输入、单位和指标定义。plot_style 局部应用 Matplotlib 样式，退出后恢复。save_plot 不自动裁边，使用 constrained 布局并检查目标尺寸。

```python
from research_figures import plot_style, save_plot
import matplotlib.pyplot as plt
with plot_style(font="Microsoft YaHei"):
    fig, ax = plt.subplots(figsize=(3.5, 2.5), layout="constrained")
    ax.plot(time_s, signal_mv, marker="o")
    ax.set(xlabel="时间 (s)", ylabel="信号 (mV)")
    save_plot(fig, "output/signal", dpi=400)
    plt.close(fig)
```

测试命令为 `python -m unittest discover -s tests`，在 scripts 目录执行。
