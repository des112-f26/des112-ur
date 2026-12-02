# Ur: the identity. Wordmark and app icon explorations, the chosen ones, and the app's icon set.
#   python3 identity.py <app folder (docs/app)> <assets folder (docs/assets)>
import math, os, random, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from playwright.sync_api import sync_playwright

APP, ASSETS = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ID = os.path.join(ASSETS, 'identity')
os.makedirs(ID, exist_ok=True)

SKY, PAPER, STAR, INK = '#15140F', '#F3EEE3', '#EFE8D8', '#1B1A17'
MOOD = ['#E8A98C', '#C4BFD3', '#A9C0DE', '#93A9D0', '#F0D88E', '#EDB3BF',
        '#DE8F8B', '#B9A9DC', '#B7D7A2', '#9FCBC4', '#A3B6D8', '#BFC4CA']
EARTH = MOOD[0]

# ---- the white drum sun, taken from the app itself ----
page = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
def block(s, start):
    depth = 0
    for m in re.finditer(r'<g[\s>]|</g>', s[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            return s[start:start + m.end()]
i = page.rfind('<g', 0, page.find('data-drag="sun"'))
SUN = block(page, i)
SUN = re.sub(r'^<g [^>]*>', '<g>', SUN, count=1)
SUN = SUN.replace('<circle cx="0" cy="0" r="150" fill="transparent"></circle>', '', 1)
SUN = re.sub(r' class="anim" style="[^"]*"', '', SUN)
_n = [0]
def sun(tag):
    """the sun drawing with its ids made unique, so it can sit in several drawings on one page"""
    return re.sub(r'id="(orbitSun\w+)"', r'id="%s_\1"' % tag, SUN).replace('url(#orbitSun', 'url(#%s_orbitSun' % tag)

# ---- type: Crimson Text (SIL Open Font License), turned into outlines so the SVG needs no font ----
FONTS = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
ADVENTOR = '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreadventor-regular.otf'
def glyphs(fontfile, text, size, track=0):
    f = TTFont(fontfile)
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    k = size / upm
    x, out, boxes = 0.0, [], []
    for ch in text:
        if ch == ' ':
            x += f['hmtx'][cmap[32]][0] * k + track
            continue
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[name].draw(pen)
        bp = BoundsPen(gs)
        gs[name].draw(bp)
        out.append('<path transform="translate(%.2f 0) scale(%.5f -%.5f)" d="%s"/>' % (x, k, k, pen.getCommands()))
        if bp.bounds:
            b = bp.bounds
            boxes.append((x + b[0] * k, -b[3] * k, x + b[2] * k, -b[1] * k))
        x += f['hmtx'][name][0] * k + track
    return out, boxes, x

def svg_doc(w, h, body, defs='', vb=None):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" width="%g" height="%g">%s%s</svg>'
            % (vb or '0 0 %g %g' % (w, h), w, h, ('<defs>%s</defs>' % defs) if defs else '', body))

# ================= wordmarks =================
def wordmark_serif(color):
    """1. plain: Ur in Crimson Text"""
    paths, boxes, adv = glyphs(FONTS + 'CrimsonText-Regular.ttf', 'Ur', 300, track=-6)
    x0, y0, x1, y1 = boxes[0][0], min(b[1] for b in boxes), boxes[-1][2], max(b[3] for b in boxes)
    pad = 20
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    return svg_doc(w, h, '<g fill="%s" transform="translate(%.1f %.1f)">%s</g>' % (color, pad - x0, pad - y0, ''.join(paths)))

def wordmark_signs(color):
    """2. geometric caps with a trail of drum signs below, like the signs behind the Moon"""
    paths, boxes, adv = glyphs(ADVENTOR, 'UR', 220, track=60)
    x0, y0, x1, y1 = boxes[0][0], min(b[1] for b in boxes), boxes[-1][2], max(b[3] for b in boxes)
    pad = 20
    w = x1 - x0 + 2 * pad
    sw = 5
    sy = y1 - y0 + pad + 48       # the row of signs
    signs = []
    n = 7
    step = (w - 2 * pad - 30) / (n - 1)
    for j in range(n):
        cx = pad + 15 + j * step
        kind = j % 4
        if kind == 0:     # the sun: a ring with a cross
            signs.append('<circle cx="%.1f" cy="%.1f" r="13"/><path d="M %.1f %.1f v 26 M %.1f %.1f h 26"/>' % (cx, sy, cx, sy - 13, cx - 13, sy))
        elif kind == 1:   # the goahti
            signs.append('<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f Z M %.1f %.1f l -5 -6 M %.1f %.1f l 5 -6"/>'
                         % (cx - 15, sy + 13, cx, sy - 13, cx + 15, sy + 13, cx, sy - 13, cx, sy - 13))
        elif kind == 2:   # a person
            signs.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/><path d="M %.1f %.1f v 14 l -7 9 M %.1f %.1f l 7 9 M %.1f %.1f h 18"/>'
                         % (cx, sy - 10, color, cx, sy - 4, cx, sy + 10, cx - 9, sy + 2))
        else:             # a reindeer
            signs.append('<path d="M %.1f %.1f h 22 M %.1f %.1f v 12 M %.1f %.1f v 12 M %.1f %.1f l 4 -10 l -5 -6 M %.1f %.1f l 7 -4"/>'
                          % (cx - 12, sy, cx - 9, sy, cx + 8, sy, cx + 10, sy, cx + 13, sy - 9))
    h = sy + 13 + pad + 6
    body = ('<g fill="%s" transform="translate(%.1f %.1f)">%s</g>' % (color, pad - x0, pad - y0, ''.join(paths))
            + '<g fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round" stroke-linejoin="round">%s</g>' % (color, sw, ''.join(signs)))
    return svg_doc(w, h, body)

def wordmark_orbit(color, earth=EARTH, tag='wm'):
    """3. the chosen one: Ur in Crimson Text SemiBold, held by a tilted orbit with the Earth and its Moon on it"""
    paths, boxes, adv = glyphs(FONTS + 'CrimsonText-SemiBold.ttf', 'Ur', 300, track=-4)
    x0, y0, x1, y1 = boxes[0][0], min(b[1] for b in boxes), boxes[-1][2], max(b[3] for b in boxes)
    tw, th = x1 - x0, y1 - y0
    W, H = tw + 330, th + 170
    tx, ty = (W - tw) / 2 - x0, (H - th) / 2 - y0 + 6
    cx, cy = W / 2 + 4, H / 2 + 8
    rx, ry, rot = tw / 2 + 92, 58, -12
    letters = '<g transform="translate(%.1f %.1f)">%s</g>' % (tx, ty, ''.join(paths))
    # where the orbit passes behind the letters it breaks, so the letters stand in front of it
    mask = ('<mask id="%sGap" maskUnits="userSpaceOnUse" x="0" y="0" width="%g" height="%g"><rect width="%g" height="%g" fill="#fff"/>'
            '<g fill="#000" stroke="#000" stroke-width="22" stroke-linejoin="round">%s</g></mask>' % (tag, W, H, W, H, letters))
    a = math.radians(18)    # the Earth's place on the orbit, a little below the right end
    ex, ey = rx * math.cos(a), ry * math.sin(a)
    r_ = math.radians(rot)
    EX, EY = cx + ex * math.cos(r_) - ey * math.sin(r_), cy + ex * math.sin(r_) + ey * math.cos(r_)
    orbit = ('<g mask="url(#%sGap)"><ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%d %.1f %.1f)" fill="none" '
             'stroke="%s" stroke-width="4" stroke-linecap="round" stroke-dasharray="0.1 13"/></g>' % (tag, cx, cy, rx, ry, rot, cx, cy, color))
    earth_g = ('<circle cx="%.1f" cy="%.1f" r="25" fill="%s"/>'
               '<path d="M %.1f %.1f A 25 25 0 0 1 %.1f %.1f A 14 25 0 0 0 %.1f %.1f Z" fill="%s" opacity="0.35"/>'
               '<circle cx="%.1f" cy="%.1f" r="25" fill="none" stroke="%s" stroke-width="4"/>'
               '<circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>'
               % (EX, EY, earth, EX, EY - 25, EX, EY + 25, EX, EY - 25, INK, EX, EY, color, EX - 46, EY - 34, color))
    return svg_doc(W, H, orbit + '<g fill="%s">%s</g>' % (color, letters) + earth_g, defs=mask)

# ================= icons (1024 x 1024, full bleed, no transparency) =================
S = 1024
C = S / 2
def sky(seed=7, n=46, keep_out=None):
    rnd = random.Random(seed)
    lines = ' '.join('M 0 %.1f L %d %.1f' % (y, S, y + 1.2 * math.sin(y / 40)) for y in [6 + 12.4 * j for j in range(83)])
    out = ['<rect width="%d" height="%d" fill="%s"/>' % (S, S, SKY),
           '<path d="%s" stroke="%s" stroke-opacity="0.075" stroke-width="2.4" fill="none"/>' % (lines, STAR)]
    k = 0
    while k < n:
        x, y = rnd.uniform(30, S - 30), rnd.uniform(30, S - 30)
        if keep_out and keep_out(x, y):
            continue
        k += 1
        r = rnd.choice((2.2, 2.6, 3.2, 4.0))
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, r, STAR))
        if r >= 4.0:
            q = 11
            out.append('<path d="M %.1f %.1f h %d M %.1f %.1f v %d" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % (x - q, y, 2 * q, x, y - q, 2 * q, STAR))
    return ''.join(out)

def icon_sun(tag='iA'):
    """A. the drum sun on its path, the Earth on its orbit (the first app icon)"""
    RING, EA, ER = 324, 42, 74
    ex, ey = C + RING * math.sin(math.radians(EA)), C - RING * math.cos(math.radians(EA))
    dots = ''
    for k in range(12):
        a = k * 30 + 15
        x, y = C + RING * math.sin(math.radians(a)), C - RING * math.cos(math.radians(a))
        dots += '<circle cx="%.1f" cy="%.1f" r="15" fill="%s"/>' % (x, y, MOOD[k])
    defs = ('<radialGradient id="%sHalo"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.32"/><stop offset="0.5" stop-color="#F3F1EC" stop-opacity="0.1"/>'
            '<stop offset="1" stop-color="#F3F1EC" stop-opacity="0"/></radialGradient>' % tag)
    body = (sky(3, keep_out=lambda x, y: math.hypot(x - C, y - C) < 420)
            + '<circle cx="%g" cy="%g" r="380" fill="url(#%sHalo)"/>' % (C, C, tag)
            + '<circle cx="%g" cy="%g" r="%d" fill="none" stroke="%s" stroke-opacity="0.25" stroke-width="2.8" stroke-dasharray="3 14" stroke-linecap="round"/>' % (C, C, RING, STAR)
            + dots
            + '<g transform="translate(%g %g) rotate(%d) scale(1.84)">%s</g>' % (C, C, EA, sun(tag))
            + '<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="%s" stroke-width="6"/>' % (ex, ey, ER, EARTH, PAPER, )
            + '<path d="M %.1f %.1f h %d M %.1f %.1f h %d" stroke="%s" stroke-width="4" stroke-linecap="round" opacity="0.7"/>'
            % (ex - 50, ey + 10, 100, ex - 40, ey - 30, 80, INK))
    return svg_doc(S, S, body, defs)

# the open eye: lids as in the way in, the orbit of stories inside it
EYE_A, EYE_TOP, EYE_BOT, EYE_Y = 420, -400, 300, 548
def eye_paths(A=EYE_A, top=EYE_TOP, bot=EYE_BOT):
    return 'M %d 0 Q 0 %d %d 0 Q 0 %d %d 0 Z' % (-A, top, A, bot, -A)

def lashes(A, top, n, L0, L1, w, color, down=False):
    out = ''
    for k in range(n):
        t = 0.12 + 0.76 * k / (n - 1)
        x = (t * t - (1 - t) ** 2) * A
        y = 2 * t * (1 - t) * top
        ang = math.radians((90 if down else -90) + (t - 0.5) * (-70 if down else 70))
        L = L0 + (L1 - L0) * math.sin(math.pi * t)
        out += '<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (
            x, y, x + L * math.cos(ang), y + L * math.sin(ang), color, w)
    return out

def icon_eye(tag='iB'):
    """B. the chosen one: her eye, open, and the orbit of stories inside it"""
    cx, cy, R = 0, -14, 158           # the orbit, inside the eye
    dots = ''
    for k in range(12):
        a = math.radians(k * 30 + 15)
        dots += '<circle cx="%.1f" cy="%.1f" r="13" fill="%s"/>' % (cx + R * math.sin(a), cy - R * math.cos(a), MOOD[k])
    ea = math.radians(64)
    ex, ey = cx + R * math.sin(ea), cy - R * math.cos(ea)
    defs = ('<clipPath id="%sOpen"><path d="%s"/></clipPath>' % (tag, eye_paths())
            + '<radialGradient id="%sHalo"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.34"/><stop offset="0.55" stop-color="#F3F1EC" stop-opacity="0.08"/>'
              '<stop offset="1" stop-color="#F3F1EC" stop-opacity="0"/></radialGradient>' % tag)
    inside = ('<g clip-path="url(#%sOpen)"><rect x="-500" y="-500" width="1000" height="1000" fill="#0B0A08"/>' % tag
              + '<circle cx="%d" cy="%d" r="210" fill="url(#%sHalo)"/>' % (cx, cy, tag)
              + '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-opacity="0.3" stroke-width="2.6" stroke-dasharray="2 12" stroke-linecap="round"/>' % (cx, cy, R, STAR)
              + dots
              + '<g transform="translate(%d %d) rotate(64) scale(0.9)">%s</g>' % (cx, cy, sun(tag))
              + '<circle cx="%.1f" cy="%.1f" r="40" fill="%s" stroke="%s" stroke-width="5"/>' % (ex, ey, EARTH, PAPER)
              + '<path d="M %.1f %.1f h 50" stroke="%s" stroke-width="3.5" stroke-linecap="round" opacity="0.6"/>' % (ex - 25, ey + 8, INK)
              + '<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/>' % (ex - 6, ey - 62, PAPER)
              + '</g>')
    lids = ('<path d="M %d 0 Q 0 %d %d 0" fill="none" stroke="%s" stroke-width="30" stroke-linecap="round"/>' % (-EYE_A, EYE_TOP, EYE_A, PAPER)
            + '<path d="M %d 0 Q 0 %d %d 0" fill="none" stroke="%s" stroke-width="12" stroke-linecap="round" stroke-opacity="0.9"/>' % (-EYE_A, EYE_BOT, EYE_A, PAPER))
    body = (sky(5, keep_out=lambda x, y: abs(y - EYE_Y) < 260 and abs(x - C) < 470)
            + '<g transform="translate(%g %g)">' % (C, EYE_Y) + inside + lids
            + lashes(EYE_A, EYE_TOP, 11, 52, 92, 13, PAPER) + '</g>')
    return svg_doc(S, S, body, defs)

def icon_closed(tag='iC'):
    """C. the closed eye, with the northern lights rising out of it"""
    A, top = 380, 150      # a closed lid curves down
    rnd = random.Random(4)
    curtains = ''
    cols = [MOOD[9], MOOD[8], MOOD[2], MOOD[7], MOOD[4], MOOD[5], MOOD[0]]
    N = 120
    for k in range(N):
        t = k / (N - 1)
        x = -A - 30 + (2 * A + 60) * t
        base = -40 - 20 * math.sin(math.pi * t) + 14 * math.sin(t * 9.5)
        hgt = 170 + 220 * math.sin(math.pi * t) ** 1.4 + 40 * math.sin(t * 7 + 1) + rnd.uniform(-8, 8)
        col = cols[int(t * len(cols) * 1.999) % len(cols)]
        curtains += ('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round" opacity="%.2f"/>'
                     % (x, base, x + 18 * math.sin(t * 6), base - hgt, col, rnd.uniform(3.2, 5.2), rnd.uniform(0.55, 0.95)))
    defs = ('<filter id="%sBlur" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="5"/></filter>' % tag
            + '<linearGradient id="%sFade" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>' % tag
            + '<mask id="%sMask"><rect x="-512" y="-520" width="1024" height="500" fill="url(#%sFade)"/></mask>' % (tag, tag))
    body = (sky(9, keep_out=lambda x, y: abs(x - C) < 420 and 130 < y < 640)
            + '<g transform="translate(%g %g)">' % (C, 600)
            + '<g mask="url(#%sMask)" filter="url(#%sBlur)">%s</g>' % (tag, tag, curtains)
            + '<path d="M %d 0 Q 0 %d %d 0" fill="none" stroke="%s" stroke-width="26" stroke-linecap="round"/>' % (-A, top, A, PAPER)
            + lashes(A, top / 2 * 1.0, 11, 36, 64, 11, PAPER, down=True).replace('', '')
            + '</g>')
    return svg_doc(S, S, body, defs)

def icon_monogram(tag='iD'):
    """D. the wordmark alone on the night sky"""
    wm = wordmark_orbit(PAPER, tag=tag)
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', wm)
    w, h = float(m.group(1)), float(m.group(2))
    k = 860 / w
    inner = re.sub(r'^<svg[^>]*>|</svg>$', '', wm)
    body = sky(2, keep_out=lambda x, y: abs(y - C) < 230) + '<g transform="translate(%.1f %.1f) scale(%.4f)">%s</g>' % (C - w * k / 2, C - h * k / 2, k, inner)
    return svg_doc(S, S, body)

# ---- write and render ----
def write(name, svg):
    open(os.path.join(ID, name), 'w', encoding='utf-8').write(svg)
    return os.path.join(ID, name)

wm = {
    'wordmark-1-serif.svg': wordmark_serif(PAPER),
    'wordmark-2-signs.svg': wordmark_signs(PAPER),
    'wordmark-3-orbit.svg': wordmark_orbit(PAPER, tag='w3'),
}
icons = {
    'icon-a-drum-sun.svg': icon_sun(),
    'icon-b-eye.svg': icon_eye(),
    'icon-c-closed-eye.svg': icon_closed(),
    'icon-d-monogram.svg': icon_monogram(),
}
for n, s in list(wm.items()) + list(icons.items()):
    write(n, s)
# the chosen ones, at the top of assets
open(os.path.join(ASSETS, 'wordmark.svg'), 'w', encoding='utf-8').write(wordmark_orbit(PAPER, tag='wmL'))
open(os.path.join(ASSETS, 'wordmark-ink.svg'), 'w', encoding='utf-8').write(wordmark_orbit(INK, tag='wmD'))
FINAL = icons['icon-b-eye.svg']
open(os.path.join(ASSETS, 'icon.svg'), 'w', encoding='utf-8').write(FINAL)

def render(b, svg, path, size, bg=SKY, transparent=False, rx=0):
    pg = b.new_page(viewport={'width': size, 'height': size})
    s = re.sub(r'width="[\d.]+" height="[\d.]+"', 'width="%d" height="%d"' % (size, size), svg, count=1)
    style = 'border-radius:%dpx;overflow:hidden;width:%dpx;height:%dpx' % (rx, size, size) if rx else ''
    pg.set_content('<html><body style="margin:0;background:%s"><div style="%s">%s</div></body></html>' % ('transparent' if transparent else bg, style, s))
    pg.wait_for_timeout(150)
    pg.screenshot(path=path, omit_background=transparent)
    pg.close()

def render_wm(b, svg, path, width, bg):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    w, h = float(m.group(1)), float(m.group(2))
    hh = int(round(width * h / w))
    pg = b.new_page(viewport={'width': width, 'height': hh})
    s = re.sub(r'width="[\d.]+" height="[\d.]+"', 'width="%d" height="%d"' % (width, hh), svg, count=1)
    pg.set_content('<html><body style="margin:0;background:%s">%s</body></html>' % (bg, s))
    pg.wait_for_timeout(120)
    pg.screenshot(path=path)
    pg.close()

with sync_playwright() as p:
    b = p.chromium.launch()
    for n, s in icons.items():
        render(b, s, os.path.join(ID, n.replace('.svg', '.png')), 1024)
    for n, s in wm.items():
        render_wm(b, s, os.path.join(ID, n.replace('.svg', '.png')), 1200, SKY)
    render(b, FINAL, os.path.join(ASSETS, 'icon-1024.png'), 1024)
    render_wm(b, open(os.path.join(ASSETS, 'wordmark.svg')).read(), os.path.join(ASSETS, 'wordmark.png'), 1600, SKY)
    # the app's own icons, from the chosen icon
    out = os.path.join(APP, 'icons')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    rounded = FINAL.replace('<rect width="1024" height="1024" fill="%s"/>' % SKY,
                            '<rect width="1024" height="1024" rx="224" fill="%s"/>' % SKY, 1)
    open(os.path.join(out, 'icon.svg'), 'w', encoding='utf-8').write(FINAL)
    for name, size, rx, tr in (('apple-touch-icon.png', 180, 0, False), ('icon-192.png', 192, 42, True), ('icon-512.png', 512, 112, True),
                               ('icon-maskable-192.png', 192, 0, False), ('icon-maskable-512.png', 512, 0, False), ('favicon-32.png', 32, 7, True)):
        render(b, FINAL, os.path.join(out, name), size, transparent=tr, rx=rx)
    b.close()

# no transparency in the 1024 icon
from PIL import Image
im = Image.open(os.path.join(ASSETS, 'icon-1024.png'))
if im.mode != 'RGB':
    im.convert('RGB').save(os.path.join(ASSETS, 'icon-1024.png'))
for f in ('icon-a-drum-sun.png', 'icon-b-eye.png', 'icon-c-closed-eye.png', 'icon-d-monogram.png'):
    q = os.path.join(ID, f)
    Image.open(q).convert('RGB').save(q)
print(Image.open(os.path.join(ASSETS, 'icon-1024.png')).mode, Image.open(os.path.join(ASSETS, 'icon-1024.png')).size)
for root, _, files in os.walk(ASSETS):
    for f in sorted(files):
        print('%8d  %s' % (os.path.getsize(os.path.join(root, f)), os.path.relpath(os.path.join(root, f), ASSETS)))
