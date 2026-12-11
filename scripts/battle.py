"""Self-playing JRPG-style battle, rendered as one looping animated SVG.

Run via build_svgs.py. Everything is SMIL on a shared cycle so it loops in sync.
"""

from xml.sax.saxutils import escape

T = 20.0  # cycle length, seconds
W, H = 860, 384
FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

# ---------- pixel sprites (all original) ----------
HERO = [  # faces right; mirrored to face left
    "....HHHH....",
    "...HHHHHH...",
    "..HHHHHHHH..",
    "..HHSSSSHH..",
    "..HSESSESH..",
    "...SSSSSS...",
    "....SSSS....",
    "..BBBBBB....",
    ".BBBBBBBB.W.",
    "SBBYBBBBBSW.",
    "..BBBBBB..W.",
    "..BBBBBB..G.",
    "..PP..PP....",
    "..PP..PP....",
    "..KK..KK....",
]
HERO_C = dict(H="#4b3b8f", S="#f3c89a", E="#1f2328", B="#2f81f7", Y="#f2cc60", W="#e6edf3",
              G="#d29922", P="#30363d", K="#7a4e2d")

BUG = [
    "..A......A..",
    "...A....A...",
    "....RRRR....",
    "..RRRRRRRR..",
    ".RRWRRRRWRR.",
    "LRRRDRRDRRRL",
    ".RRRRRRRRRR.",
    "LRRDRRRRDRRL",
    "..RRRRRRRR..",
    ".L..L..L..L.",
]
BUG_C = dict(A="#8b949e", R="#f85149", W="#ffffff", D="#8e1519", L="#6e7681")

MONO = [
    "MMMMMMMMMMMM",
    "MmmmmmmmmmmM",
    "MmMMMMMMMMmM",
    "MmMRRMMRRMmM",
    "MmMMMMMMMMmM",
    "MmMMXXXXMMmM",
    "MmMMMMMMMMmM",
    "MmMmMMMMmMmM",
    "MmMMMcMMMMmM",
    "MmMMMMcMMMmM",
    "MmMMMMMcMMmM",
    "MmMMMMMMMMmM",
    "MmmmmmmmmmmM",
    "MMMMMMMMMMMM",
]
MONO_C = dict(M="#6e7681", m="#484f58", R="#ff7b72", X="#1f2328", c="#30363d")

BLOB = [
    "....VVVVVV......",
    "..VVVVVVVVVVVV..",
    ".VVWEVVVVVVWEVV.",
    "VVVWWVVVVVVWWVVV",
    "VVVVVVVVVVVVVVVV",
    "VVV<<<VVVV>>>VVV",
    "VVVVVVVVVVVVVVVV",
    ".VVVVVVVVVVVVVV.",
    "..VV..VVVV..VV..",
]
BLOB_C = {"V": "#a371f7", "W": "#ffffff", "E": "#1f2328", "<": "#ffd33d", ">": "#3fb950"}

ORB = [
    "..OOOO..",
    ".OOOOOO.",
    "OOWOOWOO",
    "OOEOOEOO",
    "OOOOOOOO",
    ".OOkkOO.",
    "..OOOO..",
]


def sprite(rows, colors, x, y, px, mirror=False):
    out = []
    for r, row in enumerate(rows):
        if mirror:
            row = row[::-1]
        for c, ch in enumerate(row):
            if ch in colors:
                out.append(f'<rect x="{x + c * px}" y="{y + r * px}" width="{px}" height="{px}" fill="{colors[ch]}"/>')
    return "".join(out)


# ---------- animation helpers ----------
def kt(pts):
    """pts: [(t, value)] -> (values, keyTimes) spanning the whole cycle."""
    pts = sorted(pts, key=lambda p: p[0])
    if pts[0][0] > 0:
        pts = [(0.0, pts[0][1])] + pts
    if pts[-1][0] < T:
        pts = pts + [(T, pts[-1][1])]
    vals = ";".join(str(v) for _, v in pts)
    keys = ";".join(f"{min(t / T, 1):.4f}" for t, _ in pts)
    return vals, keys


def anim(attr, pts, mode="linear"):
    v, k = kt(pts)
    return f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" dur="{T}s" repeatCount="indefinite" calcMode="{mode}"/>'


def move(pts):
    v, k = kt(pts)
    return f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" dur="{T}s" repeatCount="indefinite"/>'


def window(t_on, t_off):
    """Discrete visibility between t_on and t_off."""
    return anim("opacity", [(0, 0), (t_on, 1), (t_off, 0)], "discrete")


# ---------- the fight ----------
ENEMIES = {
    "mono": dict(name="Legacy Monolith", rows=MONO, colors=MONO_C, x=60, y=78, px=6, hp=13000),
    "bug": dict(name="Flaky Test", rows=BUG, colors=BUG_C, x=190, y=160, px=5, hp=999),
    "blob": dict(name="Merge Conflict", rows=BLOB, colors=BLOB_C, x=240, y=62, px=5, hp=1152),
}
PARTY = {
    "renan": dict(name="Renan", x=600, y=104, hp=999, mp=420),
    "claude": dict(name="Claude", x=715, y=62, color="#d97757", hp=870, mp=999),
    "codex": dict(name="Codex", x=735, y=142, color="#3fb950", hp=820, mp=760),
    "copilot": dict(name="Copilot", x=700, y=196, color="#58a6ff", hp=800, mp=640),
}

# (start, actor, target, message, damage)
TURNS = [
    (2.2, "claude", "bug", "Claude casts Root Cause!", 999),
    (4.6, "codex", "blob", "Codex casts Test Barrage!", 640),
    (7.0, "blob", "renan", "Merge Conflict uses Rebase Storm!", 120),
    (9.4, "copilot", "blob", "Copilot uses Autocomplete!", 512),
    (11.8, "renan", "mono", "Renan uses Refactor Slash! It's super effective!", 4096),
    (14.2, "renan", "mono", "Limit break: Renan unleashes SHIP IT!", 8904),
]
VICTORY = 16.6


def box(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#win)" stroke="#e6edf3" stroke-width="3"/>'
            f'<rect x="{x+5}" y="{y+5}" width="{w-10}" height="{h-10}" rx="5" fill="none" stroke="#9db4ff" stroke-opacity=".35"/>')


def battle():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         'aria-label="Self-playing JRPG-style battle: Renan and AI allies Claude, Codex and Copilot defeat Flaky Test, Merge Conflict and Legacy Monolith, then win.">',
         f'<style>text{{font-family:{FONT};font-weight:700}}</style>',
         '<defs>'
         '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140c2e"/><stop offset=".7" stop-color="#2b1d5c"/><stop offset="1" stop-color="#3d2a6b"/></linearGradient>'
         '<linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a4bb8"/><stop offset="1" stop-color="#0c1a5c"/></linearGradient>'
         '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b0"/><stop offset="1" stop-color="#f2a900"/></linearGradient>'
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
         '</defs>',
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    # stars + moon + ground
    import random
    rnd = random.Random(7)
    for _ in range(40):
        sx, sy, r = rnd.randint(0, W), rnd.randint(0, 170), rnd.choice([1, 1, 1.5, 2])
        d = rnd.uniform(1.5, 4)
        o.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#ffffff" opacity=".7">'
                 f'<animate attributeName="opacity" values=".2;.9;.2" dur="{d:.1f}s" repeatCount="indefinite"/></circle>')
    o.append('<circle cx="470" cy="56" r="40" fill="#f5e6b8" opacity=".08"/><circle cx="470" cy="56" r="24" fill="#f5e6b8" opacity=".95"/><circle cx="462" cy="50" r="5" fill="#e0cf98"/><circle cx="478" cy="64" r="3.5" fill="#e0cf98"/>')
    o.append('<path d="M0 238 Q 215 214 430 232 T 860 226 V 260 H 0 Z" fill="#1d3b2a"/>'
             '<path d="M0 248 Q 215 230 430 244 T 860 240 V 260 H 0 Z" fill="#14281d"/>')

    # where each combatant's centre is (for effects)
    centre = {}
    for k, e in ENEMIES.items():
        centre[k] = (e["x"] + len(e["rows"][0]) * e["px"] / 2, e["y"] + len(e["rows"]) * e["px"] / 2, e["y"])
    centre["renan"] = (PARTY["renan"]["x"] + 24, PARTY["renan"]["y"] + 30, PARTY["renan"]["y"])
    for k in ("claude", "codex", "copilot"):
        p = PARTY[k]
        centre[k] = (p["x"] + 20, p["y"] + 17, p["y"])

    # damage taken per target over time, for flashes and deaths
    hits = {}
    for (t0, actor, target, msg, dmg) in TURNS:
        hits.setdefault(target, []).append((t0 + 0.5, dmg))

    def flash(target):
        pts = [(0, 1)]
        for t, _ in hits.get(target, []):
            pts += [(t - 0.01, 1), (t, 0.15), (t + 0.1, 1), (t + 0.2, 0.15), (t + 0.3, 1)]
        return anim("opacity", pts) if len(pts) > 1 else ""

    def death(target, hp):
        total = 0
        for t, d in hits.get(target, []):
            total += d
            if total >= hp:
                return anim("opacity", [(0, 1), (t + 0.7, 1), (t + 1.3, 0), (T - 0.4, 0), (T - 0.05, 1)])
        return ""

    def hp_bar(x, y, w, target, hp, color):
        pts, cur = [(0, w)], hp
        for t, d in hits.get(target, []):
            cur = max(cur - d, 0)
            pts += [(t + 0.15, pts[-1][1]), (t + 0.6, round(w * cur / hp, 1))]
        pts += [(T - 0.3, pts[-1][1]), (T - 0.05, w)]
        return (f'<rect x="{x}" y="{y}" width="{w}" height="5" rx="2" fill="#0d1117" opacity=".8"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="5" rx="2" fill="{color}">{anim("width", pts)}</rect>')

    actor_turns = {}
    for (t0, actor, *_r) in TURNS:
        actor_turns.setdefault(actor, []).append(t0)

    def lunges(actor):
        ts = actor_turns.get(actor, [])
        if not ts:
            return ""
        dx = -22 if actor in PARTY else 22
        pts = [(0, "0,0")]
        for t0 in ts:
            pts += [(t0, "0,0"), (t0 + 0.25, f"{dx},0"), (t0 + 0.6, f"{dx},0"), (t0 + 0.85, "0,0")]
        return move(pts)

    # enemies
    for k, e in ENEMIES.items():
        w = len(e["rows"][0]) * e["px"]
        bob = f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-3;0,0" dur="{1.6 + len(k)*0.2:.1f}s" repeatCount="indefinite"/>'
        o.append(f'<g>{death(k, e["hp"])}<g>{flash(k)}<g>{lunges(k)}<g>{bob}'
                 f'{sprite(e["rows"], e["colors"], e["x"], e["y"], e["px"])}</g></g></g>'
                 f'<ellipse cx="{e["x"] + w/2}" cy="{e["y"] + len(e["rows"])*e["px"] + 6}" rx="{w/2.4:.0f}" ry="5" fill="#000" opacity=".3"/>'
                 f'{hp_bar(e["x"], e["y"] + len(e["rows"])*e["px"] + 14, w, k, e["hp"], "#f85149")}</g>')

    # party
    rn = PARTY["renan"]
    o.append(f'<g>{flash("renan")}<g>{lunges("renan")}<g>'
             f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-2;0,0" dur="1.2s" repeatCount="indefinite"/>'
             f'{sprite(HERO, HERO_C, rn["x"], rn["y"], 4, mirror=True)}</g></g></g>'
             f'<ellipse cx="{rn["x"]+24}" cy="{rn["y"]+66}" rx="20" ry="5" fill="#000" opacity=".3"/>')
    for k in ("claude", "codex", "copilot"):
        p = PARTY[k]
        colors = dict(O=p["color"], W="#ffffff", E="#1f2328", k="#1f2328")
        o.append(f'<g>{lunges(k)}<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-6;0,0" dur="{1.4 + len(k)*0.15:.2f}s" repeatCount="indefinite"/>'
                 f'<circle cx="{p["x"]+16}" cy="{p["y"]+14}" r="24" fill="{p["color"]}" opacity=".18"/>'
                 f'{sprite(ORB, colors, p["x"], p["y"], 4)}</g></g>')

    # effects per turn
    for i, (t0, actor, target, msg, dmg) in enumerate(TURNS):
        cx, cy, top = centre[target]
        limit = "SHIP IT" in msg
        hit = t0 + 0.45
        # slash / burst
        if actor in PARTY:
            col = "#ffffff" if actor == "renan" else PARTY[actor]["color"]
            o.append(f'<g opacity="0">{anim("opacity", [(0, 0), (hit - 0.05, 0), (hit, 1), (hit + 0.35, 1), (hit + 0.5, 0)])}'
                     f'<line x1="{cx-30}" y1="{cy-30}" x2="{cx+30}" y2="{cy+30}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
                     f'<line x1="{cx+26}" y1="{cy-26}" x2="{cx-26}" y2="{cy+26}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity=".8"/>'
                     + "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="3" fill="#fff3b0"/>' for dx, dy in [(-38, 0), (38, 4), (0, -40), (4, 38)])
                     + '</g>')
        else:
            o.append(f'<g opacity="0">{anim("opacity", [(0, 0), (hit - 0.05, 0), (hit, 1), (hit + 0.35, 1), (hit + 0.5, 0)])}'
                     + "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="#a371f7" opacity=".85"/>' for dx, dy, r in [(-14, -6, 8), (10, 4, 10), (0, -18, 6)])
                     + '</g>')
        # damage number
        dcol = "#ffffff" if target in ENEMIES else "#ff7b72"
        size = 30 if limit else 20
        o.append(f'<text x="{cx}" y="{top - 4}" text-anchor="middle" font-size="{size}" fill="{dcol}" stroke="#0d1117" stroke-width="4" paint-order="stroke" opacity="0">'
                 f'{dmg}{anim("opacity", [(0, 0), (hit + 0.1, 0), (hit + 0.15, 1), (hit + 1.1, 1), (hit + 1.4, 0)])}'
                 f'{move([(0, "0,0"), (hit + 0.1, "0,0"), (hit + 0.4, "0,-18"), (hit + 1.4, "0,-24"), (T, "0,0")])}</text>')
        if limit:
            o.append(f'<rect width="{W}" height="{H}" fill="#ffffff" opacity="0">{anim("opacity", [(0, 0), (t0 + 0.2, 0), (t0 + 0.3, 0.85), (t0 + 0.7, 0)])}</rect>')
            lines = "".join(f'<line x1="{-40 + j * 60}" y1="{60 + (j * 37) % 150}" x2="{60 + j * 60}" y2="{60 + (j * 37) % 150}" stroke="#ffffff" stroke-width="2" opacity=".6"/>' for j in range(15))
            o.append(f'<g opacity="0">{anim("opacity", [(0, 0), (t0 + 0.25, 0), (t0 + 0.3, 1), (t0 + 1.4, 1), (t0 + 1.7, 0)])}{lines}'
                     f'<text x="{W/2}" y="140" text-anchor="middle" font-size="64" fill="url(#gold)" stroke="#7a2e00" stroke-width="6" paint-order="stroke" font-style="italic">SHIP IT!</text></g>')

    # victory banner + sparkles
    o.append(f'<g opacity="0">{anim("opacity", [(0, 0), (VICTORY, 0), (VICTORY + 0.3, 1), (T - 0.4, 1), (T - 0.1, 0)])}'
             f'<text x="{W/2 - 120}" y="120" text-anchor="middle" font-size="52" fill="url(#gold)" stroke="#7a2e00" stroke-width="6" paint-order="stroke">VICTORY!</text>'
             + "".join(f'<path d="M{x} {y-8} L{x+2} {y-2} L{x+8} {y} L{x+2} {y+2} L{x} {y+8} L{x-2} {y+2} L{x-8} {y} L{x-2} {y-2} Z" fill="#fff3b0">'
                       f'<animate attributeName="opacity" values="0;1;0" dur="{0.8 + (x % 5) * 0.15:.2f}s" repeatCount="indefinite"/></path>'
                       for x, y in [(150, 70), (480, 90), (120, 150), (520, 150), (330, 60), (600, 80)])
             + '</g>')

    # message window
    o.append(box(12, 266, 520, 106))
    msgs = [(0.2, "Bugs block the release! Flaky Test, Merge Conflict and Legacy Monolith appear!")]
    msgs += [(t0, m) for (t0, a, tg, m, d) in TURNS]
    msgs += [(VICTORY, "Victory! EXP +16,000. Renan reached Lv. 99 Architect!")]
    for i, (t0, m) in enumerate(msgs):
        t1 = msgs[i + 1][0] if i + 1 < len(msgs) else T - 0.1
        # wrap to two lines of ~46 chars
        words, lines, cur = m.split(), [], ""
        for wd in words:
            if len(cur) + len(wd) + 1 > 46:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        spans = "".join(f'<tspan x="34" dy="{0 if j == 0 else 26}">{escape(l)}</tspan>' for j, l in enumerate(lines))
        o.append(f'<text x="34" y="304" font-size="16" fill="#ffffff" opacity="0">{spans}{window(t0, t1)}</text>')
    o.append('<path d="M506 352 l8 0 l-4 6 z" fill="#ffffff"><animate attributeName="opacity" values="1;0;1" dur="0.8s" repeatCount="indefinite"/></path>')

    # party status window
    o.append(box(542, 266, 306, 106))
    for i, k in enumerate(["renan", "claude", "codex", "copilot"]):
        p = PARTY[k]
        y = 292 + i * 21
        o.append(f'<text x="560" y="{y}" font-size="13" fill="#ffffff">{escape(p["name"])}</text>')
        o.append(f'<text x="652" y="{y}" font-size="11" fill="#9db4ff">HP</text>')
        o.append(hp_bar(674, y - 7, 70, k, p["hp"], "#3fb950"))
        o.append(f'<text x="756" y="{y}" font-size="11" fill="#9db4ff">MP</text>')
        o.append(f'<rect x="778" y="{y-7}" width="56" height="5" rx="2" fill="#58a6ff"/>')
    # turn cursor in status window
    pos = {"renan": 0, "claude": 1, "codex": 2, "copilot": 3}
    pts = [(0, "0,-200")]
    for (t0, a, *_r) in TURNS:
        pts += [(t0 - 0.01, pts[-1][1]), (t0, f"0,{pos[a]*21}" if a in pos else "0,-200")]
    o.append(f'<path d="M548 284 l7 4 l-7 4 z" fill="#ffd33d">{move(pts)}</path>')

    o.append('</g>')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="none" stroke="#30363d"/>')
    o.append('</svg>')
    return "\n".join(o)
