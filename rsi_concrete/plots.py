"""Plotting helpers (matplotlib only, no graphviz dependency)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

STATUS_STYLE = {
    "root": dict(fc="#eeeeee", ec="#666666", ls="-"),
    "ok": dict(fc="#dbeafe", ec="#1d4ed8", ls="-"),
    "best": dict(fc="#dcfce7", ec="#15803d", ls="-"),
    "failed": dict(fc="#fee2e2", ec="#b91c1c", ls="-"),
    "rejected": dict(fc="#f3f4f6", ec="#6b7280", ls="-"),
    "proposed": dict(fc="#ffffff", ec="#9ca3af", ls="--"),
}


def _layout(nodes):
    children = {}
    for n in nodes:
        children.setdefault(n.get("parent"), []).append(n["id"])
    roots = children.get(None, []) + children.get("", [])
    pos, depth = {}, {}
    counter = [0]

    def visit(nid, d):
        depth[nid] = d
        kids = children.get(nid, [])
        if not kids:
            pos[nid] = counter[0]
            counter[0] += 1
        else:
            for k in kids:
                visit(k, d + 1)
            pos[nid] = sum(pos[k] for k in kids) / len(kids)

    for r in roots:
        visit(r, 0)
    return pos, depth


def render_tree(nodes: list[dict], path: Path, title: str) -> None:
    """nodes: dicts with id, parent, label, status, and optional mae (None = unknown)."""
    pos, depth = _layout(nodes)
    by_id = {n["id"]: n for n in nodes}
    width = max(pos.values()) + 1
    maxd = max(depth.values()) + 1
    fig, ax = plt.subplots(figsize=(max(6, 2.6 * width), 1.25 * maxd + 1.0))
    for n in nodes:
        p = n.get("parent")
        if p in by_id:
            style = "--" if n["status"] == "proposed" else "-"
            ax.plot([pos[p], pos[n["id"]]], [-depth[p], -depth[n["id"]]], style, color="#9ca3af", zorder=1)
    for n in nodes:
        st = STATUS_STYLE.get(n["status"], STATUS_STYLE["ok"])
        if n["status"] == "root":
            score = "unscored"
        elif n.get("mae") is None:
            score = "FAILED" if n["status"] == "failed" else "unknown (no fit)"
        else:
            score = f"MAE {n['mae']:.2f} MPa"
        txt = f"{n['id']}: {n['label']}\n{score}"
        ax.text(
            pos[n["id"]], -depth[n["id"]], txt, ha="center", va="center", fontsize=9, zorder=2,
            bbox=dict(boxstyle="round,pad=0.45", fc=st["fc"], ec=st["ec"], ls=st["ls"], lw=1.6),
        )
    ax.set_xlim(-0.8, width - 0.2)
    ax.set_ylim(-maxd + 0.4, 0.6)
    ax.axis("off")
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140)
    plt.close(fig)


def bar_compare(labels, values, path, title, ylabel="Selection MAE (MPa)", colors=None, annotate=True):
    fig, ax = plt.subplots(figsize=(max(5, 1.2 * len(labels) + 2), 3.6))
    bars = ax.bar(labels, values, color=colors or "#3b82f6")
    if annotate:
        for b, v in zip(bars, values):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:.2f}", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=15, ha="right")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def line_plot(xs, series: dict, path, title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    for name, ys in series.items():
        ax.plot(xs, ys, marker="o", label=name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=11)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
