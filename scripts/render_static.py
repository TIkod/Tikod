"""Renders the static (animated) cards of the profile README into ../assets/.

    python3 scripts/render_static.py
"""
import random
import re
from pathlib import Path

from term import (BG, BAR, BORDER, FG, MUTED, DIM, RED, BLUE, RED_T, BLUE_T, GREEN, YELLOW,
                  MAGENTA, CYAN, W, FS, CHW, PLEN, Card, esc, spans, prompt)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS = Path(__file__).resolve().parent / "icons"

# ───────────────────────────── TICode block logo ─────────────────────────────
LOGO = [
    "████████╗██╗ ██████╗ ██████╗ ██████╗ ███████╗",
    "╚══██╔══╝██║██╔════╝██╔═══██╗██╔══██╗██╔════╝",
    "   ██║   ██║██║     ██║   ██║██║  ██║█████╗  ",
    "   ██║   ██║██║     ██║   ██║██║  ██║██╔══╝  ",
    "   ██║   ██║╚██████╗╚██████╔╝██████╔╝███████╗",
    "   ╚═╝   ╚═╝ ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝",
]
LCW, LCH, LD, LSW, SPLIT = 12, 24, 2.6, 1.7, 12


def _cell(ch, x, y):
    cx, cy = x + LCW / 2, y + LCH / 2
    L, R, T, B = x, x + LCW, y, y + LCH
    P = lambda *pts: "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    d = LD
    if ch == "█":
        return [f'<rect x="{x}" y="{y}" width="{LCW + 0.3}" height="{LCH + 0.3}" stroke="none"/>']
    paths = {
        "═": [P((L, cy - d), (R, cy - d)), P((L, cy + d), (R, cy + d))],
        "║": [P((cx - d, T), (cx - d, B)), P((cx + d, T), (cx + d, B))],
        "╗": [P((L, cy - d), (cx + d, cy - d), (cx + d, B)), P((L, cy + d), (cx - d, cy + d), (cx - d, B))],
        "╔": [P((R, cy - d), (cx - d, cy - d), (cx - d, B)), P((R, cy + d), (cx + d, cy + d), (cx + d, B))],
        "╝": [P((L, cy + d), (cx + d, cy + d), (cx + d, T)), P((L, cy - d), (cx - d, cy - d), (cx - d, T))],
        "╚": [P((R, cy + d), (cx - d, cy + d), (cx - d, T)), P((R, cy - d), (cx + d, cy - d), (cx + d, T))],
    }.get(ch, [])
    return [f'<path d="{p}" fill="none"/>' for p in paths]


def logo_shapes(ox, oy, colors=(RED, BLUE)):
    out, cols = [], len(LOGO[0])
    for color, rng in ((colors[0], range(0, SPLIT)), (colors[1], range(SPLIT, cols))):
        out.append(f'<g fill="{color}" stroke="{color}" stroke-width="{LSW}" stroke-linecap="square">')
        for r, line in enumerate(LOGO):
            for c in rng:
                out += _cell(line[c], ox + c * LCW, oy + r * LCH)
        out.append("</g>")
    return out


# ───────────────────────────────── 1. HERO ──────────────────────────────────
def hero():
    c = Card("daniel@ticode: ~ — zsh", 476, "TICode — Daniel Titov · Fullstack Developer & AI Engineer")
    X = 40
    # boot sequence
    boot = ["Booting TICode kernel 26.12 ...", "Mounted /dev/ideas", "Started coffee.service",
            "Loaded modules: typescript python ai", "Reached target: production"]
    c.css.append(".boot{animation:out .25s ease-in 1.75s forwards}@keyframes out{to{opacity:0}}")
    c.body.append('<g class="boot">')
    for i, line in enumerate(boot):
        cls = f"b{i}"
        c.fade(cls, 0.1 + i * 0.3, 0.12)
        c.body.append(f'<text class="{cls}" x="{X}" y="{80 + i * 24}" xml:space="preserve" style="font-size:13px">'
                      + spans([("[  ", DIM), ("OK", GREEN), ("  ] ", DIM), (line, MUTED)]) + "</text>")
    c.body.append("</g>")

    # logo: glow + chromatic glitch
    c.defs.append('<filter id="glow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="7" result="b"/>'
                  '<feColorMatrix in="b" type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 .55 0" result="g"/>'
                  '<feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    lx, ly = (W - len(LOGO[0]) * LCW) / 2, 62
    c.css.append(
        ".logo{opacity:0;animation:gin .8s steps(8) 2s forwards, gl 7s steps(1) 4s infinite}"
        "@keyframes gin{0%{opacity:0}12%{opacity:1;transform:translate(-9px,0)}25%{opacity:.2;transform:translate(7px,0)}"
        "37%{opacity:1;transform:translate(-4px,0)}50%{opacity:.6;transform:translate(3px,0)}62%{opacity:1;transform:translate(0,0)}"
        "75%{opacity:.85}100%{opacity:1;transform:none}}"
        "@keyframes gl{0%{opacity:1;transform:none}94%{transform:translate(3px,0)}95%{transform:translate(-4px,0)}96%{transform:none}}"
        ".gr,.gb{opacity:0;mix-blend-mode:screen}"
        ".gr{animation:gr 7s steps(1) 2s infinite}.gb{animation:gb 7s steps(1) 2s infinite}"
        "@keyframes gr{0%{opacity:.8;transform:translate(-7px,1px)}6%{opacity:.6;transform:translate(5px,-1px)}11%{opacity:0}"
        "85%{opacity:0}94%{opacity:.75;transform:translate(-6px,0)}96%{opacity:.5;transform:translate(4px,0)}97%{opacity:0}}"
        "@keyframes gb{0%{opacity:.8;transform:translate(7px,-1px)}6%{opacity:.6;transform:translate(-5px,1px)}11%{opacity:0}"
        "85%{opacity:0}94%{opacity:.75;transform:translate(6px,0)}96%{opacity:.5;transform:translate(-4px,0)}97%{opacity:0}}"
    )
    c.body.append('<g class="gr">' + "".join(logo_shapes(lx, ly, (RED, RED))) + "</g>")
    c.body.append('<g class="gb">' + "".join(logo_shapes(lx, ly, (BLUE, BLUE))) + "</g>")
    c.body.append('<g class="logo" filter="url(#glow)">' + "".join(logo_shapes(lx, ly)) + "</g>")

    # shell session
    cx = X + PLEN * CHW
    t = 3.0
    rows = [
        ("whoami", [("Daniel Titov", FG), (" · ", DIM), ("Fullstack Developer & AI Engineer", FG),
                    (" · ", DIM), ("CEO @ ", MUTED), ("TI", RED_T), ("Code", BLUE_T)]),
        ("cat motto.txt", [("I don’t just write code — I build ", FG), ("secure", BLUE_T), (", ", FG),
                           ("optimized", BLUE_T), (" and ", FG), ("scalable", BLUE_T), (" solutions.", FG)]),
        ("ticode --status", None),
    ]
    y = 262
    for i, (cmd, output) in enumerate(rows):
        c.fade(f"p{i}", t, 0.15)
        c.body.append(prompt(X, y, f"p{i}"))
        dur = 0.06 * len(cmd) + 0.15
        c.typed(cx, y, cmd, t + 0.3, dur)
        t += 0.3 + dur + 0.25
        c.fade(f"o{i}", t, 0.25)
        if output:
            c.body.append(f'<text class="o{i}" x="{X}" y="{y + 26}" xml:space="preserve">{spans(output)}</text>')
        else:  # status line with pulsing dot
            c.css.append(".pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}")
            c.body.append(f'<g class="o{i}"><circle class="pulse" cx="{X + 5}" cy="{y + 21}" r="5" fill="{GREEN}"/>'
                          f'<text x="{X + 18}" y="{y + 26}" xml:space="preserve">'
                          + spans([("online", GREEN), ("   ▸ ", DIM), ("shipping products", FG), ("   ▸ ", DIM),
                                   ("leveling up in AI", FG), ("   ▸ ", DIM), ("open to collaborations", BLUE_T)])
                          + "</text></g>")
        t += 0.45
        y += 58
    c.fade("p9", t, 0.1)
    c.body.append(prompt(X, y, "p9"))
    c.cursor(cx, y, t)
    return c.render(scan_band=True)


# ─────────────────────────────── 2. NEOFETCH ────────────────────────────────
GLYPHS = {
    "<": [".....##", "....##.", "...##..", "..##...", ".##....", "##.....",
          ".##....", "..##...", "...##..", "....##.", ".....##"],
    "/": ["......##", ".....##.", ".....##.", "....##..", "....##..", "...##...",
          "..##....", "..##....", ".##.....", ".##.....", "##......"],
    ">": ["##.....", ".##....", "..##...", "...##..", "....##.", ".....##",
          "....##.", "...##..", "..##...", ".##....", "##....."],
}


def neofetch():
    H = 432
    c = Card("neofetch — daniel@ticode", H, "neofetch: Daniel Titov, CEO at TICode, Fullstack Developer & AI Engineer")
    # pixel icon </>
    P, S = 11, 9  # pitch, cell size
    cols = 7 + 2 + 8 + 2 + 7
    ox, oy = 182 - cols * P / 2, 150
    col0 = 0
    for g, color in (("<", RED), ("/", FG), (">", BLUE)):
        rows = GLYPHS[g]
        for r, line in enumerate(rows):
            for k, ch in enumerate(line):
                if ch != "#":
                    continue
                col = col0 + k
                d1 = 0.2 + (col + r) * 0.025
                d2 = 2.5 + col * 0.06
                c.body.append(f'<rect class="px" style="animation-delay:{d1:.2f}s,{d2:.2f}s" x="{ox + col * P:.1f}" '
                              f'y="{oy + r * P}" width="{S}" height="{S}" rx="1.5" fill="{color}"/>')
        col0 += len(rows[0]) + 2
    c.css.append(".px{opacity:0;animation-name:in,shim;animation-duration:.35s,4.5s;animation-fill-mode:forwards,none;"
                 "animation-iteration-count:1,infinite;animation-timing-function:ease-out,ease-in-out}"
                 "@keyframes shim{0%,16%,100%{opacity:1}8%{opacity:.3}}")
    c.fade("cap", 1.2)
    c.body.append(f'<text class="cap" x="182" y="{oy + 11 * P + 38}" text-anchor="middle" fill="{MUTED}" '
                  f'style="font-size:12.5px">build · ship · scale</text>')

    # info
    X, y0, LH = 360, 74, 22
    info = [
        [("daniel", RED_T), ("@", MUTED), ("ticode", BLUE_T)],
        [("─" * 13, DIM)],
        ("Name", [("Daniel Titov", FG)]),
        ("Role", [("CEO @ ", FG), ("TI", RED_T), ("Code", BLUE_T), (" · Developer @ Gsocks, Inc.", FG)]),
        ("Location", [("Dnipro, Ukraine", FG)]),
        ("Uptime", [("on GitHub since 2020", FG)]),
        ("Shell", [("TypeScript", FG), (" · ", DIM), ("Python", FG)]),
        ("Frontend", [("Next.js · React · React Native · Angular", FG)]),
        ("Backend", [("Nest.js · Express · FastAPI · Django", FG)]),
        ("Infra", [("PostgreSQL · Redis · Docker · Nginx", FG)]),
        ("Bots", [("Aiogram · Playwright · Selenium", FG)]),
        ("Focus", [("architecture → deployment → scale", FG)]),
        ("Values", [("clean code · thoughtful UX · real-world systems", FG)]),
        ("Status", None),
    ]
    for i, row in enumerate(info):
        y = y0 + i * LH
        cls = f"i{i}"
        c.fade(cls, 0.35 + i * 0.1, 0.35, dx=-10)
        if isinstance(row, list):
            c.body.append(f'<text class="{cls}" x="{X}" y="{y}">{spans(row)}</text>')
        elif row[1] is None:
            c.css.append(".pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}")
            c.body.append(f'<g class="{cls}"><text x="{X}" y="{y}" xml:space="preserve">'
                          + spans([(f"{row[0]}: ", RED_T)]) + "</text>"
                          f'<circle class="pulse" cx="{X + 9 * CHW + 4}" cy="{y - 5}" r="4.5" fill="{GREEN}"/>'
                          f'<text x="{X + 10 * CHW + 6}" y="{y}" fill="{GREEN}">open to collaborations</text></g>')
        else:
            c.body.append(f'<text class="{cls}" x="{X}" y="{y}" xml:space="preserve">'
                          + spans([(f"{row[0]}: ", RED_T)] + row[1]) + "</text>")
    # palette
    py = y0 + len(info) * LH - 2
    pal = [DIM, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, FG]
    for k, col in enumerate(pal):
        cls = f"pal{k}"
        c.fade(cls, 0.35 + len(info) * 0.1 + k * 0.06, 0.2)
        c.body.append(f'<rect class="{cls}" x="{X + k * 30}" y="{py}" width="30" height="16" fill="{col}"/>')
    return c.render()


# ───────────────────────────────── 3. HTOP ──────────────────────────────────
SKILLS = [
    # (column, group, [(name, blocks of 18, level)])
    (0, "frontend", [("Next.js", 16, "Senior"), ("React", 16, "Senior"),
                     ("React Native", 14, "Advanced"), ("Angular", 12, "Advanced")]),
    (0, "backend · js", [("Nest.js", 16, "Senior"), ("Express", 16, "Senior"), ("Node.js", 16, "Senior")]),
    (1, "backend · python", [("FastAPI", 16, "Senior"), ("Django/DRF", 16, "Senior"), ("Flask", 16, "Senior")]),
    (1, "bots · automation", [("Aiogram", 16, "Senior"), ("PyTelegramBot", 16, "Senior"),
                              ("Selenium", 12, "Advanced"), ("BeautifulSoup", 12, "Advanced"),
                              ("Playwright", 10, "Intermediate")]),
]


def htop():
    H = 520
    c = Card("htop — daniel@ticode", H, "htop: Daniel Titov's skills — frontend, backend, bots and automation")
    colx = [30, 445]
    LW = 15 * CHW                       # label width
    LVW = 12 * CHW                      # level column width
    BW = 385 - LW - 10 - LVW - 16       # bar width
    LEVEL_C = {"Senior": GREEN, "Advanced": YELLOW, "Intermediate": MAGENTA}
    c.defs.append('<pattern id="ticks" width="4.2" height="20" patternUnits="userSpaceOnUse">'
                  '<rect x="0" y="0" width="2.4" height="20" fill="#fff"/></pattern>'
                  f'<mask id="tm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                  f'<rect width="{W}" height="{H}" fill="url(#ticks)"/></mask>')
    for k, x in enumerate(colx):
        bx = x + LW + 10
        c.defs.append(f'<linearGradient id="heat{k}" gradientUnits="userSpaceOnUse" x1="{bx}" y1="0" x2="{bx + BW}" y2="0">'
                      f'<stop offset="0" stop-color="{BLUE}"/><stop offset=".72" stop-color="{BLUE_T}"/>'
                      f'<stop offset="1" stop-color="{RED_T}"/></linearGradient>')
    c.css.append(".bar{transform-box:fill-box;transform-origin:left center;transform:scaleX(0);"
                 "animation:grow 1.3s cubic-bezier(.2,.8,.2,1) forwards}@keyframes grow{to{transform:scaleX(1)}}")
    ys = [70, 70]
    n = 0
    for col, group, items in SKILLS:
        x = colx[col]
        bx = x + LW + 10
        y = ys[col]
        cls = f"g{n}"
        c.fade(cls, 0.1 + n * 0.05, 0.3)
        c.body.append(f'<text class="{cls}" x="{x}" y="{y}" fill="{MUTED}" style="font-size:12.5px">── {esc(group)} ' + "─" * (40 - len(group)) + "</text>")
        y += 24
        for name, blocks, level in items:
            n += 1
            cls = f"r{n}"
            c.fade(cls, 0.15 + n * 0.07, 0.25)
            fill_w = BW * blocks / 18
            c.body.append(
                f'<g class="{cls}">'
                f'<text x="{x}" y="{y}" fill="{BLUE_T}">{esc(name)}</text>'
                f'<text x="{bx - 9}" y="{y}" fill="{FG}">[</text><text x="{bx + BW + 3}" y="{y}" fill="{FG}">]</text>'
                f'<rect x="{bx}" y="{y - 11}" width="{BW}" height="13" fill="{DIM}" opacity=".45" mask="url(#tm)"/>'
                f'<g mask="url(#tm)"><rect class="bar" style="animation-delay:{0.4 + n * 0.08:.2f}s" x="{bx}" y="{y - 11}" '
                f'width="{fill_w:.1f}" height="13" fill="url(#heat{col})"/></g>'
                f'<text x="{x + 385}" y="{y}" text-anchor="end" fill="{LEVEL_C[level]}">{level}</text></g>')
            y += 22
        ys[col] = y + 12
    y = max(ys) + 4
    c.fade("sum", 1.6, 0.4)
    c.body.append(f'<text class="sum" x="30" y="{y}" xml:space="preserve">'
                  + spans([("Tasks: ", MUTED), ("18", BLUE_T), (" skills, ", MUTED), ("4", BLUE_T), (" stacks; ", MUTED),
                           ("1", GREEN), (" running", MUTED), ("    Load average: ", MUTED), ("0.99 0.99 1.00", FG),
                           ("    Uptime: ", MUTED), ("since 2020", FG)]) + "</text>")
    # process table
    y += 26
    c.fade("th", 1.8, 0.3)
    c.body.append(f'<g class="th"><rect x="0" y="{y - 15}" width="{W}" height="21" fill="{BLUE}"/>'
                  f'<text x="30" y="{y}" fill="#fff" xml:space="preserve" style="font-weight:bold">'
                  f'  PID USER      PRI  NI   CPU%  MEM%   TIME+   COMMAND</text></g>')
    procs = [
        (" 1337", "99.9", "42.0", "  ∞    ", [("./ship --product --to=prod", FG)]),
        (" 2026", "87.5", "31.4", "  ∞    ", [("python ai_engineer.py --learning", FG)]),
        (" 3000", "74.2", "24.8", "  ∞    ", [("next start ", FG), ("ticode.online", BLUE_T)]),
        (" 8080", "48.6", "12.6", "  ∞    ", [("nest start api --watch", FG)]),
        ("  443", "21.0", " 8.1", "  ∞    ", [("aiogram bot --polling", FG)]),
        ("  404", " 0.0", " 0.0", "  0:00 ", [("bugs ", MUTED), ("[killed]", RED_T)]),
    ]
    y0 = y + 22
    # moving selection bar
    steps = len(procs)
    kf = "".join(f"{i * 100 / steps:.2f}%{{transform:translateY({i * 22}px)}}" for i in range(steps))
    c.css.append(f".sel{{opacity:0;animation:in .2s 2.4s forwards, sel {steps * 1.4}s steps(1) 2.4s infinite}}"
                 f"@keyframes sel{{{kf}}}")
    c.body.append(f'<rect class="sel" x="0" y="{y0 - 15}" width="{W}" height="21" fill="{BLUE}" opacity=".22"/>')
    for i, (pid, cpu, mem, tm, cmd) in enumerate(procs):
        cls = f"pr{i}"
        c.fade(cls, 2.0 + i * 0.08, 0.2)
        cpu_c = RED_T if float(cpu) > 80 else (YELLOW if float(cpu) > 40 else FG)
        c.body.append(f'<text class="{cls}" x="30" y="{y0 + i * 22}" xml:space="preserve">'
                      + spans([(f"{pid} ", FG), ("daniel    ", BLUE_T), (" 20   0  ", FG), (f" {cpu} ", cpu_c),
                               (f" {mem} ", FG), (tm, FG), ("  ", FG)] + cmd) + "</text>")
    # F-keys
    fy = H - 16
    keys = [("F1", "Hire me"), ("F2", "Projects"), ("F3", "Search"), ("F5", "Tree"), ("F9", "Kill bugs"), ("F10", "Quit")]
    x = 14
    parts = []
    for k, label in keys:
        kw = len(k) * CHW
        lw = (len(label) + 1) * CHW
        parts.append(f'<text x="{x}" y="{fy}" fill="{FG}">{k}</text>'
                     f'<rect x="{x + kw}" y="{fy - 14}" width="{lw:.1f}" height="19" fill="{BLUE}" opacity=".85"/>'
                     f'<text x="{x + kw}" y="{fy}" fill="#fff">{esc(label)}</text>')
        x += kw + lw + 10
    c.fade("fk", 2.6, 0.3)
    c.body.append('<g class="fk">' + "".join(parts) + "</g>")
    return c.render()


# ───────────────────────────── 4. STACK (eza) ───────────────────────────────
ICON_COLORS = {
    "nextdotjs": "#ffffff", "react": "#61DAFB", "angular": "#DD0031", "typescript": "#3178C6",
    "python": "#FFD43B", "nestjs": "#E0234E", "express": "#ffffff", "nodedotjs": "#5FA04E",
    "fastapi": "#05998B", "django": "#44B78B", "flask": "#ffffff", "postgresql": "#6b8cff",
    "redis": "#FF4438", "docker": "#2496ED", "nginx": "#00b648", "selenium": "#43B02A",
    "telegram": "#26A5E4", "playwright": "#2EAD33",
}
TREE = [
    [("frontend", [("Next.js", "nextdotjs"), ("React", "react"), ("React Native", "react"), ("Angular", "angular")]),
     ("languages", [("TypeScript", "typescript"), ("Python", "python")])],
    [("backend", [("Nest.js", "nestjs"), ("Express", "express"), ("Node.js", "nodedotjs"),
                  ("FastAPI", "fastapi"), ("Django", "django"), ("Flask", "flask")])],
    [("infra", [("PostgreSQL", "postgresql"), ("Redis", "redis"), ("Docker", "docker"), ("Nginx", "nginx")]),
     ("automation", [("Aiogram", "telegram"), ("Playwright", "playwright"), ("Selenium", "selenium")])],
]


def icon_path(slug):
    f = ICONS / f"{slug}.svg"
    if not f.exists():
        return None
    return re.search(r'd="([^"]+)"', f.read_text()).group(1)


def stack():
    H = 380
    c = Card("eza — ~/stack", H, "Tech stack: Next.js, React, React Native, Angular, TypeScript, Python, Nest.js, Express, "
                                 "Node.js, FastAPI, Django, Flask, PostgreSQL, Redis, Docker, Nginx, Aiogram, Playwright, Selenium")
    X = 30
    c.body.append(prompt(X, 70))
    c.typed(X + PLEN * CHW, 70, "eza --tree --icons ./stack", 0.3, 1.0)
    colx = [40, 320, 590]
    t0, n = 1.5, 0
    files = dirs = 0
    for k, groups in enumerate(TREE):
        y = 108
        for gi, (dname, items) in enumerate(groups):
            dirs += 1
            cls = f"d{k}{gi}"
            c.fade(cls, t0 + n * 0.05, 0.2)
            n += 1
            c.body.append(f'<g class="{cls}"><path d="M{colx[k]} {y - 11}h6l2 2h8v10h-16z" fill="{BLUE_T}" opacity=".9"/>'
                          f'<text x="{colx[k] + 24}" y="{y}" fill="{BLUE_T}" style="font-weight:bold">{dname}/</text></g>')
            y += 24
            for j, (name, slug) in enumerate(items):
                files += 1
                last = j == len(items) - 1
                cls = f"f{k}{gi}{j}"
                c.fade(cls, t0 + n * 0.05, 0.2, dx=-6)
                n += 1
                d = icon_path(slug)
                col = ICON_COLORS.get(slug, FG)
                ix = colx[k] + 4 * CHW + 2
                if d:
                    ico = f'<svg x="{ix:.1f}" y="{y - 13}" width="16" height="16" viewBox="0 0 24 24"><path d="{d}" fill="{col}"/></svg>'
                else:  # fallback glyph
                    ico = f'<path d="M{ix + 3:.1f} {y - 12}l11 6-11 6z" fill="{col}"/>'
                c.body.append(f'<g class="{cls}"><text x="{colx[k]}" y="{y}" fill="{DIM}">{"└──" if last else "├──"}</text>'
                              f'{ico}<text x="{ix + 24:.1f}" y="{y}" fill="{FG}">{esc(name)}</text></g>')
                y += 24
            y += 6
    c.fade("tot", t0 + n * 0.05 + 0.2, 0.3)
    c.body.append(f'<text class="tot" x="{X}" y="{H - 24}" xml:space="preserve">'
                  + spans([(str(dirs), BLUE_T), (" directories, ", MUTED), (str(files), BLUE_T), (" files", MUTED),
                           ("   # always learning, list grows", DIM)]) + "</text>")
    return c.render()


# ──────────────────────────────── 5. FOOTER ─────────────────────────────────
def footer():
    H = 200
    c = Card("logout", H, "Thanks for visiting — ticode.online")
    rnd = random.Random(2026)
    chars = "01TICODE{}[]<>/=;:$#*+ｱｲｳｴｵｶｷｸ"
    c.defs.append('<linearGradient id="fadeg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".25" stop-color="#fff" stop-opacity="1"/><stop offset=".8" stop-color="#fff" stop-opacity="1"/>'
                  '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  f'<mask id="fm" maskUnits="userSpaceOnUse" x="0" y="39" width="{W}" height="{H}"><rect y="39" width="{W}" height="{H - 39}" fill="url(#fadeg)"/></mask>')
    c.css.append(f"@keyframes rain{{from{{transform:translateY(-230px)}}to{{transform:translateY({H}px)}}}}")
    rain = ['<g mask="url(#fm)" style="font-size:12px">']
    for i, x in enumerate(range(12, W, 19)):
        dur = rnd.uniform(5, 11)
        delay = -rnd.uniform(0, dur)
        col = rnd.choice([RED_T, BLUE_T, BLUE_T, DIM])
        op = rnd.uniform(.25, .55)
        n = rnd.randint(9, 14)
        txt = "".join(f'<tspan x="{x}" dy="16">{esc(rnd.choice(chars))}</tspan>' for _ in range(n))
        rain.append(f'<text style="animation:rain {dur:.1f}s linear {delay:.1f}s infinite" fill="{col}" opacity="{op:.2f}" y="0">{txt}</text>')
    rain.append("</g>")
    c.body += rain
    pw, ph = 660, 104
    px, py = (W - pw) / 2, 39 + (H - 39 - ph) / 2
    c.body.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{BG}" fill-opacity=".92" stroke="{BORDER}"/>')
    X = px + 22
    c.body.append(prompt(X, py + 32))
    c.typed(X + PLEN * CHW, py + 32, "exit", 0.6, 0.4)
    c.fade("bye", 1.4, 0.4)
    c.body.append(f'<text class="bye" x="{X}" y="{py + 58}" xml:space="preserve">'
                  + spans([("logout", MUTED), (" · ", DIM), ("connection to ", FG), ("ticode.online", BLUE_T),
                           (" closed", FG), (" · ", DIM), ("see you in the next commit", RED_T)]) + "</text>")
    c.cursor(X, py + 84, 1.9)
    return c.render()


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for name, fn in (("hero", hero), ("neofetch", neofetch), ("htop", htop), ("stack", stack), ("footer", footer)):
        (ASSETS / f"{name}.svg").write_text(fn())
        print("wrote", ASSETS / f"{name}.svg")
