"""Draws every image on the profile README into ../assets.

    pip install fonttools uharfbuzz
    python3 build/make.py

Text is written as outlines (see kit.py). Each image carries its own background, so the same
file works on GitHub's light and dark themes; the *-narrow files are served to phones.
"""
import datetime as dt, json, math, pathlib
from kit import Svg, n, width, wrap, track, along

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
WEEKS = json.loads((HERE / "weekly.json").read_text())
ICONS = json.loads((HERE / "icons.json").read_text())

INK, INK2, INK3 = "#11151C", "#1C2330", "#2C3647"
PAPER, PAPER2, PAPER3 = "#F5EFE2", "#E8DFCC", "#CFC3AA"
MARI, VERM, GREEN, DGREEN, COBALT, SKY = "#FFC02E", "#F0503A", "#17A673", "#0E4D3A", "#2B50E0", "#CFE0FF"
WIDE, NARROW, GAP, R = 846, 415, 16, 20


def panel(s, x, y, w, h, fill, r=R, edge=None):
    s.rect(x, y, w, h, fill, r, f'stroke="{edge}" stroke-width="1.5"' if edge else "")


def icon(s, slug, x, y, size, fill=None):
    i = ICONS[slug]
    s.add(f'<path transform="translate({n(x)} {n(y)}) scale({size / 24:.4f})" d="{i["d"]}" fill="{fill or i["hex"]}"/>')


# ------------------------------------------------------------------ hero
def hero(wide):
    W, H, pad = (WIDE, 508, 38) if wide else (NARROW, 560, 24)
    s = Svg(W, H)
    panel(s, 0, 0, W, H, MARI)
    s.text("H", 27 if wide else 25, "Shivansh Shukla", pad, 58 if wide else 50, INK)
    if wide:
        s.text("M", 12.5, "SOFTWARE ENGINEER, BACKEND + FULL STACK  /  UNIVEST  /  GURUGRAM", W - pad, 55, INK, "end", track=.6)
    else:
        s.text("M", 12.5, "SOFTWARE ENGINEER, BACKEND + FULL STACK", pad, 74, INK, track=.4)
        s.text("M", 12.5, "UNIVEST  /  GURUGRAM", pad, 92, INK, track=.4)
    s.line(f"M{pad} {76 if wide else 106}H{W - pad}", INK, 2)

    lines = ["I build the systems", "behind investing."] if wide else ["I build the", "systems behind", "investing."]
    size = min((W - 2 * pad) / width("D", 1, ln) for ln in lines) * .985
    lh, y = size * .93, (76 if wide else 106) + size * .92
    for ln in lines:
        if "behind" in ln:
            pre = ln.split("behind")[0]
            x0 = pad + width("D", size, pre)
            bw = width("D", size, "behind")
            s.rect(x0 - size * .06, y - size * .76, bw + size * .12, size * .98, INK, size * .09)
            s.text("D", size, pre, pad, y, INK)
            s.text("D", size, "behind", x0, y, MARI)
            s.text("D", size, ln.split("behind")[1], x0 + bw, y, INK)
        else:
            s.text("D", size, ln, pad, y, INK)
        y += lh

    # weekly commits, straight from weekly.json
    wk = list(WEEKS["weeks"].items())
    total, peak = sum(v for _, v in wk), max(v for _, v in wk)
    base, top = H - 46, y - lh + size * .36
    step = (W - 2 * pad) / len(wk)
    bw = step * .66
    wave = s.anim(f"0%,7%,100%{{fill:{INK}}}3%{{fill:{PAPER}}}", "9s linear infinite")
    for i, (k, v) in enumerate(wk):
        h = max(v / peak * (base - top), 1.5)
        s.add(f'<rect class="{wave}" style="animation-delay:{i * .05:.2f}s" x="{n(pad + i * step)}" y="{n(base - h)}" width="{n(bw)}" height="{n(h)}" fill="{INK}"/>')
    s.line(f"M{pad} {base + 3}H{W - pad}", INK, 2)
    # month ticks
    for i, (k, v) in enumerate(wk):
        d = dt.date.fromisoformat(k)
        if d.day <= 7 and d.month in ((1, 4, 7, 10) if wide else (1, 7)) or i == 0:
            x = pad + i * step
            s.line(f"M{n(x)} {base + 3}v6", INK, 2)
            s.text("M", 11.5, f"{d:%b %Y}".upper(), x, base + 25, INK, track=.4)
    to = dt.date.fromisoformat(WEEKS["to"])
    s.text("D", 54 if wide else 46, f"{total:,}", pad, top + (46 if wide else 40), INK)
    s.text("M", 12, f"COMMITS, FEB 2025 TO {to:%b %Y}".upper(), pad, top + (68 if wide else 60), INK, track=.5)
    s.text("M", 12, "ONE BAR A WEEK, WORK + PERSONAL", pad, top + (85 if wide else 76), INK, track=.5)
    return s, f"Shivansh Shukla. I build the systems behind investing. {total:,} commits since February 2025, one bar per week."


# ------------------------------------------------------------------ stack
STRATA = [
    ("SCREENS", "#E4ECFF", INK, [("typescript", "TypeScript"), ("react", "React"), ("nextdotjs", "Next.js"), ("flutter", "Flutter"), ("dart", "Dart")]),
    ("SERVICES", "#B4C8FF", INK, [("openjdk", "Java 17"), ("springboot", "Spring Boot"), ("python", "Python"), ("fastapi", "FastAPI"), (None, "WebSockets / STOMP")]),
    ("AI", "#7B9BFA", INK, [("claude", "Claude API"), ("modelcontextprotocol", "MCP")]),
    ("DATA + STREAMS", "#3F64EA", PAPER, [("postgresql", "PostgreSQL"), ("mongodb", "MongoDB"), ("redis", "Redis"), ("apachekafka", "Kafka"), ("flyway", "Flyway")]),
    ("CLOUD", "#1B2F99", PAPER, [(None, "AWS"), ("googlecloud", "GCP"), ("docker", "Docker")]),
]


def stack(wide):
    W, pad = (WIDE, 38) if wide else (NARROW, 24)
    fs, ch, gap = 15, 34, 7
    rows = []
    for label, bg, fg, chips in STRATA:
        maxw = W - (174 + 12 if wide else 2 * pad)
        placed, x, y = [], 0, 0
        for slug, name in chips:
            cw = 13 + (25 if slug else 0) + width("S", fs, name) + 13
            if x and x + cw > maxw:
                x, y = 0, y + ch + gap
            placed.append((slug, name, x, y, cw))
            x += cw + gap
        rows.append((label, bg, fg, placed, y + ch))
    heights = [(h + 22) if wide else (h + 52) for *_, h in rows]
    H = sum(heights)
    s = Svg(W, H)
    s.defs.append(f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>')
    s.open(extra='clip-path="url(#clip)"')
    y = 0
    for (label, bg, fg, placed, h), rh in zip(rows, heights):
        s.rect(0, y, W, rh + 1, bg)
        cx, cy = (174, y + 11) if wide else (pad, y + 38)
        s.text("M", 11.5 if wide else 12.5, label, pad + (18 if wide else 0), y + (rh / 2 + 4 if wide else 25), fg, track=.5 if wide else .8)
        for slug, name, px, py, cw in placed:
            s.rect(cx + px, cy + py, cw, ch, "#FFFFFF", ch / 2)
            if slug:
                icon(s, slug, cx + px + 12, cy + py + 8, 18)
            s.text("S", fs, name, cx + px + 13 + (25 if slug else 0), cy + py + 22.5, INK)
        y += rh
    if wide:  # a request going down through the layers and the answer coming back up
        s.line(f"M{pad + 4} 22V{H - 22}", INK, 2, 'stroke-dasharray="1 7" opacity=".55"')
        down = s.anim(track([(0, 20), (0, H - 20)], .5), "7s linear infinite")
        up = s.anim(track([(0, H - 20), (0, 20)], .5), "7s linear 3.5s infinite")
        s.add(f'<circle class="{down}" r="5" cx="{pad + 4}" fill="{VERM}" style="transform:translate(0,{n(H * .3)}px)"/>')
        s.add(f'<circle class="{up}" r="5" cx="{pad + 4}" fill="{MARI}" style="transform:translate(0,{n(H * .72)}px)"/>')
    s.close()
    return s, "My stack as layers, from screens down to cloud: " + "; ".join(f"{l.lower()}: " + ", ".join(nm for _, nm in c) for l, _, _, c in STRATA) + "."


# ------------------------------------------------------------------ work tiles (415 x 340 each)
TW, TH = 415, 340


def pill(s, key, size, label, x, cy, bg, fg, h=26, padx=11, anchor="start", extra=""):
    w = width(key, size, label) + 2 * padx
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    s.rect(x, cy - h / 2, w, h, bg, h / 2, extra)
    s.text(key, size, label, x + padx, cy + size * .35, fg)
    return x, w


def mover(s, pts, spec, shape, rest=.5, pause=0.0):
    """Something that travels along pts. With motion off it sits at `rest` along the way."""
    c = s.anim(track(pts, pause), spec)
    x, y = along(pts, rest)
    s.add(f'<g class="{c}" style="transform:translate({n(x)}px,{n(y)}px)">{shape}</g>')


def poly(pts):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)


def dot(r, fill):
    return f'<circle r="{n(r)}" fill="{fill}"/>'


def check(cx, cy, k, stroke, sw=2.4):
    return f'<path d="M{n(cx - 4 * k)} {n(cy)}l{n(3 * k)} {n(3 * k)}l{n(5.5 * k)} {n(-6.5 * k)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def tile_head(s, bg, fg, dim, tag, title, cap, edge=None):
    panel(s, 0, 0, TW, TH, bg, edge=edge)
    s.text("M", 12, tag, 24, 38, dim, track=.8)
    s.text("H", 25, title, 24, 70, fg)
    s.para("B", 14.5, cap, 24, 94, TW - 46, 19.5, fg)


def t_crm(s):
    tile_head(s, COBALT, PAPER, SKY, "UNIVEST  /  CRM", "Support and sales CRM",
              "Weighted queues decide which agent gets which lead, when to follow up and when to stop calling.")
    s.open(0, 150)
    for i in range(3):  # leads waiting
        x, y = 24 + i * 5, 76 - i * 7
        s.rect(x, y, 46, 30, PAPER, 5, f'stroke="{COBALT}" stroke-width="2"')
        s.line(f"M{x + 8} {y + 11}h18M{x + 8} {y + 19}h28", COBALT, 2.5)
    s.text("M", 10.5, "LEADS", 24, 130, SKY, track=.8)
    lanes = [(25, 9, 4), (85, 5.5, 2), (145, 2.5, 1)]
    for y, sw, _ in lanes:
        s.line(poly([(150, 85), (204, 85), (234, y), (262, y)]), "#8FA6F5", sw)
    s.line("M84 85H126", "#8FA6F5", 3)
    s.circle(150, 85, 25, PAPER)
    s.line("M138 85h9l8-9h7M147 85l8 9h7M147 85h15", COBALT, 2.6)
    s.text("M", 10.5, "ROUTER", 150, 130, SKY, "middle", track=.8)
    for y, sw, full in lanes:
        s.circle(282, y, 14, PAPER)
        s.circle(282, y - 3.5, 4.6, COBALT)
        s.add(f'<path d="M{273.5} {y + 9.5}a8.5 8.5 0 0 1 17 0z" fill="{COBALT}"/>')
        for k in range(4):
            x = 306 + k * 21.5
            if k < full:
                s.rect(x, y - 8, 16, 16, MARI, 4)
            else:
                s.rect(x + 1, y - 7, 14, 14, "none", 3.5, 'stroke="#8FA6F5" stroke-width="1.6"')
    s.text("M", 10.5, "AGENTS, BY WEIGHT", 391, 176, SKY, "end", track=.8)
    mover(s, [(74, 85), (126, 85)], "1.5s linear infinite", dot(5, MARI))
    for (y, _, _), delays in zip(lanes, ((0, 2, 4), (1, 3.6), (5,))):
        for d in delays:
            mover(s, [(174, 85), (204, 85), (234, y), (264, y)], f"6s linear {d}s infinite", dot(5, MARI), rest=.25 + d * .12, pause=.72)
    s.close()


def t_mf(s):
    tile_head(s, PAPER, INK, "#6B6250", "UNIVEST  /  MUTUAL FUNDS", "Mutual-fund investing",
              "Lumpsum, SIP, switch and redemption through BSE StarMF, on a SOAP client I wrote by hand.")
    s.open(0, 150)
    kinds = [("LUMPSUM", COBALT, PAPER), ("SIP", GREEN, INK), ("SWITCH", MARI, INK), ("REDEEM", VERM, INK)]
    for i, (k, bg, fg) in enumerate(kinds):
        y = i * 36
        s.line(poly([(116, y + 14), (134, y + 14), (152, 68), (170, 68)]), INK, 1.8)
        s.rect(24, y, 92, 28, bg, 7)
        s.text("X", 11.5, k, 70, y + 18.5, fg, "middle", track=.6)
    s.line("M170 68H292", INK, 1.8, 'stroke-dasharray="2 6"')
    s.rect(292, 26, 99, 84, INK, 12)
    s.text("H", 23, "BSE", 341.5, 66, PAPER, "middle")
    s.text("S", 14, "StarMF", 341.5, 88, MARI, "middle")
    s.text("M", 11, "<soap:Envelope>", 231, 36, INK, "middle")
    env = (f'<rect x="-23" y="-15" width="46" height="30" rx="4" fill="#fff" stroke="{INK}" stroke-width="2"/>'
           f'<path d="M-22 -13L0 3L22 -13" fill="none" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')
    mover(s, [(190, 68), (268, 68)], "3.2s ease-in-out infinite", env, rest=.55)
    back = [(341, 110), (341, 150), (182, 150)]
    s.line(poly(back), INK, 1.8, 'stroke-dasharray="2 6"')
    s.circle(166, 150, 14, GREEN)
    s.add(check(166, 150, 1.25, INK))
    s.text("M", 11, "ORDER STATUS", 196, 172, "#6B6250", track=.6)
    mover(s, back, "3.2s linear 1.6s infinite", dot(5, GREEN), rest=.7)
    s.close()


def t_recon(s):
    tile_head(s, INK, PAPER, "#8F9BB0", "UNIVEST  /  RECONCILIATION", "Reconciliation",
              "Reads the KFintech and CAMS feeds and shows which folio, unit or NAV disagrees with our books.", edge=INK3)
    s.open(0, 150)
    blue = "#7FA2FF"
    for x, t in ((36, "FOLIO"), (124, "UNITS"), (236, "NAV")):
        s.text("M", 10.5, t, x, 8, "#8F9BB0", track=.8)
    s.rect(307, 1, 14, 4, PAPER, 2)
    s.text("M", 10.5, "FEED", 326, 8, "#8F9BB0")
    s.rect(307, 13, 14, 4, blue, 2)
    s.text("M", 10.5, "BOOKS", 326, 20, "#8F9BB0")
    rows = [(52, 84, 84, 60, 60), (44, 92, 70, 52, 52), (58, 66, 66, 66, 66), (40, 78, 78, 58, 46), (50, 88, 88, 62, 62)]
    for i, (f, u1, u2, n1, n2) in enumerate(rows):
        y = 28 + i * 29
        s.rect(24, y, 367, 24, INK2, 7)
        s.rect(36, y + 9, f, 6, "#8F9BB0", 3)
        for x, a, b in ((124, u1, u2), (236, n1, n2)):
            bad = a != b
            s.rect(x, y + 6, a, 4.5, PAPER, 2)
            s.rect(x, y + 13.5, b, 4.5, VERM if bad else blue, 2)
            if bad:
                s.line(f"M{x + b + 3} {y + 15.7}H{x + a}", VERM, 1.5, 'stroke-dasharray="1.5 3"')
        bad = u1 != u2 or n1 != n2
        s.circle(373, y + 12, 8, VERM if bad else GREEN)
        s.add(f'<path d="M373 {y + 7.5}v5.5M373 {y + 16.4}v.2" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>' if bad else check(373, y + 12, .8, INK, 2))
    c = s.anim("".join(f"{p}%{{transform:translateY({r * 29}px)}}" for p, r in ((0, 0), (14, 0), (20, 1), (34, 1), (40, 2), (54, 2), (60, 3), (74, 3), (80, 4), (94, 4), (100, 0))), "9s ease-in-out infinite")
    s.add(f'<rect class="{c}" style="transform:translateY(29px)" x="24" y="28" width="367" height="24" rx="7" fill="none" stroke="{MARI}" stroke-width="2"/>')
    s.close()


def t_ads(s):
    tile_head(s, VERM, INK, "#5C140B", "UNIVEST  /  ADS", "Ads rule engine",
              "Who sees which ad, where and how often: JSON trees of AND / OR conditions, changed with no app release.")
    s.open(0, 150)
    leaves = [("segment = new", 16), ("screen = home", 68), ("screen = funds", 104), ("shown today < cap", 156)]
    OR, AND, OUT = (226, 86), (290, 86), (360, 86)
    routes = [[(176, 16), (268, 16), (290, 70)], [(176, 68), (204, 68), (212, 80)], [(176, 104), (204, 104), (212, 92)], [(176, 156), (268, 156), (290, 102)]]
    for r in routes:
        s.line(poly(r), INK, 2)
    s.line(poly([(246, 86), (270, 86)]) + poly([(312, 86), (334, 86)]), INK, 2)
    for t, y in leaves:
        s.rect(24, y - 14, 152, 28, PAPER, 8)
        s.text("M", 11.5, t, 34, y + 4, INK)
        s.circle(162, y, 7, GREEN)
        s.add(check(162, y, .7, INK, 1.8))
    for (x, y), t in ((OR, "OR"), (AND, "AND")):
        pill(s, "X", 12, t, x, y, INK, PAPER, h=30, padx=10, anchor="middle")
    pill(s, "X", 12, "SHOW", OUT[0] + 1, OUT[1], PAPER, INK, h=30, padx=10, anchor="middle")
    s.text("M", 10.5, "ILLUSTRATIVE RULE", 391, 176, "#5C140B", "end", track=.8)
    for i, r in enumerate(routes):
        mover(s, r, f"4.8s linear {i * .25:.2f}s infinite", dot(4.5, PAPER), rest=.5, pause=.6)
    mover(s, [(246, 86), (270, 86)], "4.8s linear 1.5s infinite", dot(4.5, PAPER), pause=.8)
    mover(s, [(312, 86), (334, 86)], "4.8s linear 2.6s infinite", dot(4.5, PAPER), pause=.8)
    s.close()


def t_otp(s):
    tile_head(s, MARI, INK, "#6A4A00", "UNIVEST  /  SIGN-IN", "One-tap sign-in",
              "OTPless first, with a normal OTP as the fallback. Rolled out by cohort, behind a kill switch.")
    s.open(0, 150)
    s.rect(24, 6, 50, 112, PAPER, 10, f'stroke="{INK}" stroke-width="2.5"')
    s.line("M42 15h14", INK, 2.5)
    s.rect(32, 74, 34, 16, INK, 8)
    rip = s.anim("0%{transform:scale(.4);opacity:.9}70%,100%{transform:scale(1.9);opacity:0}", "2.4s ease-out infinite", "transform-box:fill-box;transform-origin:center")
    s.add(f'<circle class="{rip}" cx="49" cy="82" r="12" fill="none" stroke="{INK}" stroke-width="2" opacity="0"/>')
    s.circle(49, 82, 4, MARI)
    top = [(74, 44), (330, 44)]
    s.line(poly(top), INK, 2)
    x, w = pill(s, "X", 12, "ONE TAP", 104, 44, INK, MARI, h=32, padx=14)
    fall = [(x + w / 2, 60), (x + w / 2, 98)]
    s.line(poly(fall), INK, 2, 'stroke-dasharray="2 6"')
    s.text("M", 10.5, "IF IT FAILS", x + w / 2 + 14, 83, "#6A4A00", track=.6)
    for k in range(4):
        bx = 104 + k * 27
        s.rect(bx, 98, 22, 30, PAPER, 5, f'stroke="{INK}" stroke-width="2"')
        s.circle(bx + 11, 113, 3, INK)
    s.text("M", 10.5, "OTP", 220, 117, "#6A4A00", track=.6)
    s.line("M252 113H300V44", INK, 2)
    s.circle(352, 44, 22, INK)
    s.add(check(352, 44, 1.9, MARI, 3.2))
    s.text("M", 10.5, "SIGNED IN", 352, 84, "#6A4A00", "middle", track=.6)
    # controls
    s.rect(24, 150, 40, 22, INK, 11)
    s.circle(53, 161, 7.5, MARI)
    s.text("M", 10.5, "KILL SWITCH", 72, 165, INK, track=.6)
    s.text("M", 10.5, "COHORTS", 222, 165, INK, track=.6)
    for k in range(8):
        cx = 290 + k * 14.2
        if k < 3:
            s.circle(cx, 161, 5, INK)
        else:
            s.circle(cx, 161, 4.2, "none", f'stroke="{INK}" stroke-width="1.6"')
    mover(s, [(210, 44), (328, 44)], "3.6s linear infinite", dot(5, INK), rest=.5, pause=.45)
    mover(s, [(x + w / 2, 62), (x + w / 2, 96)], "3.6s linear 1.2s infinite", dot(4.5, VERM), pause=.7)
    mover(s, [(254, 113), (300, 113), (300, 48)], "3.6s linear 2.2s infinite", dot(4.5, VERM), rest=.4, pause=.55)
    s.close()


def t_ban(s):
    tile_head(s, DGREEN, PAPER, "#8FD3B6", "UNIVEST  /  F&O", "F&O ban list",
              "Two independent feeds, cross-checked before the market opens. It knows the holidays.")
    s.open(0, 150)
    mint = "#8FD3B6"
    for y, t in ((2, "FEED A"), (92, "FEED B")):
        s.add(f'<path d="M24 {y + 5}a5 5 0 0 1 5-5h26l13 13v36a5 5 0 0 1-5 5h-34a5 5 0 0 1-5-5z" fill="{PAPER}"/><path d="M55 {y}v13h13z" fill="{PAPER3}"/>')
        s.line(f"M32 {y + 24}h28M32 {y + 33}h28M32 {y + 42}h18", DGREEN, 2.5)
        s.text("M", 10.5, t, 24, y + 72, mint, track=.8)
    ra, rb = [(68, 31), (118, 31), (150, 76)], [(68, 121), (118, 121), (150, 98)]
    for r in (ra, rb):
        s.line(poly(r), mint, 2)
    s.circle(166, 87, 21, PAPER)
    s.line("M157 82h18M157 92h18", DGREEN, 3.4)
    s.line("M187 87H228", mint, 2)
    s.circle(266, 87, 38, PAPER)
    for k in range(12):
        a = math.radians(k * 30)
        r1 = 29 if k % 3 else 26
        s.line(f"M{n(266 + r1 * math.sin(a))} {n(87 - r1 * math.cos(a))}L{n(266 + 33 * math.sin(a))} {n(87 - 33 * math.cos(a))}", DGREEN, 2.2 if k % 3 == 0 else 1.4)
    a = math.radians(240)
    s.line(f"M266 87L{n(266 + 19 * math.sin(a))} {n(87 - 19 * math.cos(a))}", DGREEN, 4)
    s.line("M266 87V60", DGREEN, 2.6)
    s.circle(266, 87, 3.6, VERM)
    s.text("X", 12, "08:00 IST", 266, 146, PAPER, "middle", track=.6)
    s.line("M304 87H334", mint, 2)
    s.rect(338, 52, 53, 70, PAPER, 6)
    for k in range(4):
        s.line(f"M347 {66 + k * 13.5}h{(30, 22, 34, 26)[k]}", DGREEN, 2.5)
    s.text("M", 10.5, "BAN LIST", 391, 146, mint, "end", track=.8)
    for k in range(7):  # the week: weekend dimmed, one holiday struck
        x = 98 + k * 19
        if k == 2:
            s.rect(x, 158, 15, 15, VERM, 3.5)
            s.line(f"M{x + 4} {162}l7 7M{x + 11} {162}l-7 7", DGREEN, 2)
        else:
            s.rect(x, 158, 15, 15, mint if k < 5 else "none", 3.5, "" if k < 5 else f'stroke="{mint}" stroke-width="1.4" opacity=".6"')
    s.text("M", 10.5, "SKIPS HOLIDAYS", 238, 170, mint, track=.8)
    for r, d in ((ra, 0), (rb, .5)):
        mover(s, r, f"3s linear {d}s infinite", dot(4.5, MARI), rest=.45)
    mover(s, [(189, 87), (226, 87)], "3s linear 1.6s infinite", dot(4.5, MARI), pause=.5)
    mover(s, [(306, 87), (334, 87)], "3s linear 2.2s infinite", dot(4.5, MARI), pause=.6)
    s.close()


def _candles():
    """Fifteen made-up one-minute candles (open, high, low, close). The larger ones are real roll-ups of these."""
    import random
    rnd = random.Random(8)
    out, p = [], 30
    for _ in range(15):
        o = p
        c = max(8, min(92, o + rnd.uniform(-15, 21)))
        out.append((o, max(o, c) + rnd.uniform(1, 9), min(o, c) - rnd.uniform(1, 9), c))
        p = c
    return out


def t_candles(s):
    tile_head(s, SKY, INK, "#3B4B77", "UNIVEST  /  MARKET DATA", "Candles and live prices",
              "Candles from one minute up to monthly. Trade cards refuse a live price older than five seconds.")
    s.open(0, 150)
    up, down = "#0C8A5D", "#D93A25"
    one = _candles()
    group = lambda cs: (cs[0][0], max(c[1] for c in cs), min(c[2] for c in cs), cs[-1][3])
    five = [group(one[i:i + 5]) for i in range(0, 15, 5)]
    rows = [("1 MIN", one, 12.4, 7, 0), ("5 MIN", five, 62, 20, 62), ("15 MIN", [group(one)], 186, 34, 124)]
    lo, hi = min(c[2] for c in one), max(c[1] for c in one)
    for label, cs, step, bw, y0 in rows:
        Y = lambda v: y0 + 2 + (hi - v) / (hi - lo) * 46
        s.text("M", 10.5, label, 24, y0 + 30, "#3B4B77", track=.4)
        for i, (o, h, l, c) in enumerate(cs):
            x = 76 + step * (i + .5)
            col = up if c >= o else down
            s.line(f"M{n(x)} {n(Y(h))}V{n(Y(l))}", col, 1.6)
            last = label == "1 MIN" and i == len(cs) - 1
            cls = ""
            if last:
                cls = s.anim("0%,100%{transform:scaleY(1)}50%{transform:scaleY(.45)}", "2.5s ease-in-out infinite", "transform-box:fill-box;transform-origin:bottom")
            s.add(f'<rect class="{cls}" x="{n(x - bw / 2)}" y="{n(Y(max(o, c)))}" width="{bw}" height="{n(max(abs(Y(o) - Y(c)), 4))}" rx="1.5" fill="{col}"/>')
        if y0:
            s.line(f"M76 {y0 - 6}H262", "#3B4B77", 1, 'stroke-dasharray="1 5" opacity=".7"')
    # trade card
    s.rect(280, 0, 111, 176, "#fff", 12)
    blink = s.anim("0%,100%{opacity:1}50%{opacity:.25}", "2s ease-in-out infinite")
    s.add(f'<circle class="{blink}" cx="295" cy="19" r="4.5" fill="{down}"/>')
    s.text("X", 10.5, "LIVE PRICE", 305, 23, INK, track=.6)
    s.line("M292 66l10-8 9 5 11-14 10 9 11-12 9 6 14-13", up, 2.4)
    s.line("M292 78H379", INK, 1, 'opacity=".2"')
    C = 2 * math.pi * 24
    s.circle(335.5, 118, 24, "none", f'stroke="{INK}" stroke-opacity=".12" stroke-width="6"')
    ring = s.anim(f"0%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:{C:.1f}}}", "5s linear infinite")
    s.add(f'<circle class="{ring}" cx="335.5" cy="118" r="24" fill="none" stroke="{up}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C * .3:.1f}" transform="rotate(-90 335.5 118)"/>')
    s.text("X", 15, "5s", 335.5, 123.5, INK, "middle")
    s.text("M", 10, "THEN IT IS STALE", 335.5, 164, "#3B4B77", "middle")
    s.close()


def t_algo(s):
    tile_head(s, INK, PAPER, "#8F9BB0", "UNIVEST  /  ALGO TRADING", "Algo trading",
              "Strategy baskets, plans, orders and positions, plus the CMS screens the team runs them from.", edge=INK3)
    s.open(0, 150)
    xs = [24, 119.6, 215.3, 311]
    for x, t in zip(xs, ("BASKET", "PLAN", "ORDERS", "POSITIONS")):
        s.text("M", 10.5, t, x, 9, "#8F9BB0", track=.8)
        s.rect(x, 20, 80, 156, INK2, 10)
    for x in xs[:3]:
        s.line(f"M{x + 84} 98h8m-4-4l4 4l-4 4", "#8F9BB0", 1.8)
    x = xs[0]  # basket: legs, long and short
    for k, (upw, wd) in enumerate(((1, 34), (0, 26), (1, 40), (0, 30))):
        y = 36 + k * 34
        col = GREEN if upw else VERM
        s.shape(f"M{x + 12} {y + 13}l7-11l7 11z" if upw else f"M{x + 12} {y + 2}l7 11l7-11z", col)
        s.rect(x + 32, y + 3, wd, 4.5, PAPER, 2)
        s.rect(x + 32, y + 11, wd * .6, 4.5, "#5B6880", 2)
    x = xs[1]  # plans: three tiers, one chosen
    for k, (h, on) in enumerate(((30, 0), (42, 1), (34, 0))):
        y = (34, 72, 122)[k]
        s.rect(x + 10, y, 60, h, MARI if on else "none", 7, "" if on else 'stroke="#5B6880" stroke-width="1.6"')
        s.rect(x + 18, y + 9, 26, 4.5, INK if on else PAPER, 2)
        s.rect(x + 18, y + 18, 40, 4.5, INK if on else "#5B6880", 2, 'opacity=".6"' if on else "")
    x = xs[2]  # orders: pending turns filled
    for k in range(5):
        y = 38 + k * 27
        if k >= 3:
            c = s.anim(f"0%,35%{{fill:{MARI}}}50%,100%{{fill:{GREEN}}}", f"4s linear {(k - 3) * 1.2:.1f}s infinite")
            s.add(f'<circle class="{c}" cx="{x + 17}" cy="{y + 6}" r="5.5" fill="{MARI}"/>')
        else:
            s.circle(x + 17, y + 6, 5.5, GREEN)
        s.rect(x + 30, y + 1, (34, 28, 38, 24, 32)[k], 4.5, PAPER, 2)
        s.rect(x + 30, y + 9, (20, 30, 18, 26, 22)[k], 4.5, "#5B6880", 2)
    x = xs[3]  # positions: around a zero line
    s.line(f"M{x + 10} 104h60", "#5B6880", 1.4)
    for k, v in enumerate((34, -18, 52, 22, -30)):
        bx = x + 12 + k * 11.6
        c = s.anim("0%,100%{transform:scaleY(1)}50%{transform:scaleY(" + str((.7, 1.25, .85, 1.2, .75)[k]) + ")}", f"{3 + k * .4:.1f}s ease-in-out infinite", f"transform-box:fill-box;transform-origin:{'bottom' if v > 0 else 'top'}")
        s.add(f'<rect class="{c}" x="{n(bx)}" y="{104 - v if v > 0 else 104}" width="8" height="{abs(v)}" rx="2" fill="{GREEN if v > 0 else VERM}"/>')
    s.close()


TILES = [("crm", t_crm, "Support and sales CRM: leads pass through a router into weighted agent queues."),
         ("mf", t_mf, "Mutual-fund investing: lumpsum, SIP, switch and redeem orders travel in a SOAP envelope to BSE StarMF and a status comes back."),
         ("recon", t_recon, "Reconciliation: rows from the registrar feed compared with our books, with a units mismatch and a NAV mismatch flagged."),
         ("ads", t_ads, "Ads rule engine: conditions joined by OR and AND decide whether an ad is shown."),
         ("otp", t_otp, "One-tap sign-in: one tap first, OTP if it fails, with a kill switch and cohorts."),
         ("ban", t_ban, "F&O ban list: two feeds are cross-checked and the list is published at 08:00 IST, skipping holidays."),
         ("candles", t_candles, "Market data: one-minute candles roll up into larger candles; a live price goes stale after five seconds."),
         ("algo", t_algo, "Algo trading: basket, plan, orders and positions.")]


def work(i, wide):
    """Two tiles: side by side on desktop, stacked on a phone."""
    a, b = TILES[2 * i], TILES[2 * i + 1]
    s = Svg(WIDE, TH) if wide else Svg(TW, 2 * TH + GAP + 3)
    a[1](s)
    s.open(TW + GAP, 0) if wide else s.open(0, TH + GAP + 3)
    b[1](s)
    s.close()
    return s, a[2] + " " + b[2]


# ------------------------------------------------------------------ after-work projects (one band each)
IW, IH = 420, 312  # every illustration is drawn in this box


def i_bespoke(s):
    ivory, terra, deep, olive, ink = "#F7F4EF", "#B4552D", "#9A4525", "#5B6349", "#1C1917"
    s.rect(0, 0, IW, IH, ivory, 16)
    s.add(f'<ellipse cx="220" cy="197" rx="118" ry="7" fill="#EBD6C8"/>')
    s.rect(40, 40, 84, 100, "#DCE7EC", 3, f'stroke="{ink}" stroke-width="2.5"')
    s.line("M82 40v100M40 90h84", ink, 2)
    s.rect(150, 44, 46, 56, "#fff", 2, f'stroke="{ink}" stroke-width="2.5"')
    s.shape("M153 97q12-26 22-12q8-12 18 12z", olive)
    s.circle(184, 58, 5, "#E7B45A")
    s.line("M214 92h80", ink, 2.5)
    for x, w, h, c in ((220, 9, 30, terra), (231, 8, 24, olive), (241, 10, 34, ink), (253, 8, 27, "#E7B45A"), (270, 16, 12, deep)):
        s.rect(x, 91 - h, w, h, c, 1.5)
    glow = s.anim("0%,100%{opacity:.25}50%{opacity:.6}", "4s ease-in-out infinite")
    s.add(f'<circle class="{glow}" cx="342" cy="84" r="38" fill="#F3D48B" opacity=".45"/>')
    s.line("M342 80V190M330 190h24", ink, 2.5)
    s.shape("M322 82h40l-8-32h-24z", "#E7B45A")
    s.rect(150, 116, 140, 46, deep, 12)
    s.rect(132, 138, 24, 46, terra, 10)
    s.rect(284, 138, 24, 46, terra, 10)
    s.rect(146, 150, 148, 32, terra, 8)
    s.line("M220 152v28", deep, 2)
    s.line("M150 184v6M290 184v6", ink, 3)
    s.shape("M372 190h22l-3-22h-16z", olive)
    for d in ("M383 168q-16-14-10-36q12 14 10 36z", "M383 168q14-16 8-40q-12 16-8 40z", "M383 168q-2-24 0-46q8 22 0 46z"):
        s.shape(d, "#7B8763")
    s.line("M24 190H396", ink, 2.5)
    xs = [44, 127, 210, 293, 376]
    s.line(f"M{xs[0]} 246H{xs[-1]}", ink, 2)
    for x, t in zip(xs, ("ENQUIRY", "DESIGN", "QUOTE", "SITE WORK", "INVOICE")):
        s.circle(x, 246, 7, ivory, f'stroke="{ink}" stroke-width="2"')
        s.text("M", 10.5, t, x, 274, ink, "middle", track=.5)
    kf = "".join(f"{p}%{{transform:translateX({xs[k] - xs[0]}px)}}" for p, k in ((0, 0), (10, 0), (20, 1), (30, 1), (40, 2), (50, 2), (60, 3), (70, 3), (80, 4), (94, 4), (100, 0)))
    c = s.anim(kf, "10s ease-in-out infinite")
    s.add(f'<circle class="{c}" style="transform:translateX({xs[2] - xs[0]}px)" cx="{xs[0]}" cy="246" r="10" fill="{terra}"/>')


def i_yloo(s):
    teal, dark = "#0E5E6F", "#0A4857"
    s.circle(338, 70, 36, MARI)
    s.shape("M170 206L250 92L300 160L346 112L420 206z", dark)
    s.shape("M250 92l14 20l-12-4l-10 10l-8-4z", PAPER)
    s.shape("M346 112l12 15l-10-3l-9 8l-5-4z", PAPER)
    path = [(8, 118), (60, 84), (120, 58), (180, 42), (236, 36)]
    s.line(poly(path), PAPER, 2, 'stroke-dasharray="1 8"')
    plane = f'<path d="M-13 3L13 -6L4 9L0 3z" fill="{PAPER}"/>'
    mover(s, path, "6s linear infinite", plane, rest=.62)
    s.rect(14, 146, 300, 150, PAPER, 14)
    s.circle(14, 216, 9, teal)
    s.circle(314, 216, 9, teal)
    s.line("M32 216H296", INK, 1.6, 'stroke-dasharray="2 6" opacity=".5"')
    s.text("M", 10.5, "YOUR TRIP", 36, 174, "#6B6250", track=.8)
    s.circle(41, 194, 5, teal)
    s.line("M52 194H232", teal, 2, 'stroke-dasharray="2 6"')
    s.add(f'<path d="M240 194m0-7a7 7 0 0 1 7 7c0 5-7 12-7 12s-7-7-7-12a7 7 0 0 1 7-7z" fill="{VERM}"/>')
    s.text("M", 10.5, "PART PAYMENT", 36, 240, "#6B6250", track=.8)
    s.rect(36, 250, 256, 16, "#DCEBEA", 8)
    s.rect(36, 250, 100, 16, teal, 8)
    fill = s.anim("0%,45%{transform:scaleX(0)}65%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}", "7s ease-in-out infinite", "transform-box:fill-box;transform-origin:left")
    s.add(f'<rect class="{fill}" style="transform:scaleX(0)" x="128" y="250" width="164" height="16" rx="8" fill="{GREEN}"/>')
    s.rect(36, 250, 100, 16, teal, 8)
    s.text("X", 10.5, "PAID NOW", 36, 284, teal, track=.5)
    s.text("X", 10.5, "THE REST LATER", 292, 284, "#6B6250", "end", track=.5)


def i_teacher(s):
    board, wood, chalk, gold = "#0F3D2E", "#6B4520", "#F4F1E8", "#FFD27D"
    s.rect(0, 0, IW, 300, wood, 10)
    s.rect(11, 11, IW - 22, 272, board, 4)
    s.rect(-6, 292, IW + 12, 16, "#83572B", 5)
    s.rect(60, 286, 30, 7, chalk, 3)
    s.rect(98, 286, 20, 7, gold, 3)
    s.text("C", 44, "Pythagoras", 34, 66, chalk)
    u = "M34 80q40-7 78 0t84-2"
    draw = s.anim("0%{stroke-dashoffset:170}30%,100%{stroke-dashoffset:0}", "6s ease-out infinite")
    s.add(f'<path class="{draw}" d="{u}" fill="none" stroke="{gold}" stroke-width="3" stroke-linecap="round" stroke-dasharray="170"/>')
    s.line("M46 244H180V124z", chalk, 3.2)
    s.line("M164 244v-16h16", chalk, 2.4)
    s.text("C", 28, "a", 108, 270, gold, "middle")
    s.text("C", 28, "b", 190, 168, gold)
    s.text("C", 28, "c", 96, 176, gold, "middle")
    s.text("C", 40, "a² + b² = c²", 392, 140, chalk, "end")
    # it speaks
    s.shape("M352 46h9l11-9v32l-11-9h-9z", chalk)
    for k, r in enumerate((9, 16)):
        w = s.anim("0%,100%{opacity:.25}50%{opacity:1}", f"1.6s ease-in-out {k * .3}s infinite")
        s.add(f'<path class="{w}" d="M{378 + k * 0} {53 - r}a{r} {r} 0 0 1 0 {2 * r}" fill="none" stroke="{chalk}" stroke-width="2.6" stroke-linecap="round"/>')
    bob = s.anim("0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}", "3.2s ease-in-out infinite")
    s.add(f'<g class="{bob}">')
    s.shape("M218 190a14 14 0 0 1 14-14h152a14 14 0 0 1 14 14v36a14 14 0 0 1-14 14h-10l8 18l-30-18h-120a14 14 0 0 1-14-14z", gold)
    s.text("S", 16, "Wait, why squared?", 236, 205, INK)
    s.text("M", 10, "A DOUBT, MID-LESSON", 236, 226, "#5A3A1A", track=.5)
    s.add("</g>")


def i_vaani(s):
    n9, n1, n6, rose, indigo = "#14142B", "#F7F7FB", "#6E6E85", "#E11D48", "#3730A3"
    s.rect(4, 4, 142, 304, n9, 24)
    s.rect(11, 11, 128, 290, n1, 18)
    blink = s.anim("0%,100%{opacity:1}50%{opacity:.2}", "1.8s ease-in-out infinite")
    s.add(f'<circle class="{blink}" cx="30" cy="38" r="5" fill="{rose}"/>')
    s.text("X", 10.5, "RECORDING", 41, 42, n9, track=.5)
    x = 20
    for t, on, key in (("Auto", 1, "S"), ("हिंदी", 0, "N"), ("Eng", 0, "S")):
        w = width(key, 11, t) + 12
        s.rect(x, 58, w, 22, indigo if on else "#fff", 11, "" if on else 'stroke="#DEDEE8" stroke-width="1.2"')
        s.text(key, 11, t, x + 6, 73, "#fff" if on else n9)
        x += w + 4
    hs = (14, 30, 52, 24, 66, 40, 78, 34, 58, 22, 46, 28, 12)
    for k, h in enumerate(hs):
        c = s.anim("0%,100%{transform:scaleY(1)}50%{transform:scaleY(" + str((.4, 1.5, .6, 1.8, .5, 1.3, .45, 1.6, .7, 1.9, .6, 1.4, 1.8)[k]) + ")}", f"{.9 + (k * 7 % 5) * .17:.2f}s ease-in-out infinite", "transform-box:fill-box;transform-origin:center")
        s.add(f'<rect class="{c}" x="{n(24 + k * 8)}" y="{n(150 - h / 2)}" width="5" height="{h}" rx="2.5" fill="{rose}"/>')
    s.circle(75, 250, 25, rose)
    s.rect(66, 241, 18, 18, "#fff", 4)
    s.line("M152 156H176", PAPER, 2, 'stroke-dasharray="1 6"')
    mover(s, [(150, 156), (178, 156)], "1.8s linear infinite", dot(4.5, MARI))
    s.rect(182, 4, 238, 304, "#fff", 16)
    s.text("M", 10.5, "TRANSCRIPT", 198, 32, n6, track=.8)
    s.rect(354, 18, 52, 20, "#FEF3C7", 10)
    s.text("X", 9.5, "SAMPLE", 380, 31.5, "#B45309", "middle", track=.5)
    rows = [("S1", "#0F766E", "N", "कल दस बजे मीटिंग रखें?"), ("You", "#0369A1", "S", "Done, I'll send the invite."), ("S1", "#0F766E", "N", "ठीक है, thanks!")]
    for k, (who, col, key, line) in enumerate(rows):
        y = 50 + k * 40
        s.text("X", 10, who.upper(), 198, y + 9, col, track=.5)
        s.rect(198, y + 14, 3, 18, col, 1.5)
        s.text(key, 15 if key == "N" else 14.5, line, 208, y + 29, n9)
    s.line("M198 176H404", "#DEDEE8", 1.4)
    s.text("M", 10.5, "SUMMARY", 198, 198, n6, track=.8)
    s.text("B", 14, "Meeting set for 10 tomorrow.", 198, 218, n9)
    s.text("M", 10.5, "YOUR TASKS", 198, 248, n6, track=.8)
    s.rect(198, 258, 18, 18, "#E0E7FF", 5, f'stroke="{indigo}" stroke-width="1.8"')
    tick = s.anim("0%,30%{stroke-dashoffset:16}45%,100%{stroke-dashoffset:0}", "5s ease-out infinite")
    s.add(f'<path class="{tick}" d="M202.500 267l3.500 3.500l6.500-7.500" fill="none" stroke="{indigo}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16"/>')
    s.text("S", 14.5, "Send the invite", 224, 272, n9)


def i_prenew(s):
    navy2, brand, gold, pale = "#1E3667", "#4560D6", "#F59E0B", "#DBE3FB"
    s.rect(0, 0, IW, 170, navy2, 16)
    s.line("M30 146H390", "#93A6EF", 2, 'stroke-dasharray="14 10" opacity=".7"')
    s.shape("M50 124L58 98Q62 86 82 82L146 74L184 44Q192 38 206 38H276Q290 38 300 46L336 76L372 84Q390 88 390 104V124Z", "#EEF2FD")
    s.shape("M198 48L164 76H238V48Z", "#93A6EF")
    s.shape("M248 48V76H322L294 48Z", "#93A6EF")
    s.line("M243 78V122", navy2, 1.6, 'opacity=".5"')
    s.rect(372, 96, 18, 9, VERM, 3)
    s.rect(50, 100, 14, 9, gold, 3)
    for cx in (124, 320):
        s.circle(cx, 124, 24, INK)
        s.circle(cx, 124, 11, pale)
    for k, (x, y) in enumerate(((104, 88), (238, 42), (276, 100), (320, 124))):
        ring = s.anim("0%{transform:scale(.5);opacity:1}80%,100%{transform:scale(2.3);opacity:0}", f"2.8s ease-out {k * .7:.1f}s infinite", "transform-box:fill-box;transform-origin:center")
        s.add(f'<circle class="{ring}" cx="{x}" cy="{y}" r="9" fill="none" stroke="{gold}" stroke-width="2.4" opacity="0"/>')
        s.circle(x, y, 9, gold, f'stroke="{navy2}" stroke-width="2.5"')
        s.text("X", 10, str(k + 1), x, y + 3.6, INK, "middle")
    s.rect(0, 184, 200, 128, "#fff", 14)
    s.text("M", 10.5, "EVALUATION", 16, 208, "#52607F", track=.8)
    for k, (t, ok) in enumerate((("Engine", 1), ("Body", 1), ("Glass", 1), ("Tyres", 0))):
        y = 230 + k * 21.5
        s.text("X", 10, str(k + 1), 16, y, "#52607F")
        s.text("S", 14, t, 32, y, INK)
        s.circle(178, y - 5, 8, "#10B981" if ok else gold)
        s.add(check(178, y - 5, .8, "#fff", 2) if ok else f'<path d="M178 {y - 9.5}v5.5M178 {y - .7}v.2" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
    s.rect(220, 184, 200, 128, brand, 14)
    s.text("M", 10.5, "DEALER AUCTION", 236, 208, pale, track=.8)
    for k, h in enumerate((22, 34, 44, 58, 70)):
        x = 238 + k * 27
        last = k == 4
        c = s.anim("0%,100%{transform:scaleY(1)}50%{transform:scaleY(.82)}", "2.6s ease-in-out infinite", "transform-box:fill-box;transform-origin:bottom") if last else ""
        s.add(f'<rect class="{c}" x="{x}" y="{298 - h}" width="19" height="{h}" rx="4" fill="{gold if last else pale}"/>')
    s.text("X", 10, "TOP BID", 404, 222, gold, "end", track=.5)


FEATURES = [
    dict(key="bespoke", bg="#B4552D", fg="#F7F4EF", dim="#F3D2C2", tfont="F", tsize=54, title="BeSpoke", draw=i_bespoke,
         tag="AFTER WORK  /  LIVE", text="Interior design from the first enquiry to the final invoice. Homeowners, designers, vendors and admins each get their own portal, and there are two Flutter apps.",
         stack="SPRING BOOT  /  NEXT.JS  /  FLUTTER", go="bespokedesign.in", pill=("#F7F4EF", "#1C1917"),
         alt="BeSpoke, an interior-design platform that runs from enquiry to design, quote, site work and invoice. Opens bespokedesign.in."),
    dict(key="vaani", bg="#3730A3", fg="#FFFFFF", dim="#C7CCFF", tfont="D", tsize=58, title="Vaani", draw=i_vaani,
         tag="AFTER WORK  /  CODE ON GITHUB", text="Records a conversation in Hindi, English or a mix of both, and gives back the transcript, who said what, a summary and your tasks.",
         stack="FLUTTER  /  FASTAPI  /  CLAUDE", go="github.com/shivansh179/vaani-app", pill=("#F59E0B", "#14142B"),
         alt="Vaani: a phone recording a conversation, and the result with a sample Hindi and English transcript, a summary and a task. Opens the app's code."),
    dict(key="teacher", bg="#1B1F24", fg="#F4F1E8", dim="#9FB3A8", tfont="C", tsize=62, title="AI Teacher", draw=i_teacher, edge=INK3,
         tag="AFTER WORK  /  IN PROGRESS", text="A blackboard that writes and speaks a lesson. Interrupt it with a doubt and it stops, explains, then carries on from where it was.",
         stack="NEXT.JS  /  SPRING BOOT  /  LLMS", go=None, pill=None,
         alt="AI Teacher: a blackboard with a chalk lesson on Pythagoras, a speaker icon, and a student's doubt in a speech bubble."),
    dict(key="yloo", bg="#0E5E6F", fg="#F5EFE2", dim="#A9D6DC", tfont="D", tsize=58, title="Yloo Trips", draw=i_yloo,
         tag="AFTER WORK  /  LIVE", text="Travel booking with part payments: pay some of the trip now and the rest later.",
         stack="SPRING BOOT  /  NEXT.JS  /  CLOUD RUN", go="ylootrips.com", pill=(MARI, INK),
         alt="Yloo Trips: a trip ticket with a part-payment bar, paid now and the rest later. Opens ylootrips.com."),
    dict(key="prenew", bg="#16294F", fg="#FFFFFF", dim="#BCC9F6", tfont="D", tsize=58, title="Prenew365", draw=i_prenew, edge="#2A4072",
         tag="AFTER WORK  /  FRONT END", text="Used-car evaluation and dealer auctions. I built the front end.",
         stack="NEXT.JS  /  TYPESCRIPT", go="pre-new-frontend.vercel.app", pill=("#F59E0B", INK),
         alt="Prenew365: a car with numbered inspection points, an evaluation checklist and a dealer auction with rising bids. Opens the site."),
]


def feature(f, wide):
    tw = 326 if wide else TW - 48
    x = 38 if wide else 24
    lines = wrap("B", 16, f["text"], tw)
    if wide:
        W, H = WIDE, IH + 48
        block = f["tsize"] * .98 + 34 + len(lines) * 23 + 8 + (56 if f["go"] else 4)
        y_tag = (H - block) / 2 + 6
        y_title = y_tag + f["tsize"] * .98
    else:
        W = TW
        y_tag, y_title = 44, 44 + f["tsize"] * .98
    y_text = y_title + 34
    y_stack = y_text + len(lines) * 23 + 8
    y_pill = y_stack + 40
    if not wide:
        y_ill = (y_pill + 34 if f["go"] else y_stack + 26)
        k = (TW - 48) / IW
        H = y_ill + IH * k + 24
    s = Svg(W, H)
    panel(s, 0, 0, W, H, f["bg"], edge=f.get("edge"))
    s.text("M", 12, f["tag"], x, y_tag, f["dim"], track=.8)
    s.text(f["tfont"], f["tsize"], f["title"], x - 2, y_title, f["fg"])
    if f["key"] == "vaani":
        s.text("N", 30, "वाणी", x + width("D", f["tsize"], "Vaani") + 14, y_title - 4, "#F59E0B")
    for i, ln in enumerate(lines):
        s.text("B", 16, ln, x, y_text + i * 23, f["fg"])
    s.text("M", 11.5, f["stack"], x, y_stack, f["dim"], track=.6)
    if f["go"]:
        bg, fg = f["pill"]
        px, pw = pill(s, "S", 14.5, f["go"], x, y_pill, bg, fg, h=32, padx=15)
        s.line(f"M{px + pw + 12} {y_pill + 5}l10-10m-8 0h8v8", f["fg"], 2.4)
    if wide:
        s.open(W - IW - 24, 24)
    else:
        s.add(f'<g transform="translate(24 {n(y_ill)}) scale({k:.4f})">')
    f["draw"](s)
    s.close()
    return s, f["alt"]


# ------------------------------------------------------------------ contact buttons
BUTTONS = [("portfolio", "Portfolio", "shivansh-shukla.vercel.app", MARI, INK),
           ("linkedin", "LinkedIn", "in/shivansh-shukla", COBALT, PAPER),
           ("email", "Email", "shivansh.shukla.2508@gmail.com", VERM, INK)]


def button(b, wide):
    key, title, sub, bg, fg = b
    W, H = (272, 96) if wide else (132, 104)
    s = Svg(W, H)
    panel(s, 0, 0, W, H, bg, r=16)
    if wide:
        s.text("H", 25, title, 20, 43, fg)
        s.text("M", 10.8 if len(sub) > 26 else 11.5, sub, 20, 70, fg)
        s.line(f"M{W - 38} 44l14-14m-11 0h11v11", fg, 2.8)
    else:
        s.text("H", 24, title, 14, 44, fg)
        s.line("M16 84l14-14m-11 0h11v11", fg, 3)
    return s, title


def write(name, made):
    s, alt = made
    (OUT / f"{name}.svg").write_text(s.render(alt))
    return alt


def main():
    OUT.mkdir(exist_ok=True)
    alts = {}
    for wide in (True, False):
        sfx = "" if wide else "-narrow"
        alts["hero"] = write("hero" + sfx, hero(wide))
        alts["stack"] = write("stack" + sfx, stack(wide))
        for i in range(4):
            alts[f"work-{i + 1}"] = write(f"work-{i + 1}{sfx}", work(i, wide))
        for f in FEATURES:
            alts[f["key"]] = write(f["key"] + sfx, feature(f, wide))
        for b in BUTTONS:
            write("go-" + b[0] + sfx, button(b, wide))
    (HERE / ".cache" / "alts.json").write_text(json.dumps(alts, indent=1))


if __name__ == "__main__":
    main()
