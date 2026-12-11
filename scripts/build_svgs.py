"""Generate the animated SVG cards for the profile README.

Run: python3 scripts/build_svgs.py  (writes into assets/)
Only public or aggregate data goes in here: STATS are public GitHub activity
plus rounded day-job totals, HOURS is a relative (percent) commit-time profile with no totals.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": dict(bg="#0d1117", card="#161b22", border="#30363d", text="#e6edf3",
                 muted="#8b949e", accent="#58a6ff", green="#3fb950", pink="#f778ba",
                 yellow="#d29922", purple="#bc8cff"),
    "light": dict(bg="#ffffff", card="#f6f8fa", border="#d0d7de", text="#1f2328",
                  muted="#59636e", accent="#0969da", green="#1a7f37", pink="#bf3989",
                  yellow="#9a6700", purple="#8250df"),
}

# Stat cards, one combined grid (rows of five). Rounded aggregate counts only.
STATS = [
    ("", [
        ("16k+", "commits", "green"),
        ("3.9k+", "PRs merged", "accent"),
        ("5k+", "PRs reviewed", "purple"),
        ("860+", "tickets filed", "yellow"),
        ("440+", "tickets closed", "pink"),
    ]),
    ("", [
        ("15+", "languages", "pink"),
        ("2.8k+", "AI-assisted commits", "purple"),
        ("13", "OSS issues closed", "green"),
        ("11", "OSS projects", "accent"),
        ("2", "upstream PRs open", "yellow"),
    ]),
]

HOURS = [0.9, 0.4, 0.2, 0.3, 0.5, 0.7, 0.3, 0.8, 2.8, 7.4, 10.2, 8.6, 7.8, 8.3,
         8.7, 8.6, 8.7, 6.9, 5.8, 4.3, 3.4, 2.5, 1.3, 0.7]  # % of commits per hour


# AI usage, aggregate only.
AI_STATS = [("490+", "Claude Code sessions"), ("430+", "Codex threads")]
# AI-co-authored commits by assistant (rounded counts; no overlap between them)
AI_MIX = [("Claude", 1334, "pink"), ("GitHub Copilot", 914, "accent"), ("Codex", 588, "green")]
AI_TOTAL = "2.8k+"
AI_TOOLS = [("Claude Code", "pink"), ("Claude", "pink"), ("Codex", "green"), ("ChatGPT", "green"),
            ("GitHub Copilot", "accent"), ("Copilot CLI", "accent"), ("Microsoft Copilot", "accent"),
            ("Google Gemini", "purple"), ("Cursor", "yellow"), ("Windsurf", "yellow"),
            ("MCP servers", "purple"), ("custom agents + skills", "purple")]


def ai(t):
    import math
    w = 860
    cxd, cyd, r, sw = 130, 150, 70, 24
    circ = 2 * math.pi * r
    total = sum(n for _, n, _ in AI_MIX)
    # chip layout first, to size the card
    chips, cx, cy = [], 24, 270
    for name, color in AI_TOOLS:
        cwid = len(name) * 7.2 + 26
        if cx + cwid > w - 24:
            cx, cy = 24, cy + 36
        chips.append((cx, cy, cwid, name, color))
        cx += cwid + 8
    h = cy + 26 + 24
    label = (f"AI-first: {AI_TOTAL} AI-assisted commits, by assistant: "
             + ", ".join(f"{n} {round(100*v/total)}%" for n, v, _ in AI_MIX) + "; "
             + ", ".join(f"{v} {l}" for v, l in AI_STATS) + ". Tools: " + ", ".join(n for n, _ in AI_TOOLS))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">',
           f'<style>text{{font-family:{FONT}}}'
           '.f{opacity:0;animation:fade .4s forwards}@keyframes fade{to{opacity:1}}</style>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<text x="24" y="34" font-size="14" font-weight="700" fill="{t["text"]}">my AI crew</text>',
           f'<text x="{w-24}" y="34" text-anchor="end" font-size="12" fill="{t["muted"]}">who co-authors my commits</text>',
           f'<circle cx="{cxd}" cy="{cyd}" r="{r}" fill="none" stroke="{t["bg"]}" stroke-width="{sw}"/>']
    start, begin = 0.0, 0.2
    for i, (name, n, color) in enumerate(AI_MIX):
        seg = circ * n / total
        gapw = 3
        dur = 0.5 * n / total + 0.2
        out.append(f'<circle cx="{cxd}" cy="{cyd}" r="{r}" fill="none" stroke="{t[color]}" stroke-width="{sw}" '
                   f'stroke-dasharray="0 {circ:.1f}" stroke-dashoffset="{-start:.1f}" transform="rotate(-90 {cxd} {cyd})">'
                   f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{seg-gapw:.1f} {circ:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" fill="freeze"/></circle>')
        start += seg
        begin += dur
    out.append(f'<text x="{cxd}" y="{cyd-2}" text-anchor="middle" font-size="26" font-weight="700" fill="{t["text"]}">{AI_TOTAL}</text>'
               f'<text x="{cxd}" y="{cyd+20}" text-anchor="middle" font-size="11" fill="{t["muted"]}">AI-assisted</text>'
               f'<text x="{cxd}" y="{cyd+34}" text-anchor="middle" font-size="11" fill="{t["muted"]}">commits</text>')
    lx, ly = 260, 108
    for i, (name, n, color) in enumerate(AI_MIX):
        y = ly + i * 36
        out.append(f'<g class="f" style="animation-delay:{0.4+0.2*i:.2f}s">'
                   f'<rect x="{lx}" y="{y-12}" width="14" height="14" rx="3" fill="{t[color]}"/>'
                   f'<text x="{lx+24}" y="{y}" font-size="14" fill="{t["text"]}">{escape(name)}</text>'
                   f'<text x="{lx+190}" y="{y}" text-anchor="end" font-size="14" font-weight="700" fill="{t[color]}">{round(100*n/total)}%</text></g>')
    for i, (val, lab) in enumerate(AI_STATS):
        x = 520 + i * 170
        out.append(f'<g class="f" style="animation-delay:{1.0+0.15*i:.2f}s"><text x="{x}" y="140" font-size="28" font-weight="700" fill="{t["purple"]}">{escape(val)}</text>'
                   f'<text x="{x}" y="162" font-size="12" fill="{t["muted"]}">{escape(lab)}</text></g>')
    out.append(f'<line x1="24" y1="248" x2="{w-24}" y2="248" stroke="{t["border"]}"/>')
    for i, (cx, cy, cwid, name, color) in enumerate(chips):
        out.append(f'<g class="f" style="animation-delay:{1.2+0.06*i:.2f}s">'
                   f'<rect x="{cx:.1f}" y="{cy}" width="{cwid:.1f}" height="26" rx="13" fill="{t["bg"]}" stroke="{t["border"]}"/>'
                   f'<circle cx="{cx+13:.1f}" cy="{cy+13}" r="4" fill="{t[color]}"/>'
                   f'<text x="{cx+22:.1f}" y="{cy+17.5}" font-size="12" fill="{t["text"]}">{escape(name)}</text></g>')
    out.append("</svg>")
    return "\n".join(out)


HERO = [
    ("cmd", "whoami"),
    ("out", [("Renan Martins", "text"), (" · ", "muted"), ("Senior Software Engineer", "pink"), (" · ", "muted"),
             ("Tech Lead", "accent"), (" · ", "muted"), ("Architect", "purple"), (" · ", "muted"), ("AI Orchestrator", "green")]),
    ("cmd", "cat now.txt"),
    ("out", [("AI-first polyglot, full stack: if it compiles (or interprets), I ship it", "text")]),
    ("cmd", 'claude "why is this test flaky?"'),
    ("spin", "thinking"),
    ("out", [("✓ ", "green"), ("reproduced it: fails 1 run in 40", "text")]),
    ("out", [("✓ ", "green"), ("root cause: cleanup races the next test", "text")]),
    ("out", [("✓ ", "green"), ("fix + regression test, PR opened, CI green", "text")]),
    ("cmd", "uptime"),
    ("out", [("up since 2015", "text"), (" · ", "muted"), ("UCLA EE", "accent"), (" · ", "muted"),
             ("16k+ commits", "green"), (" · ", "muted"), ("860+ tickets", "yellow"), (" · ", "muted"),
             ("15+ languages", "pink")]),
    ("cmd", "sudo make me a sandwich"),
    ("out", [("rmartins0 is not in the sudoers file. This incident will be reported.", "yellow")]),
]


def hero(t):
    fs, lh = 15, 25
    cw = fs * 0.6
    w = 860
    h = 60 + lh * (sum(1 for k, _ in HERO if k != "spin") + 1) + 14
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Terminal: Renan Martins, Senior Software Engineer, Tech Lead, Architect, AI Orchestrator">',
           f'<style>text{{font-family:{FONT};font-size:{fs}px}}'
           '@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1s step-end infinite}</style>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<path d="M1 13a12 12 0 0 1 12-12h{w-26}a12 12 0 0 1 12 12v23H1z" fill="{t["bg"]}"/>',
           f'<line x1="1" y1="36" x2="{w-1}" y2="36" stroke="{t["border"]}"/>',
           '<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>',
           f'<text x="{w/2}" y="23" text-anchor="middle" fill="{t["muted"]}" font-size="12">~/rmartins0 — zsh</text>']
    t0, y = 0.4, 64

    def show(at):
        return f'<animate attributeName="opacity" values="0;1" dur="0.01s" begin="{at:.2f}s" fill="freeze"/>'

    for i, (kind, body) in enumerate(HERO):
        if kind == "cmd":
            text = "$ " + body
            n = len(text)
            vals = ";".join(["0"] + [f"{k * cw + (cw if k == n else 0):.1f}" for k in range(2, n + 1)])
            dur = (n - 2) * 0.05
            out.append(f'<clipPath id="c{i}"><rect x="24" y="{y-fs}" height="{fs+6}" width="0">'
                       f'<animate attributeName="width" values="{vals}" dur="{dur:.2f}s" begin="{t0:.2f}s" fill="freeze" calcMode="discrete"/></rect></clipPath>')
            out.append(f'<text x="24" y="{y}" clip-path="url(#c{i})" xml:space="preserve">'
                       f'<tspan fill="{t["green"]}">$ </tspan><tspan fill="{t["accent"]}">{escape(body)}</tspan></text>')
            t0 += dur + 0.3
            y += lh
        elif kind == "spin":
            # ASCII spinner shown for ~1.6s on the line where the first result will appear
            frames, step, turns = "|/-\\", 0.1, 4
            total = len(frames) * step * turns
            for f_i, ch in enumerate(frames):
                vals = ";".join("1" if k == f_i else "0" for k in range(len(frames)))
                out.append(f'<text x="24" y="{y}" fill="{t["purple"]}" opacity="0">{escape(ch)} <tspan fill="{t["muted"]}">{escape(body)}…</tspan>'
                           f'<animate attributeName="opacity" values="{vals};0" keyTimes="0;' + ";".join(f"{(k+1)/len(frames):.2f}" for k in range(len(frames) - 1)) + ';1" calcMode="discrete" dur="{len(frames)*step:.2f}s" begin="{t0:.2f}s" repeatCount="{turns}"/></text>')
            t0 += total
        else:
            spans = "".join(f'<tspan fill="{t[c]}">{escape(x)}</tspan>' for x, c in body)
            out.append(f'<text x="24" y="{y}" opacity="0" xml:space="preserve">{spans}{show(t0)}</text>')
            t0 += 0.35
            y += lh
            nxt = HERO[i + 1][0] if i + 1 < len(HERO) else None
            if nxt == "cmd" or nxt is None:
                t0 += 0.5
    out.append(f'<g opacity="0">{show(t0)}'
               f'<text x="24" y="{y}" fill="{t["green"]}">$ </text>'
               f'<rect class="cur" x="{24+2*cw:.1f}" y="{y-fs+2}" width="{cw:.1f}" height="{fs+2}" fill="{t["text"]}"/></g>')
    out.append("</svg>")
    return "\n".join(out)


def stats(t):
    gap, ch, w = 12, 104, 850
    rowh = ch + 14
    h = rowh * len(STATS)
    label = ", ".join(f"{v} {l}" for _, cards in STATS for v, l, _ in cards)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="'
           + escape(label) + '">',
           f'<style>text{{font-family:{FONT}}}'
           '.c{opacity:0;animation:up .6s cubic-bezier(.2,.8,.2,1) forwards}'
           '@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}</style>']
    for r, (title, cards) in enumerate(STATS):
        y0 = r * rowh
        y = y0 + 1
        n = len(cards)
        cw_ = (w - 2 - (n - 1) * gap) / n
        for i, (val, label, color) in enumerate(cards):
            x = 1 + i * (cw_ + gap)
            out.append(f'<g class="c" style="animation-delay:{0.15*i + 0.6*r:.2f}s">'
                       f'<rect x="{x}" y="{y}" width="{cw_}" height="{ch}" rx="10" fill="{t["card"]}" stroke="{t["border"]}"/>'
                       f'<rect x="{x}" y="{y}" width="{cw_}" height="4" rx="2" fill="{t[color]}"/>'
                       f'<text x="{x+cw_/2}" y="{y+57}" text-anchor="middle" font-size="30" font-weight="700" fill="{t[color]}">{escape(val)}</text>'
                       f'<text x="{x+cw_/2}" y="{y+83}" text-anchor="middle" font-size="13" fill="{t["muted"]}">{escape(label)}</text></g>')
    out.append("</svg>")
    return "\n".join(out)


def clock(t):
    w, h = 860, 230
    left, base, bw, gap, top = 40, 170, 26, 6, 40
    peak = max(HOURS)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Commits by hour of day, peak at 10:00">',
           f'<style>text{{font-family:{FONT}}}'
           '.b{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) forwards}'
           '@keyframes grow{to{transform:scaleY(1)}}'
           '.p{opacity:0;animation:fade .5s 1.8s forwards}@keyframes fade{to{opacity:1}}</style>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<text x="24" y="28" font-size="14" font-weight="700" fill="{t["text"]}">commits by hour of day</text>',
           f'<text x="{w-24}" y="28" text-anchor="end" font-size="12" fill="{t["muted"]}">share of my commits · local time</text>']
    for i, v in enumerate(HOURS):
        x = left + i * (bw + gap)
        bh = max(2, (base - top - 10) * v / peak)
        is_peak = v == peak
        night = i < 7 or i >= 22
        fill = t["pink"] if is_peak else (t["purple"] if night else t["accent"])
        out.append(f'<rect class="b" style="animation-delay:{0.04*i:.2f}s" x="{x}" y="{base-bh:.1f}" width="{bw}" height="{bh:.1f}" rx="4" fill="{fill}" opacity="{1 if is_peak else 0.85}"><title>{i:02d}:00 — {v}% of commits</title></rect>')
        if i % 3 == 0:
            out.append(f'<text x="{x+bw/2}" y="{base+18}" text-anchor="middle" font-size="11" fill="{t["muted"]}">{i:02d}</text>')
        if is_peak:
            out.append(f'<g class="p"><text x="{x+bw/2}" y="{base-bh-10:.1f}" text-anchor="middle" font-size="12" font-weight="700" fill="{t["pink"]}">10:00 ☕ peak</text></g>')
    out.append(f'<text x="24" y="{h-16}" font-size="12" fill="{t["muted"]}">'
               f'<tspan fill="{t["purple"]}">■</tspan> night owl hours (22–06): 5% · '
               f'<tspan fill="{t["accent"]}">■</tspan> Mon–Fri: 97% · weekends: 3% (work-life balance is a feature, not a bug)</text>')
    out.append("</svg>")
    return "\n".join(out)


import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from battle import battle  # noqa: E402

for theme in THEMES:
    (OUT / f"battle-{theme}.svg").write_text(battle(), encoding="utf-8")

for name, fn in [("hero", hero), ("stats", stats), ("ai", ai), ("clock", clock)]:
    for theme, colors in THEMES.items():
        (OUT / f"{name}-{theme}.svg").write_text(fn(colors), encoding="utf-8")
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
