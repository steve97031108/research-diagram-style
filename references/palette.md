# 按内容与分区选色

[离线配色预览](../examples/palettes.html) 可在浏览器中打开。默认使用包内 palettes.json，可在 RESEARCH_GALLERY 指定目录的 科研配色库/palettes.json 中提供兼容配置。

## 选色顺序

1. 先识别图中颜色表示什么。用户指定配色、投稿要求、领域惯例、已有图中的语义映射优先。只参考构图时不要抄取色彩。修改已有图时保护手改与未指定页面。
2. 按**不同语义角色**统计分区。一个模块有十个节点仍可只用一种主色。相同角色跨图保持同色。重复测量或同组数据不能因换面板改变颜色。给分区起稳定名称，传入 choose_palette。工具按输入文字匹配，先读取正文和图中关系，再提供明确的图型词。混合主题以主任务为准，可手动指定 scheme。
3. 采用深浅适中的低饱和分区色 deep。标题、边线、箭头、填充、正文和注释分别选色。深色小面积强调，浅色用于分区背景，减少大片同色铺底。需要更柔和时用 soft。明确要求还原原色卡时选 original。不得将调和后的颜色称为原色。
4. 连续量用有序色阶。有自然零点或基线的正负偏差才用发散色阶，设置中心和图例。类别曲线用足够深的线色并加符号或线型。超过六类时检查颜色是否过近，优先分面或直接标注。避免只靠红绿区分。
5. 渲染后检查正文和底色对比，普通文字优先达到 4.5:1。实际检查灰度、缩放和跨图一致性。不合适时调深文字、分离近色或换方案。系列图保存最终角色到色值的映射，后续复用。

| 组合 | 通用用途 | 分区加深版的主色顺序 |
|---|---|---|
| A | 总览、架构、甘特图 | 蓝、紫、绿，暖色强调成果 |
| B | 概念、环境、定义 | 蓝、青、暖杏 |
| C | 风险、控制边界 | 蓝色控制，珊瑚色风险，按角色定位 |
| D | 流程、工具调用 | 蓝、青、暖色输出 |
| E | 机制、归因、分层 | 紫、蓝、灰粉 |
| F | 检测、评测、验证 | 绿、青、浅金 |
| G | 对照、比较 | 蓝、绿、暖杏、紫 |
| H | 分类数据与曲线 | 蓝、暖杏、绿、紫 |

两组优先保持对比。三组总览常用蓝紫绿，四组可追加暖色。五至八组按内容增加颜色，需要原色可指定 5a、6a、6b、7a、8a 或 8b。配色库其他编号有 card1 至 card6、2a、2b、3a、3b、4a、deep、soft。色卡 1–6 为 JPEG 采样，图 7 采用 HEX 标签。A–H 的历史原值单独保留，deep 和 soft 沿用两次调色记录，按通用语义重新组合。指定原卡且分区超出时会补色，要求严格限色时请减少角色或复用同色并增加标记。

## 调用

```powershell
python -m research_figures palette "风险与控制" --sections "风险,控制"
python -m research_figures palette "总体框架" --sections 3 --scheme A --tone original
python -m research_figures palette "偏差" --sections 7 --scale diverging
```

```python
from research_figures import choose_palette, Figure, plot_style
roles = ["客户端", "服务端", "数据源"]
f = Figure("工具调用", 760, 160, sections=roles, font="Microsoft YaHei")
for i, role in enumerate(roles):
    f.box(str(i+2), role, 20+250*i, 40, 205, 70, zone=role)
f.save("tools.drawio")
plan = choose_palette("分组比较", ["对照", "实验"])
# 每组的 accent 用于小面积强调，on_accent 用于其上的文字。
# fill 搭配 ink，stroke 用在白底边线。plan["ink"] 为统一正文色。
with plot_style(content="分类比较", sections=3):
    pass  # 在此绘制三组数据
```

新增图默认 theme="auto"，需要传入 sections 和各节点 zone。省略 zone 时沿用首区，不能靠节点顺序猜测所属分区。热图请将 choose_palette(..., scale="sequential" 或 "diverging") 的 accent 列表显式传给 Matplotlib 色图。更新色库文件后重启 Python 进程，并运行 examples/build_palettes.py 刷新浏览页。
