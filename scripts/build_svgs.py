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


def hero(t):
    w, h, fs = 860, 280, 15
    cw = fs * 0.6
    lines = [
        ("$ ", "whoami", "accent"),
        ("", "Renan Martins · software engineer", "text"),
        ("$ ", "cat now.txt", "accent"),
        ("", "full-stack TypeScript, some Go, and a lot of cloud plumbing", "text"),
        ("$ ", "gh search issues --author=@me --state=closed | wc -l", "accent"),
        ("", "13   # upstream bugs reported, all closed", "green"),
    ]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Terminal: Renan Martins, software engineer">',
           f'<style>text{{font-family:{FONT};font-size:{fs}px}}'
           '@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1s step-end infinite}</style>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<path d="M1 13a12 12 0 0 1 12-12h{w-26}a12 12 0 0 1 12 12v23H1z" fill="{t["bg"]}"/>',
           f'<line x1="1" y1="36" x2="{w-1}" y2="36" stroke="{t["border"]}"/>',
           '<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>',
           f'<text x="{w/2}" y="23" text-anchor="middle" fill="{t["muted"]}" font-size="12">~/rmartins0 — zsh</text>']
    t0, y = 0.4, 68
    for i, (prompt, body, color) in enumerate(lines):
        full = prompt + body
        typed = color == "accent"  # commands get typed, output appears at once
        n = len(full)
        dur = n * 0.045 if typed else 0.01
        steps = range(n + 1) if typed else [n]
        vals = ";".join(["0"] + [f"{k * cw + (cw if k == n else 0):.1f}" for k in steps])
        out.append(f'<clipPath id="c{i}"><rect x="24" y="{y-fs}" height="{fs+6}" width="0">'
                   f'<animate attributeName="width" values="{vals}" dur="{max(dur,0.01):.2f}s" begin="{t0:.2f}s" fill="freeze" calcMode="discrete"/></rect></clipPath>')
        spans = (f'<tspan fill="{t["green"]}">{escape(prompt)}</tspan>' if prompt else "") + \
                f'<tspan fill="{t[color]}">{escape(body)}</tspan>'
        out.append(f'<text x="24" y="{y}" clip-path="url(#c{i})" xml:space="preserve">{spans}</text>')
        t0 += dur + (0.35 if typed else 0.5)
        y += 28 if not typed or i == 0 else 26
        if not typed:
            y += 6
    out.append(f'<g opacity="0"><animate attributeName="opacity" to="1" begin="{t0:.2f}s" dur="0.01s" fill="freeze"/>'
               f'<text x="24" y="{y}" fill="{t["green"]}">$ </text>'
               f'<rect class="cur" x="{24+2*cw:.1f}" y="{y-fs+2}" width="{cw:.1f}" height="{fs+2}" fill="{t["text"]}"/></g>')
    out.append("</svg>")
    return "\n".join(out)


def stats(t):
    n = len(STATS[0][1])
    gap, cw_, ch, head = 12, 203, 104, 26
    w = n * cw_ + (n - 1) * gap + 2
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
        for i, (val, label, color) in enumerate(cards):
            x = 1 + i * (cw_ + gap)
            out.append(f'<g class="c" style="animation-delay:{0.15*(i + r*n):.2f}s">'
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


for name, fn in [("hero", hero), ("stats", stats), ("clock", clock)]:
    for theme, colors in THEMES.items():
        (OUT / f"{name}-{theme}.svg").write_text(fn(colors), encoding="utf-8")
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
