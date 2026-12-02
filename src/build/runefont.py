# Ur Rune: a heading alphabet for the Ur site, drawn only with straight pen strokes, like runes and the
# figures on the Sámi drums, written with a broad pen held at an angle so the strokes swell and thin like
# the ink in an old manuscript. The O is the drum's diamond.
#   python3 runefont.py <out.ttf> [<out.woff>]
import math, random, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

CAP = 700
NIB = 118            # broad pen width
ANG = math.radians(28)   # pen angle: staves thick, cross strokes thin
MIN = 34             # the thinnest a stroke gets
SB = 62              # side bearing

# each glyph: width, list of polylines (points in a W x CAP box, y up)
def G(w, *lines):
    return (w, [list(l) for l in lines])

W = 440
glyphs = {
    'A': G(500, [(0, 0), (250, 700), (500, 0)], [(110, 250), (390, 300)]),
    'B': G(400, [(0, 0), (0, 700)], [(0, 700), (400, 530), (0, 360), (400, 180), (0, 0)]),
    'C': G(400, [(400, 700), (0, 560), (0, 140), (400, 0)]),
    'D': G(440, [(0, 0), (0, 700)], [(0, 700), (440, 470), (440, 230), (0, 0)]),
    'E': G(390, [(390, 730), (0, 680), (0, 0), (390, -30)], [(0, 360), (320, 400)]),
    'F': G(400, [(0, 0), (0, 700)], [(0, 560), (400, 720)], [(0, 300), (360, 460)]),
    'G': G(440, [(440, 700), (0, 560), (0, 140), (440, 0), (440, 330), (220, 330)]),
    'H': G(440, [(0, 0), (0, 700)], [(440, 0), (440, 700)], [(0, 440), (440, 260)]),
    'I': G(0, [(0, 0), (0, 700)]),
    'J': G(360, [(360, 700), (360, 150), (170, 0), (0, 130)]),
    'K': G(420, [(0, 0), (0, 700)], [(420, 700), (0, 340), (420, 0)]),
    'L': G(380, [(0, 700), (0, 0), (380, 70)]),
    'M': G(600, [(0, 0), (0, 700), (300, 300), (600, 700), (600, 0)]),
    'N': G(460, [(0, 0), (0, 700), (460, 0), (460, 700)]),
    'O': G(520, [(260, 720), (520, 350), (260, -20), (0, 350), (260, 720)]),
    'P': G(400, [(0, 0), (0, 700)], [(0, 700), (400, 520), (0, 330)]),
    'Q': G(520, [(260, 720), (520, 350), (260, -20), (0, 350), (260, 720)], [(330, 150), (560, -110)]),
    'R': G(420, [(0, 0), (0, 700)], [(0, 700), (420, 530), (0, 350), (420, 0)]),
    'S': G(400, [(400, 700), (0, 500), (400, 220), (0, 0)]),
    'T': G(460, [(230, 0), (230, 700)], [(0, 470), (230, 700), (460, 470)]),
    'U': G(440, [(0, 700), (0, 120), (220, 0), (440, 120), (440, 700)]),
    'V': G(480, [(0, 700), (240, 0), (480, 700)]),
    'W': G(660, [(0, 700), (165, 0), (330, 460), (495, 0), (660, 700)]),
    'X': G(460, [(0, 0), (460, 700)], [(0, 700), (460, 0)]),
    'Y': G(460, [(230, 0), (230, 700)], [(0, 700), (230, 380), (460, 700)]),
    'Z': G(420, [(0, 700), (420, 700), (0, 0), (420, 0)]),
    '0': G(400, [(200, 700), (400, 540), (400, 160), (200, 0), (0, 160), (0, 540), (200, 700)]),
    '1': G(260, [(260, 0), (260, 700), (0, 500)]),
    '2': G(400, [(0, 540), (200, 700), (400, 540), (0, 0), (400, 0)]),
    '3': G(400, [(0, 700), (400, 540), (120, 360), (400, 180), (0, 0)]),
    '4': G(420, [(300, 0), (300, 700), (0, 200), (420, 200)]),
    '5': G(400, [(400, 700), (0, 700), (0, 400), (400, 300), (400, 110), (0, 0)]),
    '6': G(400, [(400, 700), (0, 380), (0, 0), (400, 0), (400, 300), (0, 380)]),
    '7': G(400, [(0, 700), (400, 700), (120, 0)]),
    '8': G(420, [(210, 700), (420, 530), (0, 170), (210, 0), (420, 170), (0, 530), (210, 700)]),
    '9': G(400, [(0, 0), (400, 320), (400, 700), (0, 700), (0, 400), (400, 320)]),
    '-': G(300, [(0, 330), (300, 370)]),
    '–': G(420, [(0, 330), (420, 370)]),
    '?': G(400, [(0, 540), (200, 700), (400, 540), (200, 320), (200, 200)]),
    '!': G(0, [(0, 200), (0, 700)]),
}
DOTS = {'.': [(0, 0)], ':': [(0, 0), (0, 380)], '·': [(0, 340)], ',': None, "'": None, '’': None}
ACCENT = [(-60, 790), (60, 900)]      # an acute: á é, as in Sámi

def nib_poly(p0, p1):
    nx, ny = NIB / 2 * math.cos(ANG), NIB / 2 * math.sin(ANG)
    return [(p0[0] - nx, p0[1] - ny), (p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny)]

def thin_poly(p0, p1, w=MIN):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    ox, oy = -dy / L * w / 2, dx / L * w / 2
    ex, ey = dx / L * w / 2, dy / L * w / 2      # a little past each end, so ends look written
    return [(p0[0] + ox - ex, p0[1] + oy - ey), (p1[0] + ox + ex, p1[1] + oy + ey),
            (p1[0] - ox + ex, p1[1] - oy + ey), (p0[0] - ox - ex, p0[1] - oy - ey)]

def diamond(c, r):
    x, y = c
    return [(x, y + r), (x + r * 0.8, y), (x, y - r), (x - r * 0.8, y)]

def clockwise(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a < 0 else poly[::-1]

def build_polys(ch):
    rnd = random.Random(ord(ch[0]) * 7 + 3)
    j = lambda p: (p[0] + rnd.uniform(-7, 7), p[1] + rnd.uniform(-6, 6))   # a hand, not a ruler
    polys = []
    if ch in DOTS:
        if ch in (',',):
            polys += [thin_poly((40, 60), (0, -110), 70)]
            return polys, 60
        if ch in ("'", '’'):
            polys += [thin_poly((40, 760), (0, 600), 64)]
            return polys, 60
        for c in DOTS[ch]:
            polys.append(diamond((40, c[1] + 45), 52))
        return polys, 80
    w, lines = glyphs[ch]
    for line in lines:
        pts = [j(p) for p in line]
        for a, b in zip(pts, pts[1:]):
            polys.append(nib_poly(a, b))
            polys.append(thin_poly(a, b))
    return polys, w

fb = FontBuilder(1000, isTTF=True)
names = ['.notdef', 'space']
cmap = {32: 'space', 160: 'space'}
adv = {'.notdef': (500, 0), 'space': (300, 0)}
outlines = {}

def add(name, polys, width, codepoints):
    pen = TTGlyphPen(None)
    for poly in polys:
        poly = clockwise([(round(x + SB + NIB / 2), round(y)) for x, y in poly])
        pen.moveTo(poly[0])
        for pt in poly[1:]:
            pen.lineTo(pt)
        pen.closePath()
    outlines[name] = pen.glyph()
    adv[name] = (int(width + 2 * SB + NIB), 0)
    names.append(name)
    for cp in codepoints:
        cmap[cp] = name

for ch in list(glyphs) + list(DOTS):
    polys, w = build_polys(ch)
    name = 'g%04X' % ord(ch)
    cps = [ord(ch)]
    if ch.isalpha():
        cps.append(ord(ch.lower()))
    add(name, polys, w, cps)
# accented capitals used in Sámi words
for base, acc in (('A', 'ÁÀ'), ('E', 'ÉÈ'), ('O', 'ÓÒ'), ('U', 'ÚÙ'), ('I', 'ÍÌ')):
    w, lines = glyphs[base]
    polys, _ = build_polys(base)
    mid = w / 2
    polys.append(thin_poly((mid - 40, 800), (mid + 70, 930), 58))
    for a in acc[:1]:
        add('g%04X' % ord(a), polys, w, [ord(a), ord(a.lower())])

pen = TTGlyphPen(None); outlines['.notdef'] = pen.glyph(); outlines['space'] = TTGlyphPen(None).glyph()
fb.setupGlyphOrder(names)
fb.setupCharacterMap(cmap)
fb.setupGlyf(outlines)
fb.setupHorizontalMetrics(adv)
fb.setupHorizontalHeader(ascent=900, descent=-200)
fb.setupNameTable({'familyName': 'Ur Rune', 'styleName': 'Regular', 'uniqueFontIdentifier': 'Ur Rune 1.0',
                   'fullName': 'Ur Rune', 'psName': 'UrRune-Regular', 'version': 'Version 1.0',
                   'copyright': 'Drawn for Ur (DES 112, Josefine, 2026)'})
fb.setupOS2(sTypoAscender=900, sTypoDescender=-200, usWinAscent=1000, usWinDescent=250, sCapHeight=CAP, sxHeight=CAP)
fb.setupPost()
fb.save(sys.argv[1])
if len(sys.argv) > 2:
    from fontTools.ttLib import TTFont
    f = TTFont(sys.argv[1]); f.flavor = 'woff'; f.save(sys.argv[2])
print('glyphs', len(names))
