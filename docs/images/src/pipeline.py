"""Render the stage pipeline diagram for the README.

    python3 docs/images/src/pipeline.py

Writes pipeline-{en,ru}-{light,dark}.svg into docs/images/.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1]
W, H = 960, 500
CW, CH = 198, 134           # card size
COLS = [24, 262, 500, 738]  # card x per column
ROWS = [56, 270]            # card y per row

THEMES = {
    "light": dict(bg="#f6f8fa", border="#d0d7de", card="#ffffff", text="#1f2328", muted="#59636e",
                  line="#8c959f", plan="#0969da", build="#bc4c00", ship="#1a7f37", gate="#8250df",
                  ret="#cf222e", shadow=0.08),
    "dark": dict(bg="#161b22", border="#30363d", card="#0d1117", text="#e6edf3", muted="#9198a1",
                 line="#6e7681", plan="#4493f8", build="#f0883e", ship="#3fb950", gate="#ab7df8",
                 ret="#f85149", shadow=0.45),
}

TEXT = {
    "en": dict(
        title="cgPilot · gated CG pipeline",
        phases=("Plan", "Build", "Deliver", "Gate"),
        stages={
            "brief": ("Brief", "intent · references · scope", "Artist"),
            "layout": ("Layout", "camera · proxies · beats", "Reviewer + artist"),
            "models": ("Models", "sourcing · modeling · locked topology", "Reviewer"),
            "lookdev": ("Lookdev", "materials · final light · beauty frames", "Reviewer"),
            "rig": ("Rig", "joint limits · skin weights · ROM", "Anatomy Reviewer"),
            "animation": ("Animation", "reference · weight · contact", "Anatomy + Reviewer"),
            "finish": ("Finish", "render · comp · edit · sound", "Reviewer"),
            "final": ("Final review", "whole piece · delivery speed", "All roles + artist"),
        },
        gate="each gate: fixed evidence → blind review → Gatekeeper audit → stage.py pass",
        back="FIX goes back to the stage that owns the cause",
    ),
    "ru": dict(
        title="cgPilot · CG-пайплайн с гейтами",
        phases=("План", "Сборка", "Выпуск", "Гейт"),
        stages={
            "brief": ("Бриф", "замысел · референсы · рамки", "Артист"),
            "layout": ("Лэйаут", "камера · прокси · биты", "Ревьюер + артист"),
            "models": ("Модели", "ассеты · моделинг · топология", "Ревьюер"),
            "lookdev": ("Лукдев", "материалы · свет · beauty-кадры", "Ревьюер"),
            "rig": ("Риг", "лимиты суставов · веса · ROM", "Анатомия"),
            "animation": ("Анимация", "референс · вес · контакт", "Анатомия + ревьюер"),
            "finish": ("Финиш", "рендер · композ · монтаж · звук", "Ревьюер"),
            "final": ("Финальное ревью", "вся работа · скорость показа", "Все роли + артист"),
        },
        gate="каждый гейт: заданные доказательства → слепое ревью → аудит Gatekeeper → stage.py pass",
        back="FIX возвращается на этап, где причина",
    ),
}

GRID = {  # column, row, phase
    "brief": (0, 0, "plan"), "layout": (1, 0, "plan"), "models": (2, 0, "build"), "lookdev": (3, 0, "build"),
    "rig": (0, 1, "build"), "animation": (1, 1, "build"), "finish": (2, 1, "ship"), "final": (3, 1, "ship"),
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


def box(key):
    col, row, _ = GRID[key]
    return COLS[col], ROWS[row]


def lines_for(text, max_chars):
    """Wrap whole ' · ' segments so no line starts or ends on a separator."""
    out, line = [], ""
    for seg in text.split(" · "):
        trial = f"{line} · {seg}" if line else seg
        if len(trial) > max_chars and line:
            out.append(line)
            line = seg
        else:
            line = trial
    out.append(line)
    return out


def text_width(s, size, lang):
    return len(s) * size * (0.6 if lang == "ru" else 0.56)


def diamond(cx, cy, c, r=7):
    return (f'<rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" rx="2" '
            f'transform="rotate(45 {cx} {cy})" fill="{c["gate"]}" stroke="{c["bg"]}" stroke-width="2.5"/>')


def render(lang, theme):
    t, c = TEXT[lang], THEMES[theme]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{escape(t["title"])}">',
         f'<title>{escape(t["title"])}</title>',
         "<defs>",
         f'<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
         f'<path d="M0,1 L9,5 L0,9 z" fill="{c["line"]}"/></marker>',
         f'<marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
         f'<path d="M0,1 L9,5 L0,9 z" fill="{c["ret"]}"/></marker>',
         f'<filter id="s" x="-5%" y="-5%" width="110%" height="125%"><feDropShadow dx="0" dy="2" stdDeviation="4" '
         f'flood-color="#000" flood-opacity="{c["shadow"]}"/></filter>',
         "</defs>",
         f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>']

    # legend: phases and gate
    lx = 24
    for label, key in zip(t["phases"], ("plan", "build", "ship", "gate")):
        if key == "gate":
            o.append(diamond(lx + 6, 28, c, r=5.5))
        else:
            o.append(f'<circle cx="{lx + 6}" cy="28" r="5.5" fill="{c[key]}"/>')
        o.append(f'<text x="{lx + 18}" y="32.5" font-family="{FONT}" font-size="13" font-weight="600" '
                 f'fill="{c["muted"]}">{escape(label)}</text>')
        lx += 18 + text_width(label, 13, lang) + 26

    def mid_right(k):
        x, y = box(k)
        return x + CW, y + CH / 2

    def mid_left(k):
        x, y = box(k)
        return x, y + CH / 2

    gates = []
    # row edges
    for a, b in [("brief", "layout"), ("layout", "models"), ("models", "lookdev"),
                 ("rig", "animation"), ("animation", "finish"), ("finish", "final")]:
        (x1, y1), (x2, y2) = mid_right(a), mid_left(b)
        o.append(f'<path d="M{x1},{y1} L{x2 - 3},{y2}" stroke="{c["line"]}" stroke-width="2" fill="none" marker-end="url(#a)"/>')
        gates.append(((x1 + x2) / 2, y1))
    # Models → Rig snakes down-left, Lookdev → Finish down
    mx, my = box("models")
    rx, ry = box("rig")
    y_gap1 = ROWS[0] + CH + 26
    o.append(f'<path d="M{mx + CW / 2 - 30},{my + CH} L{mx + CW / 2 - 30},{y_gap1 - 12} Q{mx + CW / 2 - 30},{y_gap1} '
             f'{mx + CW / 2 - 42},{y_gap1} L{rx + CW / 2 + 12},{y_gap1} Q{rx + CW / 2},{y_gap1} {rx + CW / 2},{y_gap1 + 12} '
             f'L{rx + CW / 2},{ry - 3}" stroke="{c["line"]}" stroke-width="2" fill="none" marker-end="url(#a)"/>')
    gates.append((mx + CW / 2 - 30, my + CH + 13))
    lkx, lky = box("lookdev")
    fx, fy = box("finish")
    y_gap2 = ROWS[0] + CH + 52
    o.append(f'<path d="M{lkx + CW / 2},{lky + CH} L{lkx + CW / 2},{y_gap2 - 12} Q{lkx + CW / 2},{y_gap2} '
             f'{lkx + CW / 2 - 12},{y_gap2} L{fx + CW / 2 + 42},{y_gap2} Q{fx + CW / 2 + 30},{y_gap2} {fx + CW / 2 + 30},{y_gap2 + 12} '
             f'L{fx + CW / 2 + 30},{fy - 3}" stroke="{c["line"]}" stroke-width="2" fill="none" marker-end="url(#a)"/>')
    gates.append((lkx + CW / 2, lky + CH + 13))
    # parallel hint
    par = "Lookdev and Rig run in parallel" if lang == "en" else "Лукдев и Риг идут параллельно"
    o.append(f'<text x="{(rx + mx) / 2 + 60}" y="{y_gap1 - 8}" font-family="{FONT}" font-size="12" font-style="italic" '
             f'fill="{c["muted"]}">{par}</text>')

    # cards
    for i, key in enumerate(GRID):
        x, y = box(key)
        title, sub, who = t["stages"][key]
        col = c[GRID[key][2]]
        o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="14" fill="{c["card"]}" stroke="{c["border"]}" filter="url(#s)"/>')
        o.append(f'<rect x="{x}" y="{y + 18}" width="4" height="34" rx="2" fill="{col}"/>')
        o.append(f'<text x="{x + 18}" y="{y + 30}" font-family="{MONO}" font-size="12" font-weight="600" '
                 f'fill="{col}">{i:02d}</text>')
        size = 19 if len(title) <= 12 else 17
        o.append(f'<text x="{x + 18}" y="{y + 52}" font-family="{FONT}" font-size="{size}" font-weight="700" '
                 f'fill="{c["text"]}">{escape(title)}</text>')
        max_chars = int((CW - 32) / (13 * (0.6 if lang == "ru" else 0.55)))
        for j, line in enumerate(lines_for(sub, max_chars)[:2]):
            o.append(f'<text x="{x + 18}" y="{y + 74 + j * 17}" font-family="{FONT}" font-size="13" '
                     f'fill="{c["muted"]}">{escape(line)}</text>')
        pw = min(CW - 30, text_width(who, 12, lang) + 30)
        py = y + CH - 30
        o.append(f'<rect x="{x + 14}" y="{py}" width="{pw:.0f}" height="20" rx="10" fill="{col}" fill-opacity="0.13"/>')
        o.append(f'<circle cx="{x + 25}" cy="{py + 10}" r="3.5" fill="{col}"/>')
        o.append(f'<text x="{x + 34}" y="{py + 14.3}" font-family="{FONT}" font-size="12" font-weight="600" '
                 f'fill="{col}">{escape(who)}</text>')

    for gx, gy in gates:
        o.append(diamond(gx, gy, c))
    fnx, fny = box("final")

    # return loop under row 2
    ry2 = ROWS[1] + CH + 30
    o.append(f'<path d="M{fnx + CW / 2},{fny + CH} L{fnx + CW / 2},{ry2} L{COLS[0] + 40},{ry2} L{COLS[0] + 40},{ROWS[1] + CH + 4}" '
             f'stroke="{c["ret"]}" stroke-width="2" stroke-dasharray="6 5" fill="none" marker-end="url(#r)"/>')
    label_w = text_width(t["back"], 12.5, lang) + 24
    lxm = (COLS[0] + 40 + fnx + CW / 2) / 2 - label_w / 2
    o.append(f'<rect x="{lxm:.0f}" y="{ry2 - 12}" width="{label_w:.0f}" height="24" rx="12" fill="{c["bg"]}"/>')
    o.append(f'<text x="{lxm + 12:.0f}" y="{ry2 + 4.5}" font-family="{FONT}" font-size="12.5" font-weight="600" '
             f'fill="{c["ret"]}">↺ {escape(t["back"])}</text>')
    gw = text_width(t["gate"], 12.5, lang)
    gx0 = W / 2 - gw / 2
    o.append(diamond(gx0 - 12, H - 20.5, c, r=5))
    o.append(f'<text x="{gx0:.0f}" y="{H - 16}" font-family="{FONT}" font-size="12.5" '
             f'fill="{c["muted"]}">{escape(t["gate"])}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    for lang in TEXT:
        for theme in THEMES:
            (OUT / f"pipeline-{lang}-{theme}.svg").write_text(render(lang, theme))
