"""Create a small, editable research workflow. Rendering is optional."""

import argparse
from pathlib import Path

from research_figures import Figure, export


def build(folder, render=False):
    path = Path(folder) / "workflow.drawio"
    steps = [
        ("Data preparation", "Clean observations", "Check missing values"),
        ("Model fitting", "Train on the training set", "Tune on validation data"),
        ("Evaluation", "Test on held-out data", "Report uncertainty"),
    ]
    figure = Figure(
        "Research workflow",
        1050,
        275,
        uid="workflow",
        sections=[s[0] for s in steps],
        scheme="A",
    )
    for i, (name, action, check) in enumerate(steps):
        x = 20 + i * 350
        zone = figure.plan["zones"][i]
        figure.box(f"panel{i}", "", x, 15, 310, 225, zone=name, radius=15)
        figure.box(
            f"num{i}",
            f"0{i + 1}",
            x + 133,
            33,
            44,
            44,
            shape="ellipse",
            fill=zone["ink"],
            stroke="none",
            color="white",
            font=17,
            bold=True,
        )
        figure.label(
            f"stage{i}", name, x + 5, 86, 300, 35, font=24, bold=True, color=zone["ink"]
        )
        figure.label(f"body{i}", action + "\n" + check, x + 5, 131, 300, 72, font=19)
        if i:
            figure.edge(f"panel{i - 1}", f"panel{i}")
    figure.save(path)
    if render:
        export(path, path.with_suffix(".png"))
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="output")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    print(build(args.out, args.render))
