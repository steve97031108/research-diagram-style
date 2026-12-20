import unittest

from research_figures import Figure, choose_palette, plot_style
from research_figures.palette import contrast, library, lum


class PaletteTests(unittest.TestCase):
    def test_roles(self):
        for title, scheme in zip(
            "总体框架 背景 风险 流程 机制 检测 方案比较 折线".split(), "ABCDEFGH"
        ):
            self.assertEqual(choose_palette(title)["scheme"], scheme)
        for roles in (["风险", "防控"], ["防控", "风险"]):
            plan = choose_palette("风险", roles)
            self.assertEqual(plan["zones"][roles.index("风险")]["accent"], "#B4857F")
        self.assertEqual(
            choose_palette("总览", 3, tone="original")["zones"][2]["accent"], "#63C6A1"
        )

    def test_two_zone_original(self):
        z = choose_palette("风险与控制", 2, tone="original")["zones"]
        self.assertEqual(z[1]["accent"], "#DA6D6D")
        self.assertEqual(choose_palette("分析", ["威胁", "控制"])["scheme"], "C")

    def test_colors(self):
        for k in library():
            for n in range(1, 9):
                for tone in ("soft", "deep", "original"):
                    zones = choose_palette("", n, scheme=k, tone=tone)["zones"]
                    self.assertEqual(len(zones), n)
                    for z in zones:
                        self.assertGreaterEqual(contrast(z["ink"], z["fill"]), 4.5)
                        self.assertGreaterEqual(
                            contrast(z["on_accent"], z["accent"]), 4.5
                        )
        values = [
            lum(z["accent"]) for z in choose_palette("", 8, scale="sequential")["zones"]
        ]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_application(self):
        f = Figure("总体框架", 300, 100, sections=["阶段一", "阶段二"])
        f.box("a", "A", 0, 0, 60, 30, zone="阶段二")
        self.assertIn(
            "fillColor=" + f.plan["zones"][1]["fill"], f.root[-1].get("style")
        )
        with plot_style(content="折线", sections=4):
            import matplotlib as mpl

            self.assertEqual(len(mpl.rcParams["axes.prop_cycle"]), 4)
