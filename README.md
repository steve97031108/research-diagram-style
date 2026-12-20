# Research Diagram Style · 科研绘图 Skill

从论文段落、实验数据或草图出发，规划图的结构、选择配色，并生成可编辑的科研插图。可作为 Codex Skill 使用，也可单独调用 Python 工具库。

![由示例脚本生成的三阶段研究流程](examples/workflow.png)

[可编辑示例](examples/workflow.drawio) · [生成脚本](examples/workflow.py) · [配色规则](references/palette.md) · [命令与 API](references/tools.md)

## 快速开始

将仓库解压或克隆到本地。作为 Skill 使用时，将整个目录放到 `~/.codex/skills/research-diagram-style/`，确保目录下直接包含 `SKILL.md`。已有同名定制版时先备份。重新打开会话后可这样调用：

> $research-diagram-style 根据下列实验步骤画一张方法流程图。并行实验使用不同分区，统一输入与输出的颜色，保留可编辑节点并导出 PNG。

**使用 Python 工具**需要 Python 3.10 或更高版本。在仓库根目录执行以下命令，建议使用独立虚拟环境。

```bash
python -m pip install "./scripts[plots,papers]"
python -m research_figures palette "总体研究框架" --sections 3
python examples/workflow.py
python -m research_figures inspect output/workflow.drawio
```

示例生成 `output/workflow.drawio`，可直接在 draw.io 中编辑。再次运行时用 `--out output2` 指定新目录。只需示意图和配色功能时可以安装 `python -m pip install ./scripts`。仅使用文本规划与审图规则时无需安装 Python 包。

## 按任务选工具

| 任务 | 入口 | 说明 |
|---|---|---|
| 规划论文配图 | [SKILL.md](SKILL.md) | 明确论点、正文位置、数据来源和读图顺序 |
| 选择配色 | [离线色卡](examples/palettes.html) | 下载后用浏览器打开，切换图型、分区及色调。内置 27 套组合 |
| 编辑图件 | [draw.io 工具](references/tools.md) | 按页面 ID 局部修改、合并、拆分、比对和检查 |
| 绘制统计图 | [图型与验收](references/design.md) | 使用 Matplotlib 样式，核对数据、单位及误差定义 |
| 构建参考库 | `import`、`search` | 可选。在本机索引自备 PDF，按图注检索整页预览 |

### 导出 PNG、SVG、PDF

安装 draw.io Desktop，将可执行文件加入 PATH 或将环境变量 `DRAWIO_EXE` 指向程序文件。之后运行：

```bash
python -m research_figures export output/workflow.drawio output/workflow.png
python -m research_figures export output/workflow.drawio output/workflow.svg
python -m research_figures svg-check output/workflow.svg
```

PNG 预览来自同一份可编辑源文件。文字溢出、重叠和 SVG 提示检查属于辅助判断，需检查实际渲染结果。中文示例请换成本机已安装的中文字体。

### 使用自己的论文库

```bash
python -m research_figures import ./papers
python -m research_figures search "overview" --limit 6 --sheet candidates.png
```

默认数据目录为 `~/.research-figures/gallery`，可用 `RESEARCH_GALLERY` 修改。导入会复制 PDF，写入来源路径、图注索引、整页预览和本地浏览页。建议将图库放在仓库之外。扫描件和特殊图注可能漏检。仓库不含论文、第三方原图、私人项目文件或模型密钥。复用原图时请核对来源、许可与署名要求。

## 开发与测试

```bash
python -m pip install -e "./scripts[plots,papers]"
python -m unittest discover -s scripts/tests
python examples/build_palettes.py
```

生成器根据当前配色配置刷新离线页。发布前请确保未设置指向私有色库的环境变量。自动测试覆盖配色、压缩页面读写、合并拆分和 SVG 提示处理。桌面端导出需另行验证。

[MIT 许可证](LICENSE) · [配色来源与依赖说明](NOTICES.md)
