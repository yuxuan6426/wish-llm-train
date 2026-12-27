"""Generate 4 independent PRL-style pure-vector SVG single-panel figures directly from real run JSONs.

Typography contract:
- CJK characters & CJK punctuation: SimSun (宋体)
- Western letters, digits, mathematical minus (−), multiplication (×), units: Times New Roman
Visual contract:
- Pure white canvas (#FFFFFF), 4-sided closed pure-black axes (#000000), inward ticks
- Whisper-light major grid (#E2E6EA), PRL colorblind-safe blue/red/navy/orange palette
- Pure vector only (no <image>, no <script>, no <feDropShadow>, explicit viewBox)
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results" / "figures_svg"

# PRL palette matching matlab-prl-figure-kit
BG = "#FFFFFF"
BLACK = "#000000"
NAVY = "#1F4E79"
BLUE = "#0072B2"
RED = "#D62728"
ORANGE = "#E69F00"
BASE_BAR = "#B1C1D0"
GRID = "#E2E6EA"

FONT_CJK = "'SimSun', 'Songti SC', 'NSimSun', serif"
FONT_LAT = "'Times New Roman', Times, serif"

CJK_RUN = re.compile(r"([\u3000-\u303F\u4E00-\u9FFF\uFF00-\uFFEF]+)")


def fmt_tspans(text: str) -> str:
    """Wrap CJK runs in SimSun and Western/digits/symbols in Times New Roman."""
    parts = CJK_RUN.split(text)
    out = []
    for p in parts:
        if not p:
            continue
        esc = html.escape(p)
        if CJK_RUN.fullmatch(p):
            out.append(f'<tspan font-family="{FONT_CJK}">{esc}</tspan>')
        else:
            out.append(f'<tspan font-family="{FONT_LAT}">{esc}</tspan>')
    return "".join(out)


def svg_text(
    x: float,
    y: float,
    text: str,
    size: float = 13.0,
    anchor: str = "middle",
    fill: str = BLACK,
    baseline: str = "central",
    rotate: float | None = None,
) -> str:
    tf = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" fill="{fill}" '
        f'text-anchor="{anchor}" dominant-baseline="{baseline}"{tf}>{fmt_tspans(text)}</text>'
    )


def svg_wrap(w: int, h: int, title_label: str, body: list[str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{html.escape(title_label)}">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{BG}"/>\n'
        + "\n".join("  " + line for line in body)
        + "\n</svg>\n"
    )


def map_x(val: float, xmin: float, xmax: float, px0: float, px1: float) -> float:
    return px0 + (val - xmin) / (xmax - xmin) * (px1 - px0)


def map_y(val: float, ymin: float, ymax: float, py0: float, py1: float) -> float:
    return py1 - (val - ymin) / (ymax - ymin) * (py1 - py0)


def draw_frame_and_ticks(
    px0: float,
    py0: float,
    px1: float,
    py1: float,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
    xticks: list[tuple[float, str]],
    yticks: list[tuple[float, str]],
    x_grid: bool = True,
    y_grid: bool = True,
) -> list[str]:
    els: list[str] = []
    # Major grids (behind curves)
    if x_grid:
        for xv, _ in xticks:
            gx = map_x(xv, xmin, xmax, px0, px1)
            if px0 + 1 < gx < px1 - 1:
                els.append(f'<line x1="{gx:.1f}" y1="{py0:.1f}" x2="{gx:.1f}" y2="{py1:.1f}" stroke="{GRID}" stroke-width="0.9"/>')
    if y_grid:
        for yv, _ in yticks:
            gy = map_y(yv, ymin, ymax, py0, py1)
            if py0 + 1 < gy < py1 - 1:
                els.append(f'<line x1="{px0:.1f}" y1="{gy:.1f}" x2="{px1:.1f}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="0.9"/>')
    # 4-sided closed pure-black box
    els.append(
        f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{px1 - px0:.1f}" height="{py1 - py0:.1f}" '
        f'fill="none" stroke="{BLACK}" stroke-width="1.4"/>'
    )
    # Inward ticks on all 4 sides
    tk = 6.0
    for xv, lbl in xticks:
        gx = map_x(xv, xmin, xmax, px0, px1)
        els.append(f'<line x1="{gx:.1f}" y1="{py1:.1f}" x2="{gx:.1f}" y2="{py1 - tk:.1f}" stroke="{BLACK}" stroke-width="1.1"/>')
        els.append(f'<line x1="{gx:.1f}" y1="{py0:.1f}" x2="{gx:.1f}" y2="{py0 + tk:.1f}" stroke="{BLACK}" stroke-width="1.1"/>')
        els.append(svg_text(gx, py1 + 19, lbl, size=13.0, anchor="middle"))
    for yv, lbl in yticks:
        gy = map_y(yv, ymin, ymax, py0, py1)
        els.append(f'<line x1="{px0:.1f}" y1="{gy:.1f}" x2="{px0 + tk:.1f}" y2="{gy:.1f}" stroke="{BLACK}" stroke-width="1.1"/>')
        els.append(f'<line x1="{px1:.1f}" y1="{gy:.1f}" x2="{px1 - tk:.1f}" y2="{gy:.1f}" stroke="{BLACK}" stroke-width="1.1"/>')
        els.append(svg_text(px0 - 10, gy, lbl, size=13.0, anchor="end"))
    return els


def draw_marker(cx: float, cy: float, kind: str, color: str, r: float = 4.2) -> str:
    if kind == "circle":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{BG}" stroke="{color}" stroke-width="1.7"/>'
    if kind == "square":
        return f'<rect x="{cx - r:.1f}" y="{cy - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{BG}" stroke="{color}" stroke-width="1.7"/>'
    if kind == "triangle":
        pts = f"{cx:.1f},{cy - r * 1.15:.1f} {cx - r * 1.1:.1f},{cy + r:.1f} {cx + r * 1.1:.1f},{cy + r:.1f}"
        return f'<polygon points="{pts}" fill="{BG}" stroke="{color}" stroke-width="1.7"/>'
    # diamond
    pts = f"{cx:.1f},{cy - r * 1.15:.1f} {cx + r * 1.15:.1f},{cy:.1f} {cx:.1f},{cy + r * 1.15:.1f} {cx - r * 1.15:.1f},{cy:.1f}"
    return f'<polygon points="{pts}" fill="{BG}" stroke="{color}" stroke-width="1.7"/>'


def draw_callout(x_t: float, y_t: float, x_b: float, y_b: float, box_w: float, box_h: float, text: str) -> list[str]:
    bx = x_b - box_w / 2
    by = y_b - box_h / 2
    # Anchor line to nearest side edge of box
    lx = bx + box_w if x_t > x_b else bx
    return [
        f'<line x1="{x_t:.1f}" y1="{y_t:.1f}" x2="{lx:.1f}" y2="{y_b:.1f}" stroke="{BLACK}" stroke-width="0.95"/>',
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" fill="{BG}" stroke="{BLACK}" stroke-width="0.9"/>',
        svg_text(x_b, y_b, text, size=11.5, anchor="middle"),
    ]


def build_fig1_inkstone(ink_sh: list[dict], ink_rz: list[dict]) -> str:
    w, h = 680, 480
    px0, py0, px1, py1 = 84.0, 56.0, 648.0, 408.0
    xmin, xmax, ymin, ymax = -6.0, 256.0, 3.1, 6.65
    xticks = [(v, str(v)) for v in range(0, 241, 48)]
    yticks = [(v / 10, f"{v / 10:.1f}") for v in range(35, 66, 5)]

    els = [
        svg_text((px0 + px1) / 2, 26, "书生·端砚 CPU-4C-16G：135K 中文 MiniGPT 从零预训练曲线", size=15.0),
        *draw_frame_and_ticks(px0, py0, px1, py1, xmin, xmax, ymin, ymax, xticks, yticks),
    ]

    def poly(rows: list[dict], field: str, color: str, dash: str = "", lw: float = 2.0, marker: str | None = None):
        pts = [(map_x(r["step"], xmin, xmax, px0, px1), map_y(r[field], ymin, ymax, py0, py1)) for r in rows]
        pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        els.append(f'<polyline points="{pstr}" fill="none" stroke="{color}" stroke-width="{lw:.1f}"{ds}/>')
        if marker:
            for x, y in pts:
                els.append(draw_marker(x, y, marker, color, r=3.8))

    poly(ink_sh, "train_loss", RED, dash="5,4", lw=1.3)
    poly(ink_rz, "train_loss", BLUE, dash="5,4", lw=1.3)
    poly(ink_sh, "val_loss", RED, lw=2.2, marker="circle")
    poly(ink_rz, "val_loss", BLUE, lw=2.2, marker="square")

    # Callouts placed strictly in clear white space
    sh_end_x = map_x(240, xmin, xmax, px0, px1)
    sh_end_y = map_y(ink_sh[-1]["val_loss"], ymin, ymax, py0, py1)
    rz_end_x = map_x(240, xmin, xmax, px0, px1)
    rz_end_y = map_y(ink_rz[-1]["val_loss"], ymin, ymax, py0, py1)
    els.extend(draw_callout(sh_end_x, sh_end_y, 445, 384, 198, 22, "世说新语终态 3.48 (PPL 32.5)"))
    els.extend(draw_callout(rz_end_x, rz_end_y, 455, 312, 198, 22, "弱智吧终态 4.42 (PPL 83.0)"))

    # Legend (top-right clear area)
    lx, ly, lw_box, lh_box = 418.0, 68.0, 218.0, 102.0
    els.append(f'<rect x="{lx}" y="{ly}" width="{lw_box}" height="{lh_box}" fill="{BG}" stroke="{BLACK}" stroke-width="0.9"/>')
    legend_rows = [
        (RED, "", "circle", "《世说新语》验证集 (Val)"),
        (RED, "5,4", None, "《世说新语》训练集 (Train)"),
        (BLUE, "", "square", "Better-Ruozhiba 验证集 (Val)"),
        (BLUE, "5,4", None, "Better-Ruozhiba 训练集 (Train)"),
    ]
    for idx, (col, dash, mk, lbl) in enumerate(legend_rows):
        ry = ly + 16 + idx * 23
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        els.append(f'<line x1="{lx + 10}" y1="{ry}" x2="{lx + 36}" y2="{ry}" stroke="{col}" stroke-width="{2.0 if not dash else 1.3}"{ds}/>')
        if mk:
            els.append(draw_marker(lx + 23, ry, mk, col, r=3.5))
        els.append(svg_text(lx + 44, ry, lbl, size=11.5, anchor="start"))

    # Axis labels
    els.append(svg_text((px0 + px1) / 2, 456, "训练步数 (Step)", size=14.0))
    els.append(svg_text(24, (py0 + py1) / 2, "交叉熵损失 (Cross-Entropy Loss)", size=14.0, rotate=-90))
    return svg_wrap(w, h, "书生端砚 135K 中文 MiniGPT 从零预训练损失曲线", els)

def build_fig2_moark_loss(runs: dict[str, dict]) -> str:
    w, h = 680, 480
    px0, py0, px1, py1 = 84.0, 56.0, 648.0, 408.0
    xmin, xmax, ymin, ymax = -0.12, 3.15, 1.32, 3.05
    xticks = [(v / 2, f"{v / 2:.1f}") for v in range(0, 7)]
    yticks = [(v / 10, f"{v / 10:.1f}") for v in range(14, 31, 2)]

    els = [
        svg_text((px0 + px1) / 2, 26, "模力方舟沐曦 C550：4 台独立容器 LoRA 验证损失曲线", size=15.0),
        *draw_frame_and_ticks(px0, py0, px1, py1, xmin, xmax, ymin, ymax, xticks, yticks),
    ]

    series = [
        ("05", ORANGE, "6,4", "triangle", "Qwen2.5-0.5B × 《世说新语》"),
        ("07", RED, "", "circle", "Qwen2.5-1.5B × 《世说新语》"),
        ("06", NAVY, "6,4", "diamond", "Qwen2.5-0.5B × Better-Ruozhiba"),
        ("08", BLUE, "", "square", "Qwen2.5-1.5B × Better-Ruozhiba"),
    ]
    pts_map: dict[str, list[tuple[float, float, float, float]]] = {}
    for key, col, dash, mk, _ in series:
        curve = [p for p in runs[key]["loss_curve"] if "val_loss" in p]
        pts = [(p["epoch"], p["val_loss"], map_x(p["epoch"], xmin, xmax, px0, px1), map_y(p["val_loss"], ymin, ymax, py0, py1)) for p in curve]
        pts_map[key] = pts
        pstr = " ".join(f"{x:.1f},{y:.1f}" for _, _, x, y in pts)
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        els.append(f'<polyline points="{pstr}" fill="none" stroke="{col}" stroke-width="{2.2 if not dash else 1.8}"{ds}/>')
        for _, _, x, y in pts:
            els.append(draw_marker(x, y, mk, col, r=4.0))

    # Highlight optimal generalization checkpoints for 1.5B
    best07 = min(pts_map["07"], key=lambda t: t[1])
    best08 = min(pts_map["08"], key=lambda t: t[1])
    els.append(f'<circle cx="{best07[2]:.1f}" cy="{best07[3]:.1f}" r="8.2" fill="none" stroke="{RED}" stroke-width="1.4"/>')
    els.append(f'<rect x="{best08[2] - 7.5:.1f}" y="{best08[3] - 7.5:.1f}" width="15.0" height="15.0" fill="none" stroke="{BLUE}" stroke-width="1.4"/>')

    els.extend(draw_callout(best07[2], best07[3], 390, 340.5, 160, 20, "1.5B 世说新语最优点 1.724"))
    els.extend(draw_callout(best08[2], best08[3], 548, 384, 162, 21, "1.5B 弱智吧最优点 1.486"))

    # Legend (top-right clear area)
    lx, ly, lw_box, lh_box = 408.0, 68.0, 228.0, 102.0
    els.append(f'<rect x="{lx}" y="{ly}" width="{lw_box}" height="{lh_box}" fill="{BG}" stroke="{BLACK}" stroke-width="0.9"/>')
    for idx, (_, col, dash, mk, lbl) in enumerate(series):
        ry = ly + 16 + idx * 23
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        els.append(f'<line x1="{lx + 10}" y1="{ry}" x2="{lx + 36}" y2="{ry}" stroke="{col}" stroke-width="{2.0 if not dash else 1.7}"{ds}/>')
        els.append(draw_marker(lx + 23, ry, mk, col, r=3.5))
        els.append(svg_text(lx + 44, ry, lbl, size=11.2, anchor="start"))

    els.append(svg_text((px0 + px1) / 2, 456, "训练轮次 (Epoch)", size=14.0))
    els.append(svg_text(24, (py0 + py1) / 2, "回复段验证损失 (Assistant-Only Val Loss)", size=14.0, rotate=-90))
    return svg_wrap(w, h, "书生端砚 135K 中文 MiniGPT 从零预训练损失曲线", els)

def build_fig3_ppl(runs: dict[str, dict]) -> str:
    w, h = 680, 480
    px0, py0, px1, py1 = 84.0, 56.0, 648.0, 408.0
    xmin, xmax, ymin, ymax = 0.45, 4.55, 0.0, 20.5
    labels = ["0.5B 世说新语", "0.5B 弱智吧", "1.5B 世说新语", "1.5B 弱智吧"]
    xticks = [(i + 1, lbl) for i, lbl in enumerate(labels)]
    yticks = [(float(v), str(v)) for v in range(0, 21, 4)]

    els = [
        svg_text((px0 + px1) / 2, 26, "2×2 独立 LoRA 微调前后验证集困惑度 (PPL) 对比", size=15.0),
        *draw_frame_and_ticks(px0, py0, px1, py1, xmin, xmax, ymin, ymax, xticks, yticks, x_grid=False, y_grid=True),
    ]

    keys = ["05", "06", "07", "08"]
    bar_w_data = 0.34
    for idx, k in enumerate(keys, 1):
        m = runs[k]
        bv, av, pct = m["before_val_ppl"], m["after_val_ppl"], m["val_ppl_reduction_pct"]
        bx0 = map_x(idx - bar_w_data, xmin, xmax, px0, px1)
        bx1 = map_x(idx, xmin, xmax, px0, px1) - 2
        ax0 = map_x(idx, xmin, xmax, px0, px1) + 2
        ax1 = map_x(idx + bar_w_data, xmin, xmax, px0, px1)
        by = map_y(bv, ymin, ymax, py0, py1)
        ay = map_y(av, ymin, ymax, py0, py1)

        els.append(f'<rect x="{bx0:.1f}" y="{by:.1f}" width="{bx1 - bx0:.1f}" height="{py1 - by:.1f}" fill="{BASE_BAR}" stroke="{BLACK}" stroke-width="1.0"/>')
        els.append(f'<rect x="{ax0:.1f}" y="{ay:.1f}" width="{ax1 - ax0:.1f}" height="{py1 - ay:.1f}" fill="{RED}" stroke="{BLACK}" stroke-width="1.0"/>')

        els.append(svg_text((bx0 + bx1) / 2, by - 10, f"{bv:.2f}", size=11.8, fill=BLACK))
        els.append(svg_text((ax0 + ax1) / 2, ay - 10, f"{av:.2f}", size=11.8, fill=RED))
        top_y = min(by, ay) - 28
        els.append(svg_text(map_x(idx, xmin, xmax, px0, px1), top_y, f"(−{pct:.1f}%)", size=11.2, fill=NAVY))

    # Legend (top-right clear space)
    lx, ly, lw_box, lh_box = 480.0, 66.0, 158.0, 54.0
    els.append(f'<rect x="{lx}" y="{ly}" width="{lw_box}" height="{lh_box}" fill="{BG}" stroke="{BLACK}" stroke-width="0.9"/>')
    els.append(f'<rect x="{lx + 10}" y="{ly + 11}" width="16" height="11" fill="{BASE_BAR}" stroke="{BLACK}" stroke-width="0.9"/>')
    els.append(svg_text(lx + 34, ly + 17, "微调前原底座 (Base)", size=11.5, anchor="start"))
    els.append(f'<rect x="{lx + 10}" y="{ly + 34}" width="16" height="11" fill="{RED}" stroke="{BLACK}" stroke-width="0.9"/>')
    els.append(svg_text(lx + 34, ly + 40, "微调后适配器 (LoRA)", size=11.5, anchor="start"))

    els.append(svg_text(24, (py0 + py1) / 2, "验证集困惑度 PPL（越低越好）", size=14.0, rotate=-90))
    return svg_wrap(w, h, "书生端砚 135K 中文 MiniGPT 从零预训练损失曲线", els)

def build_fig4_f1(runs: dict[str, dict]) -> str:
    w, h = 680, 480
    px0, py0, px1, py1 = 84.0, 56.0, 648.0, 408.0
    xmin, xmax, ymin, ymax = 0.45, 4.55, 0.0, 82.0
    labels = ["0.5B 世说新语", "0.5B 弱智吧", "1.5B 世说新语", "1.5B 弱智吧"]
    xticks = [(i + 1, lbl) for i, lbl in enumerate(labels)]
    yticks = [(float(v), str(v)) for v in range(0, 76, 15)]

    els = [
        svg_text((px0 + px1) / 2, 26, "2×2 独立 LoRA 微调前后 15 题盲测字级 F1 对比", size=15.0),
        *draw_frame_and_ticks(px0, py0, px1, py1, xmin, xmax, ymin, ymax, xticks, yticks, x_grid=False, y_grid=True),
    ]

    keys = ["05", "06", "07", "08"]
    bar_w_data = 0.34
    for idx, k in enumerate(keys, 1):
        m = runs[k]
        bv = m["before_test_char_f1"] * 100.0
        av = m["after_test_char_f1"] * 100.0
        gain = av - bv
        bx0 = map_x(idx - bar_w_data, xmin, xmax, px0, px1)
        bx1 = map_x(idx, xmin, xmax, px0, px1) - 2
        ax0 = map_x(idx, xmin, xmax, px0, px1) + 2
        ax1 = map_x(idx + bar_w_data, xmin, xmax, px0, px1)
        by = map_y(bv, ymin, ymax, py0, py1)
        ay = map_y(av, ymin, ymax, py0, py1)

        els.append(f'<rect x="{bx0:.1f}" y="{by:.1f}" width="{bx1 - bx0:.1f}" height="{py1 - by:.1f}" fill="{BASE_BAR}" stroke="{BLACK}" stroke-width="1.0"/>')
        els.append(f'<rect x="{ax0:.1f}" y="{ay:.1f}" width="{ax1 - ax0:.1f}" height="{py1 - ay:.1f}" fill="{BLUE}" stroke="{BLACK}" stroke-width="1.0"/>')

        els.append(svg_text((bx0 + bx1) / 2, by - 10, f"{bv:.1f}%", size=11.8, fill=BLACK))
        els.append(svg_text((ax0 + ax1) / 2, ay - 10, f"{av:.1f}%", size=11.8, fill=BLUE))
        top_y = min(by, ay) - 28
        els.append(svg_text(map_x(idx, xmin, xmax, px0, px1), top_y, f"(+{gain:.1f} pp)", size=11.2, fill=NAVY))

    # Legend (top-right clear space above 1.5B Ruozhiba which peaks at 41.5%)
    lx, ly, lw_box, lh_box = 480.0, 66.0, 158.0, 54.0
    els.append(f'<rect x="{lx}" y="{ly}" width="{lw_box}" height="{lh_box}" fill="{BG}" stroke="{BLACK}" stroke-width="0.9"/>')
    els.append(f'<rect x="{lx + 10}" y="{ly + 11}" width="16" height="11" fill="{BASE_BAR}" stroke="{BLACK}" stroke-width="0.9"/>')
    els.append(svg_text(lx + 34, ly + 17, "微调前原底座 (Base)", size=11.5, anchor="start"))
    els.append(f'<rect x="{lx + 10}" y="{ly + 34}" width="16" height="11" fill="{BLUE}" stroke="{BLACK}" stroke-width="0.9"/>')
    els.append(svg_text(lx + 34, ly + 40, "微调后适配器 (LoRA)", size=11.5, anchor="start"))

    els.append(svg_text(24, (py0 + py1) / 2, "15 题盲测字级 F1（%，越高越贴近参考）", size=14.0, rotate=-90))
    return svg_wrap(w, h, "书生端砚 135K 中文 MiniGPT 从零预训练损失曲线", els)

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ink_sh = json.loads((ROOT / "runs/03-ink-shishuo/cloud_files/wish-shishu-1227132347/loss_curve.json").read_text(encoding="utf-8"))
    ink_rz = json.loads((ROOT / "runs/04-ink-ruozhiba/cloud_files/wish-ruozhi-1227132351/loss_curve.json").read_text(encoding="utf-8"))
    runs = {
        "05": json.loads((ROOT / "runs/05-moark-qwen05b-shishuo/metrics.json").read_text(encoding="utf-8")),
        "06": json.loads((ROOT / "runs/06-moark-qwen05b-ruozhiba/metrics.json").read_text(encoding="utf-8")),
        "07": json.loads((ROOT / "runs/07-moark-qwen15b-shishuo/metrics.json").read_text(encoding="utf-8")),
        "08": json.loads((ROOT / "runs/08-moark-qwen15b-ruozhiba/metrics.json").read_text(encoding="utf-8")),
    }
    outputs = {
        "fig1-inkstone-pretrain-loss.svg": build_fig1_inkstone(ink_sh, ink_rz),
        "fig2-moark-lora-val-loss.svg": build_fig2_moark_loss(runs),
        "fig3-moark-ppl-compare.svg": build_fig3_ppl(runs),
        "fig4-moark-f1-compare.svg": build_fig4_f1(runs),
    }
    for name, content in outputs.items():
        (OUT_DIR / name).write_text(content, encoding="utf-8", newline="\n")
    print(json.dumps({"out_dir": str(OUT_DIR), "files": list(outputs.keys())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
