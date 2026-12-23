"""Render all data-bound figures, the graphical-abstract cover and the figure registry.

Every plotted value is read from the repository's measured JSON at generation time.
The output is deterministic, offline and uses a white RGB background.
"""

from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image, ImageDraw, ImageFont
import yaml

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"

INK = "#102d42"
MUTED = "#465d70"
RULE = "#ccd7de"
WHITE = "#ffffff"
PALE = "#f2f7f3"
PALE_BLUE = "#f3f7fa"
TINT = "#e8f2e5"
GREEN = "#21663c"
LIGHT = "#b4e771"
TEAL = "#006e69"
ORANGE = "#ae4b16"
BLUE = "#315b7d"
SLATE = "#53677e"

FONTS = Path(matplotlib.get_data_path()) / "fonts/ttf"
REGULAR = "DejaVuSans.ttf"
BOLD = "DejaVuSans-Bold.ttf"
MONO = "DejaVuSansMono.ttf"


def load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_bytes())


def num(value: float, sig: int = 4) -> str:
    """Compact decimal rendering with a typographic minus sign."""
    if value == 0:
        return "0"
    av = abs(value)
    if av >= 100:
        decimals = 2
    else:
        decimals = max(0, min(7, sig - 1 - math.floor(math.log10(av))))
    text = f"{value:.{decimals}f}".rstrip("0").rstrip(".")
    if text in ("-0", ""):
        text = "0"
    return text.replace("-", "−")


def plus_num(value: float, sig: int = 4) -> str:
    rendered = num(value, sig)
    return rendered if rendered.startswith("−") else "+" + rendered


def fix_rc() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 12,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.titlecolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": RULE,
            "figure.facecolor": WHITE,
            "axes.facecolor": WHITE,
            "savefig.facecolor": WHITE,
        }
    )


def save_figure(fig, path: Path, dpi: int = 160) -> None:
    fig.canvas.draw()
    im = Image.frombytes(
        "RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()
    ).convert("RGB")
    im.save(path)
    plt.close(fig)


def save_pil(im: Image.Image, path: Path) -> None:
    im.convert("RGB").save(path)


def font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    family = MONO if mono else BOLD if bold else REGULAR
    return ImageFont.truetype(str(FONTS / family), size)


def txt(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    size: int,
    color: str = INK,
    bold: bool = False,
    mono: bool = False,
    anchor: str = "lm",
    max_width: float | None = None,
) -> None:
    current = size
    face = font(current, bold, mono)
    if max_width is not None:
        while draw.textlength(text, font=face) > max_width and current > 12:
            current -= 1
            face = font(current, bold, mono)
    draw.text(xy, text, font=face, fill=color, anchor=anchor)


def wrap(
    draw: ImageDraw.ImageDraw,
    text: str,
    size: int,
    max_width: float,
    bold: bool = False,
) -> list[str]:
    face = font(size, bold)
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if not current or draw.textlength(trial, font=face) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    size: int,
    max_width: float,
    color: str = INK,
    bold: bool = False,
    leading: float = 1.34,
) -> float:
    lines = wrap(draw, text, size, max_width, bold)
    x, y = xy
    step = max(1, int(size * leading))
    for i, line in enumerate(lines):
        txt(draw, (x, y + i * step), line, size, color, bold)
    return y + len(lines) * step


def dot(draw: ImageDraw.ImageDraw, x: float, y: float, r: int, color: str, outline: str | None = None) -> None:
    draw.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=outline, width=3 if outline else 0)


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    color: str = MUTED,
    width: int = 5,
    head: int = 16,
) -> None:
    x0, y0 = start
    x1, y1 = end
    draw.line((x0, y0, x1, y1), fill=color, width=width)
    angle = math.atan2(y1 - y0, x1 - x0)
    left = (x1 - head * math.cos(angle - 0.45), y1 - head * math.sin(angle - 0.45))
    right = (x1 - head * math.cos(angle + 0.45), y1 - head * math.sin(angle + 0.45))
    draw.polygon((end, left, right), fill=color)


# ---------------------------------------------------------------------------
# Cover graphical abstract


def draw_study_card(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    accent: str,
    title: str,
    question: str,
    schematic,
    rows: list[tuple[str, float, float]],
    headline: str,
    headline_unit: str,
    headline_note: str,
    headline_sub: str,
    n_label: str,
) -> None:
    width = x1 - x0
    draw.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=WHITE, outline=RULE, width=3)
    draw.rectangle((x0 + 26, y0 + 22, x1 - 26, y0 + 30), fill=accent)
    txt(draw, (x0 + 36, y0 + 62), title, 28, accent, True)
    txt(draw, (x1 - 36, y0 + 62), n_label, 22, MUTED, mono=True, anchor="rm")
    qy = draw_wrapped(draw, (x0 + 36, y0 + 104), question, 25, width - 72, bold=True)
    schem_top = max(y0 + 168, int(qy) - 14)
    schem_bottom = schem_top + 185
    draw.rounded_rectangle(
        (x0 + 30, schem_top, x1 - 30, schem_bottom), radius=16, fill=PALE, outline=RULE, width=2
    )
    schematic(draw, x0 + 30, schem_top, x1 - 30, schem_bottom)

    forest_top = schem_bottom + 38
    raw_values = [r[1] for r in rows]
    raw_se = [r[2] for r in rows]
    plot_left = x0 + 205
    plot_right = x0 + 610
    label_x = x1 - 34
    axis_y = forest_top + 192
    txt(draw, (x0 + 36, forest_top - 14), "PAIRED GAIN BY PROSPECTIVE SETTING", 18, MUTED, True)
    txt(draw, (label_x, forest_top - 14), "MEAN (SE)", 18, MUTED, True, mono=True, anchor="rm")
    draw.line((plot_left, axis_y, plot_right, axis_y), fill=RULE, width=2)
    lo = min(0.0, min(v - 1.96 * s for v, s in zip(raw_values, raw_se)))
    hi = max(v + 1.96 * s for v, s in zip(raw_values, raw_se))
    span = hi - lo if hi > lo else 1.0
    zero_x = plot_left + (0 - lo) / span * (plot_right - plot_left)
    for i, (label, value, se) in enumerate(rows):
        cy = forest_top + 30 + i * 48
        is_stress = label.lower() == "stress"
        color = accent if is_stress else SLATE
        if is_stress:
            draw.rounded_rectangle((x0 + 30, cy - 19, x1 - 30, cy + 19), radius=9, fill=TINT)
        txt(draw, (x0 + 40, cy), label, 22, INK if is_stress else MUTED, is_stress)
        a = plot_left + (value - 1.96 * se - lo) / span * (plot_right - plot_left)
        b = plot_left + (value + 1.96 * se - lo) / span * (plot_right - plot_left)
        px = plot_left + (value - lo) / span * (plot_right - plot_left)
        draw.line((a, cy, b, cy), fill=color, width=4)
        draw.line((a, cy - 7, a, cy + 7), fill=color, width=3)
        draw.line((b, cy - 7, b, cy + 7), fill=color, width=3)
        marker_r = 10 if is_stress else 8
        draw.ellipse((px - marker_r, cy - marker_r, px + marker_r, cy + marker_r), fill=color, outline=WHITE, width=2)
        txt(draw, (label_x, cy), f"{num(value)} (SE {num(se)})", 20, color if is_stress else MUTED, mono=True, anchor="rm")
    draw.line((zero_x, forest_top + 8, zero_x, axis_y), fill=SLATE, width=2)

    big_y = forest_top + 275
    draw.line((x0 + 36, big_y - 34, x1 - 36, big_y - 34), fill=RULE, width=2)
    txt(draw, (x0 + 38, big_y + 20), headline, 74, accent, True)
    headline_width = draw.textlength(headline, font=font(74, True))
    tx = x0 + 38 + headline_width + 24
    draw_wrapped(draw, (tx, big_y - 8), headline_unit, 25, x1 - tx - 30, color=INK, bold=True, leading=1.25)
    txt(draw, (x0 + 40, big_y + 96), headline_note, 24, INK, True, max_width=width - 80)
    txt(draw, (x0 + 40, big_y + 136), headline_sub, 20, MUTED, max_width=width - 80)


def cover(publication: dict, edition: dict) -> None:
    prospective = load("evidence/public-summary.json")["studies"]
    design_p = load("studies/primary/design.json")
    design_s = load("studies/second/design.json")
    W, H = 2000, 1380
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((70, 32, W - 70, 40), fill=GREEN)
    txt(d, (70, 76), "GNN  /  " + publication["category"].upper(), 27, GREEN, True)
    txt(d, (W - 70, 76), f"PAPER {edition['id']}   ·   {publication['version']}", 27, INK, mono=True, anchor="rm")

    headline = publication["heading"]
    hy = draw_wrapped(d, (70, 126), headline, 58, W - 140, color=INK, bold=True, leading=1.12)
    question = (
        "When contact marks vary in reliability and trails outlast their yield, "
        "how should a simulated colony allocate workers?"
    )
    qy = draw_wrapped(d, (72, hy + 8), question, 28, W - 144, color=MUTED, bold=False)
    card_top = int(qy) + 22
    card_bottom = H - 196

    def schematic_reserve(dr, sx0, sy0, sx1, sy1):
        cy = (sy0 + sy1) // 2
        dot(dr, sx0 + 70, cy, 34, TEAL)
        txt(dr, (sx0 + 70, cy), "R", 30, WHITE, True, anchor="mm")
        txt(dr, (sx0 + 70, cy + 58), "reserve", 20, MUTED, anchor="mm")
        for idx, (label, fill, yy) in enumerate((("Task 1", TEAL, sy0 + 28), ("Task 2", SLATE, sy0 + 105))):
            dr.rounded_rectangle((sx0 + 195, yy, sx0 + 470, yy + 52), radius=10, fill=WHITE, outline=RULE, width=2)
            txt(dr, (sx0 + 210, yy + 26), label, 21, INK, True)
            for j in range(3 - idx):
                dr.rectangle((sx0 + 350 + j * 27, yy + 15, sx0 + 370 + j * 27, yy + 37), fill=fill)
        arrow(dr, (sx0 + 110, cy), (sx0 + 188, sy0 + 52), TEAL, 5, 14)
        txt(dr, (sx0 + 505, sy0 + 26), "strong mark", 20, INK, True)
        txt(dr, (sx0 + 505, sy0 + 54), f"accuracy {num(design_p['parameters']['strong'])}", 19, MUTED)
        txt(dr, (sx0 + 505, sy0 + 98), "weak mark", 20, INK, True)
        txt(dr, (sx0 + 505, sy0 + 126), f"accuracy {num(design_p['settings']['stress']['weak_noisy'])} (stress)", 19, MUTED)
        dot(dr, sx0 + 482, sy0 + 33, 8, TEAL)
        dot(dr, sx0 + 482, sy0 + 105, 8, ORANGE)
        txt(dr, (sx0 + 505, sy0 + 160), "weight by log-likelihood vs one vote each", 18, TEAL, True, max_width=sx1 - (sx0 + 505) - 8)

    def schematic_trail(dr, sx0, sy0, sx1, sy1):
        cy = (sy0 + sy1) // 2
        hub_x = sx0 + 74
        dot(dr, hub_x, cy, 38, GREEN)
        txt(dr, (hub_x, cy), "colony", 16, WHITE, True, anchor="mm")
        node_x = sx0 + 420
        top_y, bottom_y = sy0 + 52, sy0 + 135
        for k in range(9):
            t = k / 8
            px = hub_x + 40 + t * (node_x - hub_x - 78)
            py = cy + (top_y - cy) * t + 5 * math.sin(t * 5)
            dot(dr, px, py, 9 if k % 2 == 0 else 6, SLATE)
        arrow(dr, (hub_x + 42, cy), (node_x - 42, top_y), SLATE, 3, 12)
        arrow(dr, (hub_x + 42, cy + 12), (node_x - 42, bottom_y), GREEN, 4, 12)
        dr.ellipse((node_x - 40, top_y - 40, node_x + 40, top_y + 40), fill=PALE, outline=ORANGE, width=4)
        txt(dr, (node_x, top_y), "!", 34, ORANGE, True, anchor="mm")
        txt(dr, (node_x + 54, top_y - 16), "obstructed route", 20, ORANGE, True)
        txt(dr, (node_x + 54, top_y + 12), f"yield drops by {num(design_s['settings']['stress']['obstruction'])}", 18, MUTED)
        dr.ellipse((node_x - 30, bottom_y - 30, node_x + 30, bottom_y + 30), fill=LIGHT, outline=GREEN, width=3)
        txt(dr, (node_x + 44, bottom_y - 4), "open route", 20, GREEN, True)
        arrow(dr, (sx0 + 175, sy0 + 30), (sx0 + 310, top_y - 18), TEAL, 3, 10)
        arrow(dr, (sx0 + 175, sy1 - 24), (sx0 + 310, bottom_y + 18), TEAL, 3, 10)
        txt(dr, (sx0 + 150, sy0 + 22), "fresh probe", 19, TEAL, True)
        txt(dr, (sx0 + 150, sy1 - 30), f"noise {num(design_s['parameters']['probe_noise'])}", 18, MUTED)
        txt(dr, (sx0 + 505, sy1 - 18), f"blend: trail + probe (w={num(design_s['parameters']['probe_weight'])})", 17, GREEN, True, max_width=sx1 - (sx0 + 505) - 8)

    p_stress = prospective["primary"]["phases"]
    s_stress = prospective["second"]["phases"]

    def rows_for(phases):
        return [
            ("Mechanism", phases["mechanism"]["gain"][0], phases["mechanism"]["gain"][1]),
            ("Stress", phases["stress"]["gain"][0], phases["stress"]["gain"][1]),
            ("Restored", phases["restored"]["gain"][0], phases["restored"]["gain"][1]),
        ]

    pn = p_stress["stress"]["n"]
    sn = s_stress["stress"]["n"]
    draw_study_card(
        d, 70, card_top, 980, card_bottom,
        accent=TEAL,
        title="STUDY I  ·  RESERVE ACTIVATION",
        question="Does weighting contact marks by channel reliability improve reserve assignment after worker removal?",
        schematic=schematic_reserve,
        rows=rows_for(p_stress),
        headline=num(p_stress["stress"]["gain"][0]),
        headline_unit="fewer task-cost units per tick under stress",
        headline_note=f"SE {num(p_stress['stress']['gain'][1])}  ·  {p_stress['stress']['wins']} of {pn} paired worlds favor calibrated marks",
        headline_sub="Primary prospective endpoint; lower task cost is better. Mechanism and restored settings shown above.",
        n_label=f"n = {pn} paired labels",
    )
    draw_study_card(
        d, 1020, card_top, 1930, card_bottom,
        accent=GREEN,
        title="STUDY II  ·  TRAIL ALLOCATION",
        question="Does blending fresh private inspections into trail following reduce loss after a route is obstructed?",
        schematic=schematic_trail,
        rows=rows_for(s_stress),
        headline=num(s_stress["stress"]["gain"][0]),
        headline_unit="fewer resource units lost per tick under stress",
        headline_note=f"SE {num(s_stress['stress']['gain'][1])}  ·  {s_stress['stress']['wins']} of {sn} paired worlds favor inspection blending",
        headline_sub="Primary prospective endpoint; lower opportunity loss is better. Mechanism and restored settings shown above.",
        n_label=f"n = {sn} paired labels",
    )

    d.line((70, H - 176, W - 70, H - 176), fill=RULE, width=2)
    txt(d, (70, H - 148), "PROSPECTIVE REPLICATION", 21, GREEN, True)
    footer1 = (
        "Paired gain = proposal minus baseline in each study's own units (positive favors proposal); "
        "intervals = ±1.96 paired SE. Synthetic paired-world simulations; no empirical colony data were fitted."
    )
    txt(d, (70, H - 115), footer1, 21, INK, max_width=W - 140)
    footer2 = (
        "Source: evidence/public-summary.json; studies/primary/design.json; studies/second/design.json; "
        f"release {publication['version']}."
    )
    txt(d, (70, H - 80), footer2, 19, MUTED, max_width=W - 140)
    save_pil(im, FIG / "cover.png")


# ---------------------------------------------------------------------------
# Frontmatter plates


def plate_shell(edition: dict, k: int, title: str, unit: str, kicker: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    W, H = 1800, 1230
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 30, W - 64, 40), fill=edition["color"])
    txt(d, (68, 82), kicker, 27, edition["color"], True)
    txt(d, (W - 68, 82), f"PLATE {k:02d}  /  04", 26, INK, mono=True, anchor="rm")
    txt(d, (68, 158), title, 52, INK, True, max_width=W - 136)
    txt(d, (68, 218), unit, 34, edition["color"], True, max_width=W - 136)
    return im, d


def plate_footer(
    d: ImageDraw.ImageDraw,
    edition: dict,
    interpretation: str,
    scope: str,
    takeaway: str,
    source: str,
) -> None:
    W = 1800
    d.line((68, 954, W - 68, 954), fill=RULE, width=2)
    txt(d, (68, 996), "TAKEAWAY", 24, edition["color"], True)
    draw_wrapped(d, (68, 1034), takeaway, 32, W - 136, INK, bold=False, leading=1.26)
    txt(d, (68, 1132), "INTERPRETATION", 19, edition["color"], True)
    txt(d, (260, 1132), interpretation, 21, INK, max_width=W - 330)
    txt(d, (68, 1172), "SCOPE", 19, MUTED, True)
    txt(d, (260, 1172), scope, 20, MUTED, max_width=W - 330)
    txt(d, (68, 1207), source, 17, MUTED, mono=True)


def plates(pilot: dict, edition: dict) -> None:
    p = pilot["panels"]
    fixture = pilot["fixture"]
    workers = fixture["workers"]
    seed = pilot["seed"]
    follow = fixture["followup_ticks"]
    runs = {(r["policy"], r["arm"]): r for r in pilot["runs"]}
    interpretations = edition["interpretation"]

    # Plate 1: backlog after active removal.
    im, d = plate_shell(edition, 1, p[0]["title"], p[0]["unit"] + "  ·  lower is better", "RESERVE LABOR IN ANT COLONIES")
    values, labels = p[0]["values"], p[0]["labels"]
    lo_x, hi_x = 470, 1480
    scale_max = 260

    def x_for(v: float) -> float:
        return lo_x + (v / scale_max) * (hi_x - lo_x)

    top, gap = 350, 150
    for tick in (0, 50, 100, 150, 200, 250):
        x = x_for(tick)
        d.line((x, top - 20, x, top + gap * 2 + 80), fill=RULE if tick else INK, width=2 if tick else 4)
        txt(d, (x, top + gap * 2 + 118), str(tick), 25, MUTED, mono=True, anchor="mm")
    for i, (name, value) in enumerate(zip(labels, values)):
        cy = top + i * gap
        txt(d, (68, cy), name, 38, INK, True)
        color = ORANGE if name == "Age-only" else edition["color"]
        d.rounded_rectangle((lo_x, cy - 34, x_for(value), cy + 34), radius=8, fill=color)
        txt(d, (1730, cy), str(value), 44, color, True, mono=True, anchor="rm")
    delta = values[1] - values[0]
    d.rounded_rectangle((68, 806, 1732, 938), radius=16, fill=PALE, outline=RULE, width=2)
    txt(d, (98, 842), f"LOCAL-CUE POLICIES TIE AT {values[0]} TASK-TICKS", 23, edition["color"], True)
    txt(d, (98, 892), f"Age-only scheduling accumulates {delta} more backlog task-ticks than threshold or inferred ({values[1]} vs {values[0]}).", 23, INK, max_width=1604)
    plate_footer(
        d, edition, interpretations[0],
        f"Authored pilot fixture · {workers} workers · seed {seed} · {follow} follow-up ticks · single colony, no sampling interval",
        f"Threshold and inferred scheduling keep post-removal backlog low ({values[0]} task-ticks) while age-only accumulates {values[1]}.",
        "Source: evidence/pilot.json (panels[0]); scripts/illustrate.py",
    )
    save_pil(im, FIG / "panel-1.png")

    # Plate 2: activation after removal.
    im, d = plate_shell(edition, 2, p[1]["title"], p[1]["unit"] + " activated  ·  of surviving reserve pool", "RESERVE LABOR IN ANT COLONIES")
    values, labels = p[1]["values"], p[1]["labels"]
    active_survivors = runs[("threshold", "active")]["reserve_survivors"]
    inactive_survivors = runs[("threshold", "inactive")]["reserve_survivors"]
    cards = [
        (68, 840, "ACTIVE-WORKER REMOVAL", active_survivors, values[:3], TEAL),
        (930, 1702, "INACTIVE-WORKER REMOVAL", inactive_survivors, values[3:], ORANGE),
    ]
    for x0, x1, heading, denom, vals, accent in cards:
        d.rounded_rectangle((x0, 288, x1, 858), radius=18, fill=WHITE, outline=RULE, width=3)
        d.rectangle((x0 + 24, 306, x1 - 24, 314), fill=accent)
        txt(d, (x0 + 34, 346), heading, 25, accent, True)
        txt(d, (x0 + 34, 388), f"{denom} surviving reserve workers", 24, MUTED)
        bar_left, bar_right = x0 + 255, x1 - 160
        for i, (name, value) in enumerate(zip(("Threshold", "Age-only", "Inferred"), vals)):
            cy = 486 + i * 108
            policy = ("threshold", "age", "inferred")[i]
            txt(d, (x0 + 36, cy), name, 29, INK, policy == "age")
            frac = value / denom if denom else 0
            d.line((bar_left, cy, bar_right, cy), fill=RULE, width=10)
            x_end = bar_left + frac * (bar_right - bar_left)
            if frac > 0:
                d.line((bar_left, cy, x_end, cy), fill=accent, width=10)
            if policy == "threshold":
                dot(d, x_end, cy, 17, accent)
            elif policy == "age":
                d.rectangle((x_end - 17, cy - 17, x_end + 17, cy + 17), fill=accent)
            else:
                d.polygon(((x_end, cy - 18), (x_end + 18, cy + 16), (x_end - 18, cy + 16)), fill=accent)
            txt(d, (x1 - 34, cy), f"{value} / {denom}", 32, accent if value else MUTED, True, mono=True, anchor="rm")
    d.rounded_rectangle((68, 878, 1732, 940), radius=14, fill=PALE, outline=RULE, width=2)
    inactive_other = str(values[3]) if values[3] == values[5] else f"{values[3]} and {values[5]}"
    active_text = (
        f"{values[0]} / {active_survivors} each"
        if values[0] == values[1] == values[2]
        else ", ".join(f"{value} / {active_survivors}" for value in values[:3])
    )
    txt(
        d, (96, 909),
        f"Only age-only activated reserves after inactive-worker removal ({values[4]} / {inactive_survivors} versus "
        f"{inactive_other} / {inactive_survivors} for threshold and inferred).",
        24, INK, max_width=1610,
    )
    plate_footer(
        d, edition, interpretations[1],
        f"Authored pilot fixture · {workers} workers · seed {seed} · active and inactive removal arms · single colony, no sampling interval",
        f"All policies activate reserves after active removal ({active_text}); after inactive-worker removal "
        f"only age-only activates ({values[4]} / {inactive_survivors}).",
        "Source: evidence/pilot.json (panels[1], runs); scripts/illustrate.py",
    )
    save_pil(im, FIG / "panel-2.png")

    # Plate 3: first ten follow-up ticks.
    im, d = plate_shell(edition, 3, p[2]["title"], p[2]["unit"] + "  ·  first 10 follow-up ticks after active removal", "RESERVE LABOR IN ANT COLONIES")
    values, labels = p[2]["values"], p[2]["labels"]
    sham_level = runs[("threshold", "sham")]["first_ten_tasks"]
    lo_x, hi_x = 520, 1520
    scale_max = 150

    def x3(v: float) -> float:
        return lo_x + (v / scale_max) * (hi_x - lo_x)

    for tick in (0, 50, 100, 150):
        x = x3(tick)
        d.line((x, 350, x, 790), fill=RULE if tick else INK, width=2 if tick else 4)
        txt(d, (x, 830), str(tick), 26, MUTED, mono=True, anchor="mm")
    for i, (name, value) in enumerate(zip(labels, values)):
        cy = 430 + i * 125
        color = ORANGE if name == "Age-only" else edition["color"]
        txt(d, (72, cy), name, 38, INK, True)
        d.rounded_rectangle((lo_x, cy - 31, x3(value), cy + 31), radius=8, fill=color)
        txt(d, (1728, cy), str(value), 44, color, True, mono=True, anchor="rm")
    sham_x = x3(sham_level)
    d.line((sham_x, 345, sham_x, 800), fill=BLUE, width=4)
    txt(d, (sham_x - 14, 340), f"Shared sham level: {sham_level} tasks", 23, BLUE, True, anchor="rm")
    d.rounded_rectangle((72, 872, 1728, 936), radius=14, fill=PALE, outline=RULE, width=2)
    txt(d, (100, 904), f"Age-only completes {values[0] - values[1]} fewer tasks than threshold or inferred ({values[1]} vs {values[0]}) in the first ten ticks.", 24, INK, max_width=1600)
    plate_footer(
        d, edition, interpretations[2],
        f"Authored pilot fixture · {workers} workers · seed {seed} · active-removal arm · 10 follow-up ticks · single colony, no sampling interval",
        f"Threshold and inferred each complete {values[0]} tasks, matching the shared sham level of {sham_level}; age-only completes {values[1]}.",
        "Source: evidence/pilot.json (panels[2], runs); scripts/illustrate.py",
    )
    save_pil(im, FIG / "panel-3.png")

    # Plate 4: switches after sham.
    im, d = plate_shell(edition, 4, p[3]["title"], p[3]["unit"] + "  ·  no workers removed", "RESERVE LABOR IN ANT COLONIES")
    values, labels = p[3]["values"], p[3]["labels"]
    lo_x, hi_x = 470, 1480
    scale_max = 10

    def x4(v: float) -> float:
        return lo_x + (v / scale_max) * (hi_x - lo_x)

    for tick in (0, 2, 4, 6, 8, 10):
        x = x4(tick)
        d.line((x, 360, x, 780), fill=RULE if tick else INK, width=2 if tick else 4)
        txt(d, (x, 824), str(tick), 26, MUTED, mono=True, anchor="mm")
    for i, (name, value) in enumerate(zip(labels, values)):
        cy = 440 + i * 125
        color = ORANGE if name == "Age-only" else edition["color"]
        txt(d, (72, cy), name, 38, INK, True)
        d.line((x4(0), cy, x4(value), cy), fill=color, width=9)
        if value:
            d.ellipse((x4(value) - 24, cy - 24, x4(value) + 24, cy + 24), fill=color, outline=WHITE, width=4)
        else:
            d.ellipse((x4(0) - 14, cy - 14, x4(0) + 14, cy + 14), outline=color, width=5)
        txt(d, (1728, cy), str(value), 44, color, True, mono=True, anchor="rm")
    survivors = runs[("threshold", "sham")]["survivors"]
    d.rounded_rectangle((72, 862, 1728, 934), radius=14, fill=PALE, outline=RULE, width=2)
    txt(d, (100, 898), f"Sham handling removed nobody ({survivors} survivors); age-only still switched workers {values[1]} times.", 24, INK, max_width=1600)
    plate_footer(
        d, edition, interpretations[3],
        f"Authored pilot fixture · {workers} workers · seed {seed} · sham arm ({survivors} survivors) · single colony, no sampling interval",
        f"With no removal, threshold and inferred switch {values[0]} times while age-only schedules {values[1]} switches.",
        "Source: evidence/pilot.json (panels[3], runs); scripts/illustrate.py",
    )
    save_pil(im, FIG / "panel-4.png")


# ---------------------------------------------------------------------------
# Design-at-a-glance schematic


def design_figure() -> None:
    edition = load("scripts/edition.json")
    primary = load("studies/primary/design.json")
    second = load("studies/second/design.json")
    proto_p = load("studies/primary/protocol.json")
    proto_s = load("studies/second/protocol.json")
    hist_p = load("evidence/primary.json")
    validation = load("evidence/validation-summary.json")
    public = load("evidence/public-summary.json")

    W, H = 2000, 1380
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 30, W - 64, 40), fill=edition["color"])
    txt(d, (68, 82), "GNN  /  " + edition["series"].upper() + "  /  PAPER " + edition["id"], 26, edition["color"], True)
    txt(d, (W - 68, 82), "DESIGN AT A GLANCE", 25, INK, mono=True, anchor="rm")
    txt(d, (68, 148), "Two linked paired-world studies share an evidence protocol", 48, INK, True, max_width=W - 136)
    txt(d, (68, 206), "Identical exogenous draws, observations and checkpoint within each paired world; hidden state is never observed by either policy.", 25, MUTED, max_width=W - 136)

    n_dev = hist_p["phases"]["development"]["summary"]["n"]
    n_mech = hist_p["phases"]["mechanism"]["summary"]["n"]
    n_stress = hist_p["phases"]["stress"]["summary"]["n"]
    n_val = validation["primary"]["phases"]["mechanism"]["n"]
    n_pub = public["studies"]["primary"]["phases"]["stress"]["n"]
    strips = [
        ("HISTORICAL PAIRED STUDIES", f"{n_dev} development · {n_mech} mechanism · {n_stress} stress worlds", BLUE),
        ("INDEPENDENT VALIDATION", f"{n_val} fresh labels per study under mechanism and stress", TEAL),
        ("PROSPECTIVE REPLICATION", f"{n_pub} fresh labels per study shared across mechanism, stress and restored", GREEN),
        ("PROTOCOL BINDING", "protocol and labels committed before the draw", ORANGE),
    ]
    sx0, sx1 = 68, W - 68
    gap = 18
    box_w = (sx1 - sx0 - 3 * gap) // 4
    for i, (head, body, color) in enumerate(strips):
        bx = sx0 + i * (box_w + gap)
        d.rounded_rectangle((bx, 250, bx + box_w, 360), radius=14, fill=PALE, outline=RULE, width=2)
        d.rectangle((bx + 16, 264, bx + 24, 346), fill=color)
        txt(d, (bx + 38, 288), head, 19, color, True)
        draw_wrapped(d, (bx + 38, 314), body, 19, box_w - 54, MUTED, leading=1.22)

    columns = [
        (68, 985, "STUDY I  ·  RESERVE ACTIVATION", TEAL, primary, proto_p),
        (1015, 1932, "STUDY II  ·  TRAIL ALLOCATION", GREEN, second, proto_s),
    ]
    for x0, x1, title, accent, design, protocol in columns:
        y = 394
        d.rounded_rectangle((x0, y, x1, H - 64), radius=20, fill=WHITE, outline=RULE, width=3)
        d.rectangle((x0 + 24, y + 20, x1 - 24, y + 28), fill=accent)
        txt(d, (x0 + 34, y + 58), title, 27, accent, True)
        y += 98
        txt(d, (x0 + 36, y), "QUESTION", 19, MUTED, True)
        y = int(draw_wrapped(d, (x0 + 36, y + 28), design["question"], 25, x1 - x0 - 72, INK, True, 1.25)) + 8
        txt(d, (x0 + 36, y), "HIDDEN STATE AND ADMISSIBLE OBSERVATIONS", 19, MUTED, True)
        p = design["parameters"]
        if "sparse" in p:
            hidden = (
                f"Hidden: binary task demand evolving as a symmetric chain (persistence {num(p['persistence'])}). "
                f"Observed: binary marks from strong ({num(p['strong'])}) or weak channels, channel calibration, and local service capacity; "
                "no direct arrival state or future work."
            )
        else:
            hidden = (
                f"Hidden: route yields ({num(p['advantaged'])} versus {num(p['alternative'])}) with a temporary obstruction. "
                f"Observed: current trail, noisy private probes (noise {num(p['probe_noise'])}), and forager cohort; "
                "no true yield or obstruction end."
            )
        y = int(draw_wrapped(d, (x0 + 36, y + 28), hidden, 22, x1 - x0 - 72, INK, leading=1.28)) + 10
        txt(d, (x0 + 36, y), "POLICY COMPARISON", 19, MUTED, True)
        if "sparse" in p:
            comparison = (
                "Proposal: calibrated_marks weights each mark by its channel log-likelihood ratio. "
                "Baseline: equal_marks gives one vote per mark. Both retain the prior assignment at a tie."
            )
        else:
            trail_w = 1.0 - p["probe_weight"]
            comparison = (
                f"Proposal: inspection_blend combines trail weight {num(trail_w)} with probe weight {num(p['probe_weight'])}. "
                "Baseline: trail_following chooses the strongest current trail; both allocate the same cohort."
            )
        y = int(draw_wrapped(d, (x0 + 36, y + 28), comparison, 22, x1 - x0 - 72, INK, leading=1.28)) + 10
        txt(d, (x0 + 36, y), "PRIMARY ENDPOINT, UNITS AND RECOVERY", 19, MUTED, True)
        recovery_text = design["recovery"].rstrip(".")
        endpoint = f"Score unit: {design['unit']}; lower is better. Recovery: {recovery_text}."
        y = int(draw_wrapped(d, (x0 + 36, y + 28), endpoint, 22, x1 - x0 - 72, INK, leading=1.28)) + 10
        txt(d, (x0 + 36, y), "SETTINGS", 19, MUTED, True)
        settings = design["settings"]
        intervention = protocol["intervention"]
        restored_val = intervention["restored"]
        stress_vals = dict(settings["stress"])
        if "sparse" in p:
            cells = [
                ("Development", f"sparse {num(settings['development']['sparse'])} · weak {num(settings['development']['weak_noisy'])}"),
                ("Mechanism", f"sparse {num(settings['mechanism']['sparse'])} · weak {num(settings['mechanism']['weak_noisy'])} · removal {settings['mechanism'].get('removal', p['removal'])}"),
                ("Stress", f"sparse {num(stress_vals['sparse'])} · weak {num(stress_vals['weak_noisy'])} · removal {stress_vals['removal']}"),
                ("Restored", f"sparse {num(restored_val)} · other factors at stress"),
            ]
            base = (
                f"Base: {p['ticks']} ticks · checkpoint {p['checkpoint']} · {p['contacts']} contact opportunities · "
                f"strong {num(p['strong'])} · weak clean {num(p['weak_clean'])} · dense {num(p['dense'])} · deployment cost {num(p['deployment_cost'])}"
            )
        else:
            cells = [
                ("Development", f"retention {num(settings['development']['retention'])} · obstruction {num(settings['development']['obstruction'])}"),
                ("Mechanism", f"retention {num(settings['mechanism']['retention'])} · obstruction {num(settings['mechanism']['obstruction'])}"),
                ("Stress", f"retention {num(stress_vals['retention'])} · obstruction {num(stress_vals['obstruction'])} · duration {stress_vals['duration']}"),
                ("Restored", f"retention {num(restored_val)} · other factors at stress"),
            ]
            base = (
                f"Base: {p['ticks']} ticks · disruption tick {p['disruption']} · duration {p['duration']} · {p['foragers']} foragers · "
                f"yields {num(p['advantaged'])}/{num(p['alternative'])} · probe noise {num(p['probe_noise'])} · probe weight {num(p['probe_weight'])}"
            )
        cell_w = (x1 - x0 - 72 - 3 * 10) // 4
        cy = y + 30
        for i, (head, body) in enumerate(cells):
            cx = x0 + 36 + i * (cell_w + 10)
            fill = PALE if head != "Restored" else PALE_BLUE
            d.rounded_rectangle((cx, cy, cx + cell_w, cy + 106), radius=10, fill=fill, outline=RULE, width=1)
            txt(d, (cx + 10, cy + 22), head, 18, accent, True)
            draw_wrapped(d, (cx + 10, cy + 48), body, 17, cell_w - 20, INK, leading=1.22)
        y = cy + 118
        y = int(draw_wrapped(d, (x0 + 36, y), base, 19, x1 - x0 - 72, MUTED, leading=1.25)) + 8
        txt(d, (x0 + 36, y), "SAMPLES AND UNCERTAINTY", 19, MUTED, True)
        sample_text = (
            f"Historical: {n_dev} development, {n_mech} mechanism and {n_stress} stress worlds. "
            f"Validation: {n_val} fresh labels per setting. Prospective: {n_pub} fresh labels reused across settings. "
            "Uncertainty: paired SD / sqrt(n) on within-label differences; labels reused across settings are dependent."
        )
        draw_wrapped(d, (x0 + 36, y + 28), sample_text, 20, x1 - x0 - 72, INK, leading=1.25)

    txt(d, (68, H - 36), "Source: studies/*/design.json; studies/*/protocol.json; evidence/primary.json; evidence/validation-summary.json; evidence/public-summary.json", 18, MUTED, mono=True)
    save_pil(im, FIG / "design.png")


# ---------------------------------------------------------------------------
# Matplotlib quantitative figures


def panel5_figure() -> None:
    fix_rc()
    data = load("evidence/robustness.json")
    regimes = data["regimes"]
    labels = [r["label"] for r in regimes]
    different = [r["active_pairs_with_different_backlog"] for r in regimes]
    ties = [r["active_backlog_ties"] for r in regimes]
    feasible = [r["active_feasible_pairs"] for r in regimes]
    unavailable = [r["unavailable_arm_pairs"] for r in regimes]
    total_different = sum(different)
    total_feasible = sum(feasible)
    fig, ax = plt.subplots(figsize=(12.4, 7.1), dpi=150)
    fig.subplots_adjust(left=0.27, right=0.94, top=0.80, bottom=0.22)
    y = list(range(len(labels)))[::-1]
    ax.barh(y, different, color=GREEN, height=0.52, label="Different total backlog")
    ax.barh(y, ties, left=different, color=LIGHT, height=0.52, hatch="///", edgecolor=GREEN, label="Tied backlog")
    for yy, diff, tie, feas, unavail in zip(y, different, ties, feasible, unavailable):
        ax.text(diff / 2, yy, f"{diff}", ha="center", va="center", color=WHITE, fontsize=15, fontweight="bold")
        if tie:
            ax.text(diff + tie / 2, yy, f"{tie}", ha="center", va="center", color=INK, fontsize=15, fontweight="bold")
        ax.text(feas + 0.12, yy, f"{diff} of {feas} differ", va="center", ha="left", color=INK, fontsize=13)
        if unavail:
            ax.text(feas + 0.12, yy - 0.32, f"{unavail} pairs unavailable", va="center", ha="left", color=ORANGE, fontsize=11.5)
    ax.set_yticks(y, labels, fontsize=14)
    ax.set_xlim(0, 6.0)
    ax.set_xticks([0, 1, 2, 3, 4])
    ax.tick_params(length=0, labelsize=12)
    ax.set_xlabel("Matched series pairs within each regime (4 feasible pairs max)", fontsize=12.5, labelpad=8)
    ax.grid(axis="x", color="#dbe4e8", linewidth=0.9)
    ax.set_axisbelow(True)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_visible(False)
    ax.set_title("Active-removal backlog differs in many matched series pairs", loc="left", fontsize=17, fontweight="bold", pad=28)
    fig.text(0.024, 0.918, f"{total_different} of {total_feasible} feasible pairs across {len(data['seeds'])} seeds and {len(regimes)} regimes differed", fontsize=12.5, color=MUTED)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.34), ncol=2, frameon=False, fontsize=11.5)
    unavailable_note = (
        f"; {regimes[-1]['label'].lower()} had {unavailable[-1]} unavailable arm pairs"
        if unavailable[-1] else ""
    )
    fig.text(0.5, 0.025, f"Bar width = {max(feasible)} feasible pairs; ties are shown separately{unavailable_note}.", ha="center", fontsize=11, color=MUTED)
    save_figure(fig, FIG / "panel-5.png")


def panel6_figure() -> None:
    fix_rc()
    ext = load("evidence/extension.json")
    records = ext["packet_minus_unique_active_minus_sham"]
    repeats = [r["repeat_probability"] for r in records]
    means = [r["backlog"]["mean"] for r in records]
    ses = [r["backlog"]["se"] for r in records]
    n_worlds = len(ext["worlds"])
    fig, ax = plt.subplots(figsize=(12.4, 7.1), dpi=150)
    fig.subplots_adjust(left=0.20, right=0.79, top=0.78, bottom=0.23)
    y = list(range(len(repeats)))[::-1]
    ax.axvline(0, color=SLATE, lw=1.8)
    ax.errorbar(
        means, y, xerr=[1.96 * s for s in ses], fmt="o", color=ORANGE, ecolor=ORANGE,
        elinewidth=2.4, capsize=6, ms=11, mfc=WHITE, mew=3, label="Mean ± 1.96 paired SE",
    )
    ax.set_ylim(-0.65, len(repeats) - 0.35)
    for yy, mean in zip(y, means):
        ax.annotate(
            f"{num(mean, 4)} task-ticks", (mean, yy), xytext=(-10, 17), textcoords="offset points",
            ha="right", va="bottom", color=INK, fontsize=12.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.9),
        )
    ax.set_yticks(y, [f"{num(r)}" for r in repeats], fontsize=14)
    ax.set_ylabel("Repeat probability", fontsize=13, labelpad=10)
    lo = min(m - 1.96 * s for m, s in zip(means, ses))
    hi = max(m + 1.96 * s for m, s in zip(means, ses))
    pad = 0.12 * (hi - lo)
    ax.set_xlim(lo - pad, hi + pad)
    ax.tick_params(length=0, labelsize=12)
    ax.grid(axis="x", color="#dbe4e8", linewidth=0.9)
    ax.set_axisbelow(True)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_visible(False)
    ax.set_xlabel("Sham-adjusted backlog contrast, packet minus source (task-ticks; negative = lower backlog with packets)", fontsize=12, labelpad=8)
    fig.text(0.024, 0.925, "Forced repetition widens the packet-minus-source backlog contrast", fontsize=16.5, fontweight="bold", color=INK)
    fig.text(0.024, 0.888, f"Mean contrast across {n_worlds} matched removal histories; all 1.96-SE intervals span zero on this authored fixture", fontsize=12, color=MUTED)
    ax.legend(loc="lower center", bbox_to_anchor=(0.46, -0.36), ncol=1, frameon=False, fontsize=11.5)
    save_figure(fig, FIG / "panel-6.png")


def panel7_figure() -> None:
    fix_rc()
    gen = load("evidence/generative.json")
    held = gen["phases"]["heldout"]
    spec = gen["spec"]
    n = held["n"]
    arms = [spec["proposal"], spec["baseline"], "frequency", "shuffled", "lineage_sham"]
    display = {
        spec["proposal"]: "Lineage (proposal)",
        spec["baseline"]: "Packet counting (baseline)",
        "frequency": "Frequency (count only)",
        "shuffled": "Shuffled labels",
        "lineage_sham": "Lineage sham (no removal)",
    }
    scores = held["scores"]
    contrast = held["contrast"]
    fig, ax = plt.subplots(figsize=(12.4, 7.4), dpi=150)
    fig.subplots_adjust(left=0.29, right=0.82, top=0.79, bottom=0.22)
    y = list(range(len(arms)))[::-1]
    for yy, arm in zip(y, arms):
        s = scores[arm]
        color = GREEN if arm == spec["proposal"] else INK if arm == spec["baseline"] else SLATE
        marker = "o" if arm == spec["proposal"] else "s" if arm == spec["baseline"] else "D"
        ax.errorbar(
            s["mean"], yy, xerr=1.96 * s["se"], fmt=marker, color=color, ecolor=color,
            elinewidth=2, capsize=4, ms=9, mfc=WHITE if arm not in (spec["proposal"],) else color,
            mew=2.5, alpha=0.95,
        )
        ax.text(148.5, yy, f"{num(s['mean'], 5)} ± {num(1.96 * s['se'], 3)}", va="center", ha="left", fontsize=11.5, color=color)
    ax.set_yticks(y, [display[a] for a in arms], fontsize=12.5)
    ax.set_xlim(50, 149)
    ax.set_xlabel("Mean simulation credits per colony across held-out worlds (lower is better)", fontsize=12.5, labelpad=8)
    ax.tick_params(axis="both", length=0, labelsize=11.5)
    ax.grid(axis="x", color="#dbe4e8", linewidth=0.9)
    ax.set_axisbelow(True)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_visible(False)
    fig.text(0.024, 0.925, "Held-out colony credits: small lineage versus packet contrast", fontsize=16.5, fontweight="bold", color=INK)
    fav = contrast["favorable"]
    adv = contrast["adverse"]
    ties = contrast["ties"]
    fig.text(
        0.024, 0.888,
        f"n = {n} held-out worlds · paired lineage − packets = {num(contrast['mean'], 4)} credits (SE {num(contrast['se'], 4)}); {fav} favor lineage, {adv} packets, {ties} tied",
        fontsize=12, color=MUTED,
    )
    fig.text(0.024, 0.025, "Points show arm means; whiskers are ±1.96 SE of the arm mean. Paired contrast SE describes the within-world difference.", fontsize=10.5, color=MUTED)
    save_figure(fig, FIG / "panel-7.png")


def paired_figure() -> None:
    fix_rc()
    hist = {k: load(f"evidence/{k}.json") for k in ("primary", "second")}
    design = {k: load(f"studies/{k}/design.json") for k in ("primary", "second")}
    validation = load("evidence/validation-summary.json")
    fig, axes = plt.subplots(2, 1, figsize=(12.6, 8.6), dpi=150)
    fig.subplots_adjust(left=0.24, right=0.79, top=0.88, bottom=0.13, hspace=0.62)
    for i, (key, ax) in enumerate(zip(("primary", "second"), axes)):
        spec = design[key]
        direction = 1 if spec["direction"] == "max" else -1
        phases = hist[key]["phases"]
        val = validation[key]["phases"]
        rows = []
        for phase in ("mechanism", "stress"):
            summary = phases[phase]["summary"]
            rows.append((f"{phase.capitalize()} · historical ({summary['n']})", direction * summary["delta"], summary["se"], "historical"))
            rows.append((f"{phase.capitalize()} · validation ({val[phase]['n']})", val[phase]["gain"][0], val[phase]["gain"][1], "validation"))
        values = [r[1] for r in rows]
        ses = [r[2] for r in rows]
        lo = min(0.0, min(v - 1.96 * s for v, s in zip(values, ses)))
        hi = max(v + 1.96 * s for v, s in zip(values, ses))
        pad = 0.16 * (hi - lo)
        ax.set_xlim(lo - pad, hi + pad)
        ax.set_ylim(3.65, -0.65)
        ax.axvline(0, color=SLATE, lw=1.6)
        ax.set_yticks(range(4), [r[0] for r in rows], fontsize=11.5)
        ax.tick_params(axis="both", length=0, labelsize=10.5, pad=6)
        ax.xaxis.set_major_locator(plt.MaxNLocator(5))
        ax.ticklabel_format(style="plain", axis="x", useOffset=False)
        ax.grid(axis="x", color="#dbe4e8", lw=0.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_title(
            ("A   " if i == 0 else "B   ") + spec["name"] + f"  ·  {spec['unit']}",
            loc="left", fontsize=12.8, color=INK, fontweight="bold", pad=14,
        )
        for j, (_, value, se, stage) in enumerate(rows):
            color = SLATE if stage == "historical" else (TEAL if key == "primary" else GREEN)
            marker = "s" if stage == "historical" else "o"
            ax.errorbar(
                value, j, xerr=1.96 * se, fmt=marker, color=color, ecolor=color,
                capsize=5, lw=2.3, ms=7.5, mfc=WHITE if stage == "historical" else color, mew=2.2,
            )
            ax.text(
                hi + pad * 0.62, j,
                f"{plus_num(value, 4)} (SE {num(se, 4)})",
                va="center", ha="left", fontsize=10.8, color=color, clip_on=False,
            )
    legend = [
        Line2D([0], [0], marker="s", color="none", markerfacecolor=WHITE, markeredgecolor=SLATE, markersize=8, markeredgewidth=2, label="Historical 128 worlds"),
        Line2D([0], [0], marker="o", color=TEAL, markerfacecolor=TEAL, markersize=8, label="Independent validation 512 labels"),
        Line2D([0], [0], color=SLATE, lw=2, label="Whiskers: ±1.96 paired SE; positive favors proposal (baseline ← | → proposal)"),
    ]
    fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, 0.015), ncol=3, frameon=False, fontsize=10.5)
    fig.suptitle(
        "Historical and independently validated paired gains agree in direction and magnitude",
        x=0.04, y=0.975, ha="left", fontsize=14.5, fontweight="bold", color=INK,
    )
    save_figure(fig, FIG / "paired.png")


def sensitivity_figure() -> None:
    fix_rc()
    grids = {
        "primary": load("exploratory/primary.json"),
        "second": load("exploratory/second.json"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 7.6), dpi=150)
    fig.subplots_adjust(left=0.075, right=0.975, top=0.77, bottom=0.27, wspace=0.27)
    titles = {
        "primary": "Study I · Task cost saved",
        "second": "Study II · Resource loss avoided",
    }
    for ax, key in zip(axes, ("primary", "second")):
        study = grids[key]
        labels = study["levels"]
        contexts = study["contexts"]
        colors = [TEAL, ORANGE]
        markers = ["o", "s"]
        lines = ["-", "--"]
        x = list(range(len(labels)))
        all_high = []
        for i, (context, color, marker, ls) in enumerate(zip(contexts, colors, markers, lines)):
            cells = [c for c in study["cells"] if c["context"] == context]
            assert [c["value"] for c in cells] == labels
            offset = -0.06 if i == 0 else 0.06
            ax.errorbar(
                [j + offset for j in x],
                [c["gain"][0] for c in cells],
                yerr=[1.96 * c["gain"][1] for c in cells],
                color=color, marker=marker, linestyle=ls, lw=2.3, capsize=4, ms=7.5,
                label=f"{context:g}",
            )
            all_high.extend(c["gain"][0] + 1.96 * c["gain"][1] for c in cells)
            for j, c in enumerate(cells):
                if j in (0, len(cells) - 1):
                    label = f"{c['gain'][0]:.3f}" if c["gain"][0] >= 0.1 else f"{c['gain'][0]:.4f}"
                    ax.annotate(
                        label, (j + offset, c["gain"][0]),
                        textcoords="offset points", xytext=(0, 12 if i == 0 else -18),
                        ha="center", fontsize=9.5, color=color, fontweight="bold",
                    )
        ax.set_xticks(x, [f"{v:g}" for v in labels], fontsize=11.5)
        ax.set_xlabel(study["factor"].replace("_", " ").capitalize(), fontsize=12.5, labelpad=7)
        ax.set_ylabel("Paired gain (positive favors proposal)", fontsize=12)
        ax.set_ylim(0, max(all_high) * 1.28)
        ax.tick_params(axis="y", labelsize=11)
        ax.grid(axis="y", color="#dbe4e8")
        ax.set_axisbelow(True)
        ax.set_title(titles[key], loc="left", fontsize=14, fontweight="bold", pad=24)
        ax.text(0.0, 1.015, f"Unit: {study['unit']} · n = {study['n']} paired labels per cell", transform=ax.transAxes, fontsize=10, color=MUTED)
        interaction = study["interaction"]
        ax.text(
            0.98, 0.965,
            f"Interaction: {num(interaction[0], 5)} (SE {num(interaction[1], 4)})",
            transform=ax.transAxes, fontsize=10.5, color=INK, va="top", ha="right",
            bbox=dict(boxstyle="round,pad=0.35", facecolor=PALE, edgecolor=RULE),
        )
        nuisance = study["nuisance"].replace("_", " ")
        ax.legend(
            loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2, frameon=False,
            title=f"{nuisance.capitalize()} levels", title_fontsize=10.5, fontsize=10.5,
        )
    fig.suptitle(
        "Exploratory two-assumption sensitivity grids",
        x=0.035, y=0.965, ha="left", fontsize=16, fontweight="bold", color=INK,
    )
    fig.text(
        0.035, 0.915,
        "Post hoc analyses reusing the 512 prospective labels per study; points are paired means, whiskers are ±1.96 paired SE, and lines join evaluated settings.",
        fontsize=11, color=MUTED,
    )
    fig.text(0.035, 0.035, "No independent replication; no multiplicity correction. Interaction = change across factor under alternate nuisance minus original nuisance.", fontsize=10, color=MUTED)
    save_figure(fig, FIG / "sensitivity.png")


def evidence_figure() -> None:
    fix_rc()
    gen = load("evidence/generative.json")
    hist = {k: load(f"evidence/{k}.json") for k in ("primary", "second")}
    design = {k: load(f"studies/{k}/design.json") for k in ("primary", "second")}
    validation = load("evidence/validation-summary.json")
    public = load("evidence/public-summary.json")

    panels = []
    gen_rows = []
    direction = 1 if gen["spec"]["direction"] == "max" else -1
    phase_label = {"development": "Development", "heldout": "Held-out"}
    for phase in ("development", "heldout"):
        c = gen["phases"][phase]["contrast"]
        gen_rows.append((f"{phase_label[phase]} ({gen['phases'][phase]['n']})", direction * c["mean"], c["se"], "historical"))
    panels.append(("A  Source-tracing study · lineage versus packets", "Simulation credits per colony", gen_rows))

    for key, title, unit in (
        ("primary", "B  Reserve activation · calibrated versus equal marks", "Task ticks + deployment cost per tick"),
        ("second", "C  Trail allocation · inspection blend versus trail following", "Resource units foregone per tick"),
    ):
        rows = []
        phase_names = ("mechanism", "stress")
        for phase in phase_names:
            s = hist[key]["phases"][phase]["summary"]
            d = 1 if design[key]["direction"] == "max" else -1
            rows.append((f"Historical · {phase} ({s['n']})", d * s["delta"], s["se"], "historical"))
        for phase in phase_names:
            g = validation[key]["phases"][phase]
            rows.append((f"Validation · {phase} ({g['n']})", g["gain"][0], g["gain"][1], "validation"))
        for phase in ("mechanism", "stress", "restored"):
            g = public["studies"][key]["phases"][phase]
            rows.append((f"Prospective · {phase} ({g['n']})", g["gain"][0], g["gain"][1], "prospective"))
        panels.append((title, unit, rows))

    fig, axes = plt.subplots(3, 1, figsize=(12.6, 10.4), dpi=150, gridspec_kw={"height_ratios": [1.35, 2.55, 2.55]})
    fig.subplots_adjust(left=0.275, right=0.80, top=0.90, bottom=0.085, hspace=0.72)
    fig.suptitle(
        "Primary paired contrasts across evidence stages",
        x=0.035, y=0.977, ha="left", fontsize=16.5, fontweight="bold", color=INK,
    )
    fig.text(0.035, 0.944, "All panels oriented so positive values favor the proposed policy; whiskers are ±1.96 paired standard errors.", fontsize=11.5, color=MUTED)
    stage_color = {"historical": SLATE, "validation": TEAL, "prospective": ORANGE}
    stage_marker = {"historical": "s", "validation": "o", "prospective": "D"}
    for ax, (title, unit, rows) in zip(axes, panels):
        nrows = len(rows)
        y = list(range(nrows))[::-1]
        ax.axvline(0, color=SLATE, lw=1.5)
        vals = [r[1] for r in rows]
        ses = [r[2] for r in rows]
        lo = min(0.0, min(v - 1.96 * s for v, s in zip(vals, ses)))
        hi = max(v + 1.96 * s for v, s in zip(vals, ses))
        span = hi - lo if hi > lo else 1.0
        ax.set_xlim(lo - 0.08 * span, hi + 0.08 * span)
        ax.set_ylim(-0.75, nrows - 0.25)
        for yy, (label, value, se, stage) in zip(y, rows):
            color = stage_color[stage]
            marker = stage_marker[stage]
            ax.errorbar(
                value, yy, xerr=1.96 * se, fmt=marker, color=color, ecolor=color,
                capsize=4, lw=2.1, ms=6.5, mfc=WHITE if stage == "historical" else color, mew=2,
            )
            ax.text(
                hi + 0.10 * span, yy,
                f"{plus_num(value, 4)} (SE {num(se, 4)})",
                va="center", ha="left", fontsize=9.6, color=color, clip_on=False,
            )
        ax.set_yticks(y, [r[0] for r in rows], fontsize=10.2)
        ax.tick_params(axis="both", length=0, labelsize=9.8, pad=5)
        ax.grid(axis="x", color="#dbe4e8", lw=0.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.xaxis.set_major_locator(plt.MaxNLocator(5))
        ax.set_title(title, loc="left", fontsize=12.2, fontweight="bold", pad=17)
        ax.text(0.0, 1.015, f"Unit: {unit}", transform=ax.transAxes, fontsize=9.8, color=MUTED)
        ax.text(1.0, 1.015, "← baseline better   |   proposal better →", transform=ax.transAxes, fontsize=9.0, color=MUTED, ha="right")
    legend = [
        Line2D([0], [0], marker="s", color="none", markerfacecolor=WHITE, markeredgecolor=SLATE, markersize=7, markeredgewidth=1.8, label="Historical"),
        Line2D([0], [0], marker="o", color=TEAL, markerfacecolor=TEAL, markersize=7, label="Independent validation"),
        Line2D([0], [0], marker="D", color=ORANGE, markerfacecolor=ORANGE, markersize=6.5, label="Prospective replication"),
    ]
    fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, 0.008), ncol=3, frameon=False, fontsize=10.2)
    save_figure(fig, FIG / "evidence.png")


# ---------------------------------------------------------------------------
# Registry, markdown synchronisation and publication metadata


def figure_metadata() -> dict[str, dict]:
    pilot = load("evidence/pilot.json")
    panels = pilot["panels"]
    fixture = pilot["fixture"]
    robustness = load("evidence/robustness.json")
    extension = load("evidence/extension.json")
    gen = load("evidence/generative.json")
    pub = load("evidence/public-summary.json")
    exploratory = {k: load(f"exploratory/{k}.json") for k in ("primary", "second")}

    p1 = panels[0]["values"]
    p2 = panels[1]["values"]
    p3 = panels[2]["values"]
    p4 = panels[3]["values"]
    reg = robustness["regimes"]
    rdiff = [r["active_pairs_with_different_backlog"] for r in reg]
    rties = [r["active_backlog_ties"] for r in reg]
    rfeas = [r["active_feasible_pairs"] for r in reg]
    runavail = [r["unavailable_arm_pairs"] for r in reg]
    total_diff = sum(rdiff)
    total_feas = sum(rfeas)
    ext = extension["packet_minus_unique_active_minus_sham"]
    ext_means = [r["backlog"]["mean"] for r in ext]
    ext_ses = [r["backlog"]["se"] for r in ext]
    ext_rep = [r["repeat_probability"] for r in ext]
    held = gen["phases"]["heldout"]
    scores = held["scores"]
    spec = gen["spec"]
    contrast = held["contrast"]
    runs = {(r["policy"], r["arm"]): r for r in pilot["runs"]}
    active_reserve = runs[("threshold", "active")]["reserve_survivors"]
    inactive_reserve = runs[("threshold", "inactive")]["reserve_survivors"]

    meta: dict[str, dict] = {}
    meta["panel1"] = {
        "filename": "panel-1.png",
        "label": "fig:panel1",
        "caption": (
            f"After active-worker removal in the authored pilot fixture ({fixture['workers']} workers, seed {pilot['seed']}), "
            f"the threshold and inferred local-cue policies each accumulated {p1[0]} backlog task-ticks versus {p1[1]} for age-only scheduling "
            f"({fixture['followup_ticks']} follow-up ticks; single fixture, no sampling interval)."
        ),
        "alt": (
            f"Horizontal bar chart of backlog task-ticks after active removal in a {fixture['workers']}-worker authored fixture "
            f"(seed {pilot['seed']}, {fixture['followup_ticks']} follow-up ticks): Threshold {p1[0]}, Age-only {p1[1]}, Inferred {p1[2]}."
        ),
    }
    inactive_other = str(p2[3]) if p2[3] == p2[5] else f"{p2[3]} and {p2[5]}"
    meta["panel2"] = {
        "filename": "panel-2.png",
        "label": "fig:panel2",
        "caption": (
            f"Reserve activation after worker removal in the pilot fixture. Under active removal all three policies activated {p2[0]} of {active_reserve} surviving reserve workers; "
            f"under inactive-worker removal only age-only activated reserves ({p2[4]} of {inactive_reserve}, versus {inactive_other} for threshold and inferred; "
            f"single fixture, seed {pilot['seed']})."
        ),
        "alt": (
            f"Split dot plot of activated reserve workers in a {fixture['workers']}-worker pilot fixture: under active removal Threshold {p2[0]}, "
            f"Age-only {p2[1]}, Inferred {p2[2]} of {active_reserve} survivors; under inactive removal Threshold {p2[3]}, Age-only {p2[4]}, Inferred {p2[5]} of {inactive_reserve} survivors."
        ),
    }
    meta["panel3"] = {
        "filename": "panel-3.png",
        "label": "fig:panel3",
        "caption": (
            f"Tasks completed in the first ten follow-up ticks after active-worker removal in the pilot fixture. Threshold and inferred each completed {p3[0]} tasks, "
            f"matching the shared sham level of {runs[('threshold', 'sham')]['first_ten_tasks']}, while age-only completed {p3[1]} (single fixture, seed {pilot['seed']})."
        ),
        "alt": (
            f"Horizontal bars of tasks in the first ten follow-up ticks after active removal: Threshold {p3[0]}, Age-only {p3[1]}, "
            f"Inferred {p3[2]}, with shared sham reference line at {runs[('threshold', 'sham')]['first_ten_tasks']}."
        ),
    }
    switch_other = str(p4[0]) if p4[0] == p4[2] else f"{p4[0]} and {p4[2]}"
    meta["panel4"] = {
        "filename": "panel-4.png",
        "label": "fig:panel4",
        "caption": (
            f"Task switches during sham handling in the pilot fixture, where no workers were removed ({runs[('threshold', 'sham')]['survivors']} survivors). "
            f"Age-only scheduling switched workers {p4[1]} times, whereas threshold and inferred switched {switch_other} times (single fixture, seed {pilot['seed']})."
        ),
        "alt": (
            f"Lollipop chart of task switches during sham handling with no workers removed: Threshold {p4[0]}, Age-only {p4[1]}, Inferred {p4[2]}."
        ),
    }
    meta["panel5"] = {
        "filename": "panel-5.png",
        "label": "fig:panel5",
        "caption": (
            f"Matched active-removal series with unequal total backlog across four seeds and three regimes of the authored fixture. "
            f"Each bar splits a regime's 4 feasible pairs into pairs with different backlog ({rdiff[0]}, {rdiff[1]} and {rdiff[2]}) and ties "
            f"({rties[0]}, {rties[1]} and {rties[2]}); high demand also had {runavail[2]} unavailable arm pairs. Overall, {total_diff} of {total_feas} feasible pairs differed."
        ),
        "alt": (
            f"Stacked horizontal bars of matched active-removal pairs with different backlog versus ties: Fixture {rdiff[0]} of {rfeas[0]}, "
            f"Rare cues {rdiff[1]} of {rfeas[1]}, High demand {rdiff[2]} of {rfeas[2]}; {total_diff} of {total_feas} feasible pairs differ."
        ),
    }
    meta["panel6"] = {
        "filename": "panel-6.png",
        "label": "fig:panel6",
        "caption": (
            f"Sham-adjusted packet-minus-source backlog contrast across {len(extension['worlds'])} matched removal histories (unit: task-ticks; negative values indicate lower backlog under packet counting). "
            f"Points show means at repeat probabilities {num(ext_rep[0])}, {num(ext_rep[1])} and {num(ext_rep[2])} "
            f"({num(ext_means[0], 5)}, {num(ext_means[1], 5)} and {num(ext_means[2], 5)} task-ticks); whiskers extend ±1.96 paired SE "
            f"({num(ext_ses[0], 4)}, {num(ext_ses[1], 4)} and {num(ext_ses[2], 4)}; all intervals span zero)."
        ),
        "alt": (
            f"Point-interval plot of sham-adjusted packet-minus-source backlog contrast in task-ticks across repeat probabilities "
            f"{num(ext_rep[0])}, {num(ext_rep[1])} and {num(ext_rep[2])}: means {num(ext_means[0], 5)}, {num(ext_means[1], 5)} and {num(ext_means[2], 5)} "
            f"with 1.96-SE whiskers {num(ext_ses[0], 4)}, {num(ext_ses[1], 4)} and {num(ext_ses[2], 4)} spanning zero."
        ),
    }
    meta["panel7"] = {
        "filename": "panel-7.png",
        "label": "fig:panel7",
        "caption": (
            f"Mean simulation credits per colony across {held['n']} held-out worlds (lower is better). Lineage (proposal) averaged "
            f"{num(scores[spec['proposal']]['mean'], 5)} credits versus {num(scores[spec['baseline']]['mean'], 5)} for packet counting "
            f"(paired difference {num(contrast['mean'], 4)} credits, SE {num(contrast['se'], 4)}; {contrast['favorable']} worlds favored lineage, "
            f"{contrast['adverse']} packets, {contrast['ties']} tied); frequency averaged {num(scores['frequency']['mean'], 5)}, "
            f"shuffled {num(scores['shuffled']['mean'], 5)} and lineage sham {num(scores['lineage_sham']['mean'], 5)}."
        ),
        "alt": (
            f"Dot-and-interval chart of mean simulation credits per colony across {held['n']} held-out worlds: lineage {num(scores['lineage']['mean'], 5)}, "
            f"packets {num(scores['packets']['mean'], 5)}, frequency {num(scores['frequency']['mean'], 5)}, shuffled {num(scores['shuffled']['mean'], 5)}, "
            f"lineage sham {num(scores['lineage_sham']['mean'], 5)}; paired lineage-minus-packets difference {num(contrast['mean'], 4)} credits (SE {num(contrast['se'], 4)})."
        ),
    }
    meta["paired"] = {
        "filename": "paired.png",
        "label": "fig:paired",
        "caption": (
            "Paired gains across historical (128 worlds) and independent validation (512 fresh labels) samples for Study I "
            "(task ticks plus deployment cost per tick) and Study II (resource units foregone per tick). Squares mark historical estimates and circles validation estimates; "
            "positive values favor the proposed policy after orienting each outcome so lower cost or loss is better. "
            "Whiskers extend 1.96 paired standard errors either side of each mean; panels use different units and row sample sizes."
        ),
        "alt": (
            "Two-panel forest plot of paired gains across historical 128-world and validation 512-label samples for reserve activation and trail allocation; "
            "squares historical, circles validation, whiskers 1.96 paired SE, positive values favor the proposal."
        ),
    }
    meta["design"] = {
        "filename": "design.png",
        "label": "fig:design",
        "caption": (
            "Design at a glance for the two linked paired-world studies. Both studies compare a proposed policy with a baseline on the same exogenous world, "
            "observation stream and checkpoint, with hidden states never observed. Study I manipulates encounter rate, weak-channel accuracy and active-worker removal; "
            "Study II manipulates trail retention, obstruction depth and duration. Historical studies use 64 development and 128 evaluation worlds per setting; "
            "independent validation and prospective replication use 512 paired labels per study. Prospective labels are shared across mechanism, stress and restoration settings; "
            "restoration changes one factor of the stress setting back to its mechanism value."
        ),
        "alt": (
            "Protocol schematic of two linked paired-world studies showing hidden state, observed signals, proposed versus baseline policy, primary outcome units, settings, "
            "and sample sizes of 64 development, 128 historical evaluation, 512 validation and 512 prospective labels."
        ),
    }
    r1, r2 = exploratory["primary"], exploratory["second"]
    meta["sensitivity"] = {
        "filename": "sensitivity.png",
        "label": "fig:sensitivity",
        "caption": (
            f"Exploratory two-assumption sensitivity grids reusing the {r1['n']} prospective labels per study. Left: Study I gain "
            f"(task ticks plus deployment cost per tick) across sparse encounter rates under {r1['contexts'][0]} versus {r1['contexts'][1]} active removals; "
            f"interaction {num(r1['interaction'][0], 5)} (SE {num(r1['interaction'][1], 4)}). Right: Study II gain (resource units foregone per tick) across trail retention "
            f"under probe noise {num(r2['contexts'][0])} versus {num(r2['contexts'][1])}; interaction {num(r2['interaction'][0], 5)} (SE {num(r2['interaction'][1], 4)}). "
            "Lines join evaluated settings; points show paired means and whiskers ±1.96 paired SE. These post hoc analyses are descriptive and reuse labels."
        ),
        "alt": (
            f"Two-panel line chart of exploratory sensitivity gains over sparse encounter rate (removal {r1['contexts'][0]} versus {r1['contexts'][1]}) "
            f"and trail retention (probe noise {num(r2['contexts'][0])} versus {num(r2['contexts'][1])}), each with {r1['n']} paired labels, "
            f"means with 1.96 paired SE whiskers and interaction estimates {num(r1['interaction'][0], 5)} and {num(r2['interaction'][0], 5)}."
        ),
    }
    meta["evidence"] = {
        "filename": "evidence.png",
        "label": "fig:evidence",
        "caption": (
            "Primary paired contrasts across evidence stages, oriented so positive values favor the proposed policy. "
            "Panel A: generative source-tracing study (lineage versus packets; simulation credits per colony, development 64 and held-out 128 worlds). "
            "Panel B: reserve activation (calibrated versus equal marks; task ticks plus deployment cost per tick). "
            "Panel C: trail allocation (inspection blend versus trail following; resource units foregone per tick). "
            "Within Panels B and C, rows show historical studies (128 worlds per setting), independent validation (512 labels per setting) and prospective replication "
            "(512 paired labels shared across settings); whiskers are 1.96 paired standard errors; values are read from the evidence files."
        ),
        "alt": (
            "Three-panel forest plot of oriented paired gains across generative development 64 and held-out 128 worlds, historical 128-world studies, "
            "validation 512-label samples and prospective 512-label samples, with 1.96 paired SE whiskers and direct value labels; positive favors the proposal."
        ),
    }
    return meta


def image_line(entry: dict, width: str = "94%") -> str:
    alt = entry["alt"].replace('"', "'")
    return f'![{entry["caption"]}](figures/{entry["filename"]}){{#{entry["label"]} width={width} fig-alt="{alt}"}}'


def sync_markdown(meta: dict[str, dict]) -> None:
    pilot = load("evidence/pilot.json")
    for i in range(1, 5):
        entry = meta[f"panel{i}"]
        title = pilot["panels"][i - 1]["title"]
        text = f"# {title}\n\n{image_line(entry, '100%')}\n"
        (PAPER / f"00{chr(96 + i)}_plate.md").write_text(text, encoding="utf-8")

    placements = {
        "design": "02_methods.md",
        "panel5": "03_results.md",
        "panel6": "03_results.md",
        "panel7": "03_results.md",
        "paired": "03_results.md",
        "sensitivity": "03_results.md",
        "evidence": "03_results.md",
    }
    for key, chapter_name in placements.items():
        entry = meta[key]
        chapter = PAPER / chapter_name
        source = chapter.read_text(encoding="utf-8")
        tag = f"(figures/{entry['filename']})"
        width = "94%" if key in {"panel5", "panel6", "panel7"} else "100%"
        line = image_line(entry, width)
        lines = source.splitlines()
        matches = [i for i, row in enumerate(lines) if tag in row]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one image reference for {entry['filename']} in {chapter_name}")
        lines[matches[0]] = line
        chapter.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    fix_rc()
    publication = load("publication.json")
    edition = load("scripts/edition.json")
    pilot = load("evidence/pilot.json")

    cover(publication, edition)
    plates(pilot, edition)
    design_figure()
    panel5_figure()
    panel6_figure()
    panel7_figure()
    paired_figure()
    sensitivity_figure()
    evidence_figure()

    meta = figure_metadata()
    records = []
    for key in (
        "panel1", "panel2", "panel3", "panel4", "panel5", "panel6", "panel7",
        "paired", "design", "sensitivity", "evidence",
    ):
        entry = meta[key]
        records.append(
            {
                "filename": entry["filename"],
                "caption": entry["caption"],
                "label": entry["label"],
                "metadata": {"alt_text": entry["alt"]},
                "generated_by": "scripts/illustrate.py",
            }
        )
    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {"schema_version": "template-infrastructure-figure-registry-v1", "figures": records},
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    sync_markdown(meta)

    out = ROOT / "output/figures"
    out.mkdir(exist_ok=True, parents=True)
    for path in FIG.iterdir():
        if path.suffix in {".png", ".json"}:
            shutil.copyfile(path, out / path.name)

    config_path = PAPER / "config.yaml"
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    cfg["publication"] = {"release_status": "published", "doi": publication["doi"]}
    cfg["paper"]["cover"]["alt"] = publication["alt"]
    assert cfg["paper"]["title"] == publication["title"]
    config_path.write_text(
        yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True, width=1000),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
