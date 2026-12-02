"""Shared terminal look for the TICode profile cards (palette, window frame, helpers)."""
from html import escape

BG, BAR, BORDER = "#0d1117", "#161b22", "#30363d"
FG, MUTED, DIM = "#e6edf3", "#8b949e", "#484f58"
RED, BLUE = "#e61e2d", "#1e6eff"          # brand
RED_T, BLUE_T = "#ff5562", "#5b93ff"      # brand, brighter for text on dark
GREEN, YELLOW, MAGENTA, CYAN = "#3fb950", "#d29922", "#bc8cff", "#39c5cf"

W = 860
FS = 14            # base font size
CHW = FS * 0.6     # monospace char width
FONT = ("'JetBrains Mono','Fira Code','Cascadia Code','SFMono-Regular',"
        "Menlo,Consolas,'Liberation Mono',monospace")

PROMPT = [("daniel", RED_T), ("@", MUTED), ("ticode", BLUE_T), (":", MUTED), ("~", BLUE_T), ("$ ", MUTED)]
PLEN = sum(len(t) for t, _ in PROMPT)


def esc(s):
    return escape(s, quote=False)


def spans(parts):
    """[(text, color), ...] -> tspans"""
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def prompt(x, y, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text{c} x="{x}" y="{y}" xml:space="preserve">{spans(PROMPT)}</text>'


class Card:
    """Collects CSS + body elements and wraps them into a terminal window."""

    def __init__(self, title, height, label):
        self.title, self.h, self.label = title, height, label
        self.css, self.defs, self.body = [], [], []
        self._n = 0

    def uid(self, p="a"):
        self._n += 1
        return f"{p}{self._n}"

    def fade(self, el_cls, start, dur=0.3, dx=0):
        frm = f"opacity:0;transform:translateX({dx}px)" if dx else "opacity:0"
        self.css.append(f".{el_cls}{{{frm};animation:in{'x' if dx else ''} {dur}s ease-out {start:.2f}s forwards}}")

    def typed(self, x, y, text, start, dur, color=FG):
        """Text revealed char by char by a sliding cover."""
        n = self.uid("t")
        w = len(text) * CHW + 14
        self.css.append(f".{n}{{animation:{n} {dur}s steps({max(1, len(text))}) {start:.2f}s forwards}}"
                        f"@keyframes {n}{{to{{transform:translateX({w:.0f}px)}}}}")
        self.body.append(f'<text x="{x}" y="{y}" fill="{color}" xml:space="preserve">{esc(text)}</text>')
        self.body.append(f'<rect class="{n}" x="{x - 2}" y="{y - FS}" width="{w:.0f}" height="{FS + 6}" fill="{BG}"/>')

    def cursor(self, x, y, start):
        self.css.append(f".cur{{opacity:0;animation:blink 1.1s steps(1) {start:.2f}s infinite}}")
        self.body.append(f'<rect class="cur" x="{x}" y="{y - FS + 2}" width="{CHW:.1f}" height="{FS + 3}" fill="{FG}"/>')

    def render(self, scan_band=False):
        h = self.h
        base_css = (
            f"text{{font-family:{FONT};font-size:{FS}px}}"
            "@keyframes in{to{opacity:1}}"
            "@keyframes inx{to{opacity:1;transform:translateX(0)}}"
            "@keyframes blink{0%{opacity:1}50%{opacity:0}}"
            "@keyframes band{from{transform:translateY(-120px)}to{transform:translateY(" + str(h) + "px)}}"
            ".band{animation:band 7s linear infinite}"
            "@media (prefers-reduced-motion:reduce){*{animation-duration:0s!important;animation-delay:0s!important;"
            "animation-iteration-count:1!important}}"
        )
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(self.label)}">',
            f"<title>{esc(self.label)}</title>",
            "<style>" + base_css + "".join(self.css) + "</style>",
            "<defs>",
            f'<clipPath id="win"><rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="12"/></clipPath>',
            '<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#ffffff" opacity=".028"/></pattern>',
            '<linearGradient id="bandg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b93ff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#5b93ff" stop-opacity=".05"/><stop offset="1" stop-color="#5b93ff" stop-opacity="0"/></linearGradient>',
            *self.defs,
            "</defs>",
            '<g clip-path="url(#win)">',
            f'<rect width="{W}" height="{h}" fill="{BG}"/>',
            f'<rect width="{W}" height="38" fill="{BAR}"/>',
            f'<rect y="38" width="{W}" height="1" fill="{BORDER}"/>',
            '<circle cx="22" cy="19" r="6" fill="#ff5f57"/><circle cx="42" cy="19" r="6" fill="#febc2e"/><circle cx="62" cy="19" r="6" fill="#28c840"/>',
            f'<text x="{W / 2}" y="24" fill="{MUTED}" text-anchor="middle" style="font-size:12.5px">{esc(self.title)}</text>',
            *self.body,
            f'<rect y="39" width="{W}" height="{h - 39}" fill="url(#scan)" pointer-events="none"/>',
        ]
        if scan_band:
            out.append(f'<rect class="band" y="0" width="{W}" height="120" fill="url(#bandg)"/>')
        out += ["</g>",
                f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="12" fill="none" stroke="{BORDER}"/>',
                "</svg>"]
        return "\n".join(out)
