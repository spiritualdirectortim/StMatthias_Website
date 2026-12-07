"""Line drawings used where an event has no photo, plus the Advent wreath and the
Simbang Gabi parol (star lantern). Everything here is inline SVG built by scripts/build.py;
css/season.css colours and animates it. Standard library only.

    art(name)        a drawing for an event card: candle, lantern, rosary, star, parol
    wreath(lit)      the Advent wreath, with `lit` candles burning (0-4, or 5 for Christmas)
    mini_parol()     a small lantern for the strings across the Simbang Gabi sections
"""

import math


def _pt(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def _f(n):
    return ("%.1f" % n).rstrip("0").rstrip(".")


FLAME = "M0 -30c9 11 13 19 13 27a13 13 0 0 1-26 0c0-8 4-16 13-27z"


def _flame(x, y, scale=1.0, cls=""):
    return ('<g transform="translate(%s %s) scale(%s)"><path class="a-flame%s" d="%s"/></g>'
            % (_f(x), _f(y), _f(scale), (" " + cls) if cls else "", FLAME))


def _candles():
    return "".join([
        _flame(120, 78),
        '<path d="M120 84v10"/><rect x="102" y="94" width="36" height="96" rx="3"/>',
        '<path d="M102 111c7 5 11-3 18 1s11 4 18-1"/>',
        _flame(70, 116, .7, "f2"),
        '<path d="M70 120v10"/><rect x="58" y="130" width="24" height="60" rx="3"/>',
        _flame(170, 102, .7, "f3"),
        '<path d="M170 106v10"/><rect x="158" y="116" width="24" height="74" rx="3"/>',
        '<path d="M40 190h160"/><path class="a-soft" d="M56 201h128"/>',
    ])


def _lantern():
    return "".join([
        '<path d="M96 54a24 24 0 0 1 48 0"/>',
        '<path d="M108 54h24v10h-24z"/><path d="M88 64h64l8 14H80z"/>',
        '<path d="M84 78h72v96H84z"/><path class="a-soft" d="M108 78v96M132 78v96"/>',
        '<path d="M78 174h84v12H78z"/>',
        _flame(120, 136, .85),
        '<path d="M120 141v9"/><path d="M110 150h20v24h-20z"/>',
        '<path class="a-rays" d="M58 126H40M200 126h-18M64 90l-13-8M176 90l13-8M64 162l-13 8M176 162l13 8"/>',
    ])


def _rosary():
    return "".join([
        '<circle class="a-beads" cx="120" cy="92" r="62" stroke-dasharray=".1 12.985"/>',
        '<path class="a-beads" d="M120 160v32" stroke-dasharray=".1 10.6"/>',
        '<circle class="a-fill" cx="120" cy="154" r="6"/>',
        '<path class="a-thick" d="M120 198v34M108 210h24"/>',
        '<path class="a-rays" d="M120 76v32M104 92h32"/>',
    ])


def _star():
    tw = "l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"
    return "".join([
        '<path class="a-glowfill" d="M120 18 127 95 204 102 127 109 120 222 113 109 36 102 113 95Z"/>',
        '<path class="a-rays" d="M90 72l14 14M150 72l-14 14M90 132l14-14M150 132l-14-14"/>',
        '<path class="a-tw" d="M52 40%s"/><path class="a-tw t2" d="M192 48%s"/><path class="a-tw t3" d="M198 160%s"/>' % (tw, tw, tw),
        '<path class="a-tw t2" d="M44 150%s"/>' % tw,
        '<path class="a-soft" d="M20 222c30-16 54-16 78-5M142 217c26-11 50-11 78 5"/>',
    ])


def _parol(cx=120, cy=112, big=72, small=29, leds=20):
    """A five-point star lantern in a ring, with two tassels: the Filipino parol."""
    outer = [_pt(cx, cy, big, -90 + 72 * i) for i in range(5)]
    inner = [_pt(cx, cy, small, -54 + 72 * i) for i in range(5)]
    ring = []
    for i in range(5):
        ring += [outer[i], inner[i]]
    star = "M" + " L".join("%s %s" % (_f(x), _f(y)) for x, y in ring) + "Z"
    facets = "".join("M%s %sL%s %s" % (_f(cx), _f(cy), _f(x), _f(y)) for x, y in outer + inner)
    dots = "".join('<circle class="a-led" style="--i:%d" cx="%s" cy="%s" r="2.6"/>'
                   % (i, _f(_pt(cx, cy, big + 15, 360.0 / leds * i - 90)[0]), _f(_pt(cx, cy, big + 15, 360.0 / leds * i - 90)[1]))
                   for i in range(leds))
    tassels = ""
    for k, (x, y) in enumerate((outer[2], outer[3])):
        tassels += ('<g class="a-tassel t%d" style="transform-origin:%spx %spx"><path d="M%s %sv26"/><circle class="a-fill" cx="%s" cy="%s" r="5"/>'
                    '<path d="M%s %sv24M%s %sl-5 22M%s %sl5 22"/></g>'
                    % (k, _f(x), _f(y), _f(x), _f(y + 6), _f(x), _f(y + 36),
                       _f(x), _f(y + 42), _f(x - 3), _f(y + 42), _f(x + 3), _f(y + 42)))
    return "".join([
        '<path class="a-soft" d="M%s %sV4"/>' % (_f(cx), _f(cy - big)),
        '<circle cx="%s" cy="%s" r="%s"/>' % (_f(cx), _f(cy), _f(big + 6)),
        dots,
        '<path class="a-glowfill" d="%s"/>' % star,
        '<path class="a-soft" d="%s"/>' % facets,
        '<circle class="a-fill" cx="%s" cy="%s" r="5"/>' % (_f(cx), _f(cy)),
        tassels,
    ])


_BOX = {"candle": "0 0 240 240", "lantern": "0 0 240 240", "rosary": "0 0 240 240",
        "star": "0 0 240 240", "parol": "0 0 240 268"}
_DRAW = {"candle": _candles, "lantern": _lantern, "rosary": _rosary, "star": _star, "parol": _parol}
NAMES = tuple(_DRAW) + ("church",)


def art(name):
    """The inline SVG for one drawing."""
    return ('<svg class="a-svg" viewBox="%s" aria-hidden="true" focusable="false">%s</svg>'
            % (_BOX[name], _DRAW[name]()))


def mini_parol():
    cx, cy, big, small = 20, 20, 13, 5.4
    pts = []
    for i in range(5):
        pts += [_pt(cx, cy, big, -90 + 72 * i), _pt(cx, cy, small, -54 + 72 * i)]
    star = "M" + " L".join("%s %s" % (_f(x), _f(y)) for x, y in pts) + "Z"
    return ('<svg class="mini-parol" viewBox="0 0 40 60" aria-hidden="true" focusable="false">'
            '<circle cx="20" cy="20" r="17"/><path class="a-glowfill" d="%s"/>'
            '<path d="M12 33v14M28 33v14M10 47l-2 9M12 47v9M14 47l2 9M26 47l-2 9M28 47v9M30 47l2 9"/></svg>' % star)


def wreath(lit):
    """The Advent wreath seen from the front: a garland of evergreen, three violet candles and
    one rose (the third), and a white Christ candle in the middle that burns from Christmas."""
    leaves = []
    cx, cy, rx, ry = 180, 232, 132, 38
    greens = ["g1", "g2", "g3"]
    n = 58
    for i in range(n):
        deg = 360.0 / n * i
        a = math.radians(deg)
        for ring, (kx, ky, tilt) in enumerate(((1.0, 1.0, 62), (.86, .7, -58))):
            x, y = cx + rx * kx * math.cos(a), cy + ry * ky * math.sin(a)
            rot = math.degrees(math.atan2(ry * math.cos(a), -rx * math.sin(a))) + tilt
            leaves.append((y, '<path class="w-leaf %s" transform="translate(%s %s) rotate(%s)" d="M0 0q7-11 0-25q-7 14 0 25z"/>'
                           % (greens[(i + ring) % 3], _f(x), _f(y), _f(rot))))
    back = "".join(p for y, p in leaves if y < cy)
    front = "".join(p for y, p in leaves if y >= cy)
    berries = "".join('<circle class="w-berry" cx="%s" cy="%s" r="4.2"/>' % (_f(cx + rx * .93 * math.cos(math.radians(d))),
                                                                              _f(cy + ry * .9 * math.sin(math.radians(d))))
                      for d in (18, 52, 96, 131, 164, 200, 340))
    candles = []
    # (x, top y, class, order lit)
    spec = [(92, 104, "violet", 1), (268, 92, "violet", 2), (132, 132, "rose", 3), (228, 120, "violet", 4)]
    for x, top, tone, order in spec:
        on = " is-lit" if lit >= order else ""
        candles.append(
            '<g class="w-candle %s%s" data-candle="%d">'
            '<rect x="%d" y="%d" width="28" height="%d" rx="3"/>'
            '<path class="w-wick" d="M%d %dv-9"/>'
            '<g class="w-flame" transform="translate(%d %d)"><circle class="w-halo" r="34" cy="-14"/><path d="%s"/><path class="w-core" transform="scale(.5)" d="%s"/></g>'
            "</g>" % (tone, on, order, x - 14, top, 236 - top, x, top, x, top - 8, FLAME, FLAME))
    christ = (
        '<g class="w-candle white%s" data-candle="5">'
        '<rect x="163" y="64" width="34" height="172" rx="3"/><path class="w-wick" d="M180 64v-9"/>'
        '<g class="w-flame" transform="translate(180 56)"><circle class="w-halo" r="40" cy="-14"/><path d="%s"/><path class="w-core" transform="scale(.5)" d="%s"/></g>'
        "</g>" % (" is-lit" if lit >= 5 else "", FLAME, FLAME))
    return ('<svg class="wreath-svg" viewBox="0 0 360 290" role="img" aria-labelledby="wreath-label" focusable="false">'
            '<title id="wreath-label">An Advent wreath with four candles</title>'
            '<g class="w-back">%s</g>%s%s<g class="w-front">%s%s</g></svg>'
            % (back, christ, "".join(candles[:2]) + "".join(candles[2:]), front, berries))
