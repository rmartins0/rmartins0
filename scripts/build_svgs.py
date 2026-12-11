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

# Rows of stat cards. Day-job numbers are rounded aggregate counts only
# (no repo, project or customer detail); open-source numbers are public.
STATS = [
    ("day job · private repos · since 2025", [
        ("16k+", "commits", "green"),
        ("3.9k+", "PRs merged", "accent"),
        ("5k+", "PRs reviewed", "purple"),
        ("860+", "tickets filed", "yellow"),
        ("440+", "tickets closed", "pink"),
    ]),
    ("open source · public", [
        ("13", "upstream issues closed", "green"),
        ("11", "open-source projects", "accent"),
        ("2", "minimal repros", "purple"),
        ("2", "upstream PRs open", "pink"),
    ]),
]

HOURS = [0.9, 0.4, 0.2, 0.3, 0.5, 0.7, 0.3, 0.8, 2.8, 7.4, 10.2, 8.6, 7.8, 8.3,
         8.7, 8.6, 8.7, 6.9, 5.8, 4.3, 3.4, 2.5, 1.3, 0.7]  # % of commits per hour


# AI usage, aggregate only. Share = commits carrying an AI co-author trailer.
AI_SHARE = [("Q1", 0), ("Q2", 0), ("Q3", 0), ("Q4", 0), ("Q1", 0), ("Q2", 18), ("Q3", 32), ("Q4", 52)]
AI_YEARS = [("2025", 0, 4), ("2026", 4, 8)]
AI_STATS = [("2.8k+", "AI-assisted commits"), ("490+", "Claude Code sessions"), ("430+", "Codex threads")]
AI_TOOLS = [("Claude Code", "pink"), ("Claude", "pink"), ("Codex", "green"), ("ChatGPT", "green"),
            ("GitHub Copilot", "accent"), ("Copilot CLI", "accent"), ("Microsoft Copilot", "accent"),
            ("Google Gemini", "purple"), ("Cursor", "yellow"), ("Windsurf", "yellow"),
            ("MCP servers", "purple"), ("custom agents + skills", "purple")]


def ai(t):
    w, h = 860, 330
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="AI-first: share of commits with an AI co-author grew from 0% in 2025 to 52% in Q4 2026. Tools: '
           + escape(", ".join(n for n, _ in AI_TOOLS)) + '">',
           f'<style>text{{font-family:{FONT}}}'
           '.b{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) forwards}'
           '@keyframes grow{to{transform:scaleY(1)}}'
           '.f{opacity:0;animation:fade .4s forwards}@keyframes fade{to{opacity:1}}</style>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<text x="24" y="30" font-size="14" font-weight="700" fill="{t["text"]}">AI-first, measured</text>',
           f'<text x="24" y="50" font-size="12" fill="{t["muted"]}">share of my commits with an AI co-author, by quarter</text>']
    left, base, bw, gap, top = 34, 232, 34, 10, 72
    for i, (q, v) in enumerate(AI_SHARE):
        x = left + i * (bw + gap)
        bh = max(3, (base - top) * v / 60)
        c = t["pink"] if i == len(AI_SHARE) - 1 else t["purple"]
        out.append(f'<rect class="b" style="animation-delay:{0.1*i:.2f}s" x="{x}" y="{base-bh:.1f}" width="{bw}" height="{bh:.1f}" rx="5" fill="{c}"/>')
        if v:
            out.append(f'<text class="f" style="animation-delay:{0.9+0.1*i:.2f}s" x="{x+bw/2}" y="{base-bh-8:.1f}" text-anchor="middle" font-size="12" font-weight="700" fill="{c}">{v}%</text>')
        out.append(f'<text x="{x+bw/2}" y="{base+18}" text-anchor="middle" font-size="11" fill="{t["muted"]}">{q}</text>')
    for year, a, b in AI_YEARS:
        x1, x2 = left + a * (bw + gap), left + (b - 1) * (bw + gap) + bw
        out.append(f'<line x1="{x1}" y1="{base+28}" x2="{x2}" y2="{base+28}" stroke="{t["border"]}"/>')
        out.append(f'<text x="{(x1+x2)/2}" y="{base+44}" text-anchor="middle" font-size="11" fill="{t["muted"]}">{year}</text>')
    # right side: headline stats + tool chips
    rx = 420
    for i, (val, label) in enumerate(AI_STATS):
        x = rx + i * 150
        out.append(f'<g class="f" style="animation-delay:{0.3+0.15*i:.2f}s"><text x="{x}" y="96" font-size="24" font-weight="700" fill="{t["green"]}">{escape(val)}</text>'
                   f'<text x="{x}" y="116" font-size="11" fill="{t["muted"]}">{escape(label)}</text></g>')
    cx, cy = rx, 146
    for i, (name, color) in enumerate(AI_TOOLS):
        cwid = len(name) * 7.2 + 26
        if cx + cwid > w - 24:
            cx, cy = rx, cy + 34
        out.append(f'<g class="f" style="animation-delay:{0.8+0.08*i:.2f}s">'
                   f'<rect x="{cx:.1f}" y="{cy}" width="{cwid:.1f}" height="26" rx="13" fill="{t["bg"]}" stroke="{t["border"]}"/>'
                   f'<circle cx="{cx+13:.1f}" cy="{cy+13}" r="4" fill="{t[color]}"/>'
                   f'<text x="{cx+22:.1f}" y="{cy+17.5}" font-size="12" fill="{t["text"]}">{escape(name)}</text></g>')
        cx += cwid + 8
    out.append(f'<text x="24" y="{h-14}" font-size="11" fill="{t["muted"]}">aggregate counts; trailers only became a habit in 2026, so earlier AI use is under-counted</text>')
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
    ("out", [("up since 2025", "text"), (" · ", "muted"), ("16k+ commits", "green"), (" · ", "muted"),
             ("3.9k+ PRs merged", "accent"), (" · ", "muted"), ("860+ tickets", "yellow"), (" · ", "muted"),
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
    gap, ch, head, w = 12, 104, 26, 850
    rowh = head + ch + 16
    h = rowh * len(STATS)
    label = "; ".join(title + ": " + ", ".join(f"{v} {l}" for v, l, _ in cards) for title, cards in STATS)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="'
           + escape(label) + '">',
           f'<style>text{{font-family:{FONT}}}'
           '.c{opacity:0;animation:up .6s cubic-bezier(.2,.8,.2,1) forwards}'
           '@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}</style>']
    for r, (title, cards) in enumerate(STATS):
        y0 = r * rowh
        out.append(f'<text x="2" y="{y0+16}" font-size="12" fill="{t["muted"]}">{escape(title)}</text>')
        y = y0 + head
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


for name, fn in [("hero", hero), ("stats", stats), ("ai", ai), ("clock", clock)]:
    for theme, colors in THEMES.items():
        (OUT / f"{name}-{theme}.svg").write_text(fn(colors), encoding="utf-8")
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
