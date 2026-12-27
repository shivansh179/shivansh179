"""Small SVG kit for the profile README.

GitHub shows README SVGs as <img>, so they cannot load web fonts. Every piece of text is
therefore shaped with HarfBuzz and written as outlines: each glyph once in <defs>, then <use>.
Fonts are open-licensed (OFL) and are downloaded into build/.cache on first run.
"""
import html, math, pathlib, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb

HERE = pathlib.Path(__file__).parent
CACHE = HERE / ".cache"
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
SOURCES = {
    "bricolage": "bricolagegrotesque/BricolageGrotesque%5Bopsz%2Cwdth%2Cwght%5D.ttf",
    "jbmono": "jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    "caveat": "caveat/Caveat%5Bwght%5D.ttf",
    "fraunces": "fraunces/Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf",
    "mukta": "mukta/Mukta-SemiBold.ttf",
}
# key: (source, axis settings)
FACES = {
    "D": ("bricolage", dict(wght=800, wdth=80, opsz=96)),   # poster headline
    "H": ("bricolage", dict(wght=700, wdth=92, opsz=30)),   # titles
    "B": ("bricolage", dict(wght=440, wdth=100, opsz=14)),  # running text
    "S": ("bricolage", dict(wght=640, wdth=100, opsz=14)),  # strong running text
    "M": ("jbmono", dict(wght=500)),                         # labels and data
    "X": ("jbmono", dict(wght=800)),
    "C": ("caveat", dict(wght=600)),                         # chalk
    "F": ("fraunces", dict(wght=560, opsz=72, SOFT=40, WONK=0)),
    "N": ("mukta", None),                                    # Devanagari
}


class Face:
    def __init__(self, key):
        src, axes = FACES[key]
        CACHE.mkdir(exist_ok=True)
        raw = CACHE / f"{src}.ttf"
        if not raw.exists():
            urllib.request.urlretrieve(GF + SOURCES[src], raw)
        path = raw
        if axes:
            path = CACHE / f"{src}-{key}.ttf"
            if not path.exists():
                instancer.instantiateVariableFont(TTFont(raw), axes).save(path)
        self.key = key
        self.tt = TTFont(path)
        self.order = self.tt.getGlyphOrder()
        self.glyphs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self._paths = {}

    def shape(self, text):
        if not text:
            return [], 0
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        out, x = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((info.codepoint, x + pos.x_offset, pos.y_offset))
            x += pos.x_advance
        return out, x

    def path(self, gid):
        if gid not in self._paths:
            pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
            self.glyphs[self.order[gid]].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
            self._paths[gid] = pen.getCommands()
        return self._paths[gid]


_faces = {}


def face(key):
    if key not in _faces:
        _faces[key] = Face(key)
    return _faces[key]


def width(key, size, text, track=0):
    f = face(key)
    return f.shape(text)[1] * size / f.upem + track * len(text)


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.body, self.css, self.motion, self.defs, self.used = [], [], [], [], {}
        self._uid = 0

    # ---- raw -------------------------------------------------------------
    def add(self, s):
        self.body.append(s)

    def uid(self, p="k"):
        self._uid += 1
        return f"{p}{self._uid}"

    def open(self, x=0, y=0, extra=""):
        self.add(f'<g transform="translate({n(x)} {n(y)})" {extra}>' if (x or y) else f"<g {extra}>")

    def close(self):
        self.add("</g>")

    # ---- shapes ----------------------------------------------------------
    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(r)}"' if r else "") + f' fill="{fill}" {extra}/>')

    def circle(self, x, y, r, fill, extra=""):
        self.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}" {extra}/>')

    def line(self, d, stroke, sw=2, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(sw)}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def shape(self, d, fill, extra=""):
        self.add(f'<path d="{d}" fill="{fill}" {extra}/>')

    # ---- text ------------------------------------------------------------
    def text(self, key, size, s, x, y, fill, anchor="start", track=0, extra=""):
        """Outline text. Returns its width."""
        f = face(key)
        glyphs, adv = f.shape(str(s))
        k = size / f.upem
        tr = track / k
        w = adv * k + track * max(len(glyphs) - 1, 0)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        uses = []
        for i, (gid, gx, gy) in enumerate(glyphs):
            d = f.path(gid)
            if not d:
                continue
            gid_ = f"{key}{gid:x}"
            self.used[gid_] = d
            px = gx + tr * i
            uses.append(f'<use href="#{gid_}"' + (f' x="{round(px)}"' if round(px) else "") + (f' y="{round(-gy)}"' if gy else "") + "/>")
        self.add(f'<g transform="translate({n(x)} {n(y)}) scale({k:.5f})" fill="{fill}" {extra}>' + "".join(uses) + "</g>")
        return w

    def para(self, key, size, s, x, y, maxw, lh, fill, anchor="start", extra=""):
        """Greedy word wrap. Returns the baseline after the last line."""
        for ln in wrap(key, size, s, maxw):
            self.text(key, size, ln, x, y, fill, anchor, extra=extra)
            y += lh
        return y

    # ---- motion (only when the reader has not asked for reduced motion) ----
    def anim(self, frames, spec, extra=""):
        """frames: css keyframes body. spec: e.g. '6s linear infinite'. Returns a class name."""
        c = self.uid("a")
        self.motion.append(f"@keyframes {c}{{{frames}}}.{c}{{animation:{c} {spec};{extra}}}")
        return c

    def render(self, title):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        style = "".join(self.css)
        if self.motion:
            style += "@media (prefers-reduced-motion:no-preference){" + "".join(self.motion) + "}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(self.w)} {n(self.h)}" width="{n(self.w)}" height="{n(self.h)}" role="img">'
                f"<title>{html.escape(title)}</title>"
                + (f"<style>{style}</style>" if style else "")
                + f"<defs>{glyphs}{''.join(self.defs)}</defs>\n" + "\n".join(self.body) + "\n</svg>\n")


def wrap(key, size, s, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if cur and width(key, size, t) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur] if cur else lines


def track(points, pause=0.0):
    """Keyframes moving an element along a polyline at constant speed; it fades in and out at the
    ends and then waits for `pause` (a fraction of the cycle)."""
    seg = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total, span, acc, out = sum(seg) or 1, 100 * (1 - pause), 0, []
    fade = min(6, span / 5)
    for i, (x, y) in enumerate(points):
        p = acc / total * span
        end = i in (0, len(points) - 1)
        out.append(f"{p:.1f}%{{transform:translate({n(x)}px,{n(y)}px){';opacity:0' if end else ''}}}")
        if i == 0:
            out.append(f"{fade:.1f}%{{opacity:1}}")
        if i == len(points) - 2:
            out.append(f"{span - fade:.1f}%{{opacity:1}}")
        if i < len(seg):
            acc += seg[i]
    if pause:
        out.append(f"100%{{transform:translate({n(points[-1][0])}px,{n(points[-1][1])}px);opacity:0}}")
    return "".join(out)


def along(points, f):
    """Point at fraction f of a polyline (where a moving thing rests when motion is off)."""
    seg = [math.dist(a, b) for a, b in zip(points, points[1:])]
    want = sum(seg) * f
    for (a, b), l in zip(zip(points, points[1:]), seg):
        if want <= l and l:
            return a[0] + (b[0] - a[0]) * want / l, a[1] + (b[1] - a[1]) * want / l
        want -= l
    return points[-1]
