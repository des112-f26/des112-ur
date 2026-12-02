# The way in: a face with closed eyes, engraved in pale lines on the night sky. We move in toward one eye,
# it opens, and what lies behind it is the whole orbit: the sun as the pupil, the ring of stories as the iris.
# Run from clock.py (exec), so it shares its brush helpers. Builds `intro` (markup) and `intro_css` (keyframes).
# The face follows the portrait the user gave: an oval face with full cheeks and a soft round chin, long straight
# hair parted in the middle and sleek over the crown (a few loose hairs catching the light), strong brushed brows,
# closed lashes, a soft straight nose, full lips, freckles and a small mole, round drop earrings; lit from above.

INTRO_S = 10.0                    # seconds for the whole way in
EX, EY = 1073.0, 500.0            # the eye we go into (her left eye, on the right as we look)
LX = 833.0                        # the other eye
FX = 960.0
DARK_SKIN = '#1C1A16'             # the face, a shade lighter than the night so the hair and sky part from it
HAIR = '#11100D'
irnd = random.Random(71)

def catmull(points, closed=True, n=8):
    """a smooth curve through the points"""
    out = []
    P = points + points[:3] if closed else [points[0]] + points + [points[-1]]
    rng = len(points) if closed else len(points) - 1
    for i in range(rng):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(points[-1])
    return out

def poly(pts, closed=True):
    return 'M ' + ' L '.join('%.1f %.1f' % p for p in pts) + (' Z' if closed else '')

# the outline of the face, from the portrait: wide at the temples and cheeks, a soft jaw, a small round chin
HALF = [(176, 150), (196, 196), (232, 228), (300, 250), (385, 257), (480, 252), (576, 245), (650, 228), (700, 210),
        (735, 192), (770, 162), (800, 132), (830, 92), (850, 45)]
outline = [(FX, 166)] + [(FX + w, y) for y, w in HALF] + [(FX - w, y) for y, w in HALF[::-1]]
FACE_PTS = catmull(outline, closed=True, n=6)
FACE_D = poly(FACE_PTS)

def chalk(d, op=1.0, col=None):
    return '<path d="%s" fill="%s" fill-opacity="%g"></path>' % (d, col or PAPER, op)

def curve_pts(p0, c, p2, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * p2[1]) for t in [i / float(n) for i in range(n + 1)]]

def pen(p0, c, p2, w, op=0.95, taper=True):
    return chalk(brush(curve_pts(p0, c, p2), w, taper, jitter=0.2), op)

def g(x, y, sx=1.0, sy=1.0):
    return math.exp(-(x * x) / (2 * sx * sx) - (y * y) / (2 * sy * sy))

def light(x, y):
    """the lamp is above her: the forehead, the bridge and tip of the nose, the cheeks and the chin catch it;
    the temples, the sides of the face, the eye hollows and under the jaw fall away into shadow"""
    u = (x - FX) / 250.0
    b = 0.6 - 0.55 * u * u - 0.12 * (y - 480) / 330.0
    b += 0.26 * g(x - FX, y - 300, 120, 75)                       # the forehead, where the light is brightest
    b += 0.2 * g(x - FX, y - 545, 17, 55)                         # the bridge of the nose
    b += 0.22 * g(x - FX, y - 610, 20, 13)                        # its tip
    for cx in (LX, EX):
        b -= 0.3 * g(x - cx, y - EY - 2, 54, 22)                  # the eye hollows
        b -= 0.12 * g(x - cx, y - 430, 60, 9)                     # just under the brows
        b += 0.12 * g(x - cx + (12 if cx == LX else -12), y - 575, 44, 34)   # the round of the cheeks
    b -= 0.26 * g(x - FX - 22, y - 575, 10, 40)                   # the shadow side of the nose
    b -= 0.32 * g(x - FX, y - 640, 38, 7)                         # under the nose
    b -= 0.22 * g(x - FX, y - 778, 42, 8)                         # under the lower lip
    b += 0.15 * g(x - FX, y - 822, 34, 16)                        # the chin
    b -= 0.38 * max(0.0, (y - 760) / 90.0) * (1 - g(x - FX, y - 822, 40, 22))   # the jaw turning away
    return max(0.0, min(1.0, b))

# ---- the face, modelled with fine engraved lines that swell where the light falls ----
hatch = []
y0 = 160.0
while y0 < 866:
    top, bot = [], []
    for i in range(0, 57):
        x = FX - 270 + i * 540 / 56.0
        u = (x - FX) / 250.0
        y = y0 + 7 * u * u + 0.9 * math.sin(x / 33.0 + y0 / 9.0)
        w = 0.15 + 2.7 * light(x, y) ** 1.7
        top.append((x, y - w / 2))
        bot.append((x, y + w / 2))
    hatch.append('M ' + ' L '.join('%.1f %.1f' % p for p in top + bot[::-1]) + ' Z')
    y0 += 5.3
face = ('<clipPath id="introFaceClip"><path d="%s"></path></clipPath>' % FACE_D
        + '<path d="%s" fill="%s"></path>' % (FACE_D, DARK_SKIN)
        + '<g clip-path="url(#introFaceClip)">' + chalk(' '.join(hatch), 0.58) + '</g>')

# ---- hair: sleek over the crown from a middle parting, falling long and straight in front of the shoulders ----
hair_out_r = catmull([(FX, 52), (1084, 62), (1190, 116), (1250, 210), (1278, 330), (1290, 470), (1310, 610), (1336, 760),
                      (1352, 900), (1410, 1040), (1450, 1200), (1470, 1420)], closed=False, n=8)
hair_in_r = catmull([(1058, 1420), (1060, 1180), (1072, 1000), (1112, 820), (1170, 620), (1196, 400)], closed=False, n=8)
hair_shape = poly(hair_out_r + hair_in_r + [(FX, 230)]
                  + [(2 * FX - x, y) for x, y in hair_in_r[::-1]] + [(2 * FX - x, y) for x, y in hair_out_r[::-1]])
strands = []
for side in (-1, 1):
    # over the crown: from the parting, combed close round the head to behind the ears
    for k in range(30):
        f = k / 29.0
        sx = FX + side * (3 + f * 8)
        sy = 56 + f * 120
        cx = FX + side * (150 + f * 70 + irnd.uniform(-6, 6))
        cy = 60 + f * 60
        ex2 = FX + side * (262 + f * 18 + irnd.uniform(-5, 5))
        ey2 = 300 + f * 260
        strands.append(pen((sx, sy), (cx, cy), (ex2, ey2), 0.9 + 1.0 * math.sin(math.pi * f), 0.36 + 0.28 * (1 - f)))
    # the long fall, from beside the face to the bottom, gently waving
    for k in range(40):
        f = k / 39.0
        x1 = FX + side * (110 + f * 380 + irnd.uniform(-14, 14))
        # from the crown, round the head behind the face, then the long fall in front of the shoulders
        ctrl = [(FX + side * (30 + 170 * f), 62 + 120 * f ** 1.4), (FX + side * (200 + 50 * f), 150 + 60 * f),
                (FX + side * (256 + 34 * f), 330 + 20 * f), (FX + side * (262 + 70 * f), 620),
                (FX + side * (240 + 200 * f) * 0.5 + x1 * 0.5 - FX * 0.5, 1000), (x1, 1450)]
        pts = [(x + side * 6 * math.sin(y / 90.0 + k), y) if y > 650 else (x, y) for x, y in catmull(ctrl, closed=False, n=5)]
        strands.append(chalk(brush(pts, 0.8 + 1.1 * math.sin(math.pi * f) + irnd.uniform(0, 0.4), True, jitter=0.15), 0.26 + 0.3 * irnd.random()))
# loose hairs over the crown, catching the lamp
for k in range(11):
    x = FX + irnd.uniform(-60, 60)
    lean = irnd.uniform(-1, 1)
    h = irnd.uniform(18, 46)
    d = 'M %.1f 58 C %.1f %.1f %.1f %.1f %.1f %.1f' % (x, x + lean * 6, 58 - h * 0.4, x + lean * 20, 58 - h * 0.8, x + lean * 14 + irnd.uniform(-6, 6), 58 - h)
    strands.append('<path d="%s" fill="none" stroke="%s" stroke-width="0.7" stroke-opacity="%.2f" stroke-linecap="round"></path>'
                   % (d, PAPER, 0.2 + 0.25 * irnd.random()))
hair = '<path d="%s" fill="%s"></path>' % (hair_shape, HAIR) + ''.join(strands)

# ---- neck and shoulders: a dark knit with a round neck, its edge set with the drum signs ----
neck = poly(catmull([(878, 790), (884, 880), (880, 960), (872, 1010), (1048, 1010), (1040, 960), (1036, 880), (1042, 790)], closed=False, n=6)) + ' Z'
NECKLINE = 985
sweater = poly(catmull([(FX - 120, NECKLINE - 8), (FX - 380, NECKLINE + 30), (FX - 620, NECKLINE + 120), (FX - 780, NECKLINE + 320)], closed=False, n=8)
               + [(FX - 900, 2600), (FX + 900, 2600)]
               + catmull([(FX + 780, NECKLINE + 320), (FX + 620, NECKLINE + 120), (FX + 380, NECKLINE + 30), (FX + 120, NECKLINE - 8)], closed=False, n=8))
knit = ''.join('<path d="M %.1f %.1f q 4 6 8 0" fill="none" stroke="%s" stroke-width="0.9" stroke-opacity="0.12"></path>' % (x, y, PAPER)
               for y in range(int(NECKLINE + 40), 1160, 18) for x in range(int(FX - 260 + (y % 36) / 2), int(FX + 260), 22))
collar = []
for i in range(19):
    t = i / 18.0
    x = FX - 120 + 240 * t
    y = NECKLINE + 12 + 26 * (2 * t - 1) ** 2
    kind = ('rhomb', 'tri', 'ticks', 'tri')[i % 4]
    if kind == 'rhomb':
        collar.append('<path d="M %.1f %.1f l 4 6 l -4 6 l -4 -6 Z" fill="%s"></path>' % (x, y - 6, PAPER))
    elif kind == 'tri':
        collar.append('<path d="M %.1f %.1f l 5 8.5 l -10 0 Z" fill="none" stroke="%s" stroke-width="1.4" stroke-linejoin="round"></path>' % (x, y - 5, PAPER))
    else:
        collar.append('<path d="M %.1f %.1f v 10 M %.1f %.1f v 10" stroke="%s" stroke-width="1.7" stroke-linecap="round"></path>' % (x - 2.2, y - 5, x + 2.2, y - 5, PAPER))
band = lambda off: 'M %.1f %.1f Q %.1f %.1f %.1f %.1f' % (FX - 132, NECKLINE + 40 + off, FX, NECKLINE - 16 + off, FX + 132, NECKLINE + 40 + off)
shoulders = ('<path d="%s" fill="%s"></path>' % (sweater, '#191813') + knit
             + '<path d="%s" fill="%s"></path>' % (neck, DARK_SKIN)
             + pen((882, 800), (888, 900), (876, 1000), 2.0, 0.45) + pen((1038, 800), (1032, 900), (1044, 1000), 1.8, 0.3)
             + '<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="1.6" stroke-opacity="0.35"></path>'
             % (FX - 60, 862, FX, 900, FX + 60, 862, PAPER)                            # the shadow under the chin
             + '<path d="%s" fill="none" stroke="%s" stroke-width="1.8" opacity="0.75"></path>' % (band(-16), PAPER)
             + '<path d="%s" fill="none" stroke="%s" stroke-width="1.8" opacity="0.75"></path>' % (band(16), PAPER)
             + ''.join(collar))

# ---- features ----
def brow(inner, peak, outer):
    """a strong, brushed brow: dense short hairs, thick at the inner end and swept up and out toward the tail"""
    top = curve_pts((inner[0], inner[1] - 7), (peak[0], peak[1] - 6), outer, 16)
    bot = curve_pts((inner[0], inner[1] + 5), (peak[0], peak[1] + 9), outer, 16)
    s = '<path d="%s" fill="%s" fill-opacity="0.32"></path>' % (poly(top + bot[::-1]), PAPER)
    side = 1 if outer[0] > inner[0] else -1
    for k in range(34):
        t = k / 33.0
        p = curve_pts(inner, peak, outer, 33)[k]
        thick = 1.0 - 0.55 * t
        for j in range(2 if t < 0.7 else 1):
            dy = irnd.uniform(-3.5, 3.5) * thick
            ang = math.radians(-60 + 45 * t) if side > 0 else math.radians(-120 - 45 * t)
            L = 7 + 3 * thick
            x0, y0b = p[0] + irnd.uniform(-1.2, 1.2), p[1] + dy + 2
            s += chalk(stroke(x0, y0b, x0 + L * math.cos(ang), y0b + L * math.sin(ang), 1.8 + 1.0 * thick, steps=2, wob=0.25), 0.85)
    return s

def closed_eye(cx, flip):
    lid = curve_pts((cx - flip * 48, EY - 1), (cx, EY + 12), (cx + flip * 48, EY - 5), 18)
    s = chalk(brush(lid, 2.2, jitter=0.15), 0.95)
    s += pen((cx - flip * 42, EY - 13), (cx, EY - 27), (cx + flip * 44, EY - 13), 1.3, 0.5)          # the crease
    for k in range(13):
        t = 0.1 + 0.84 * k / 12.0
        px, py = lid[int(t * 18)]
        dx = flip * (t - 0.25) * 9                                                           # longer, sweeping out at the outer corner
        L = 5 + 6 * t
        s += chalk(stroke(px, py + 0.5, px + dx, py + L, 1.25, steps=2, wob=0.15), 0.85)
    return s

def earring(cx, cy):
    """a round silver drop, a bright highlight on its curve"""
    d = 'M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z' % (
        cx, cy - 24, cx + 17, cy - 18, cx + 17, cy + 22, cx, cy + 26, cx - 17, cy + 22, cx - 15, cy - 18, cx, cy - 24)
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="1.8"></path>' % (d, '#2A2823', PAPER)
            + pen((cx - 7, cy - 12), (cx - 11, cy + 4), (cx - 4, cy + 18), 3.2, 0.9)
            + pen((cx + 6, cy + 14), (cx + 10, cy + 6), (cx + 9, cy - 4), 1.4, 0.45))

freckles = ''
for k in range(46):
    while True:
        x, y = irnd.gauss(FX, 95), irnd.gauss(560, 45)
        if abs(x - FX) < 30 and y < 600:
            pass
        if 500 < y < 650 and all(math.hypot(x - c, (y - EY) * 1.6) > 60 for c in (LX, EX)):
            break
    freckles += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"></circle>' % (x, y, irnd.uniform(0.7, 1.4), PAPER, irnd.uniform(0.35, 0.7))
mole = '<circle cx="839" cy="578" r="2.6" fill="%s" fill-opacity="0.85"></circle>' % PAPER

nose = (pen((FX + 16, 478), (FX + 22, 548), (FX + 27, 598), 1.3, 0.3)                 # the shadow edge down the bridge
        + pen((FX - 36, 604), (FX - 41, 618), (FX - 31, 628), 1.5, 0.5)                # the creases of the wings
        + pen((FX + 36, 604), (FX + 41, 618), (FX + 31, 628), 1.5, 0.35)
        + pen((FX - 24, 630), (FX - 14, 637), (FX - 5, 633), 2.0, 0.7)                 # the nostrils
        + pen((FX + 5, 633), (FX + 14, 637), (FX + 24, 630), 2.0, 0.55))
mouth = (pen((FX - 86, 726), (FX - 46, 714), (FX - 20, 706), 1.9, 0.75)                # the upper lip, a clear bow
         + pen((FX - 20, 706), (FX - 8, 712), (FX, 711), 1.9, 0.75)
         + pen((FX, 711), (FX + 8, 712), (FX + 20, 706), 1.9, 0.7)
         + pen((FX + 20, 706), (FX + 46, 714), (FX + 84, 724), 1.9, 0.65)
         + pen((FX - 84, 726), (FX, 735), (FX + 82, 725), 2.4, 0.85)                   # where the lips meet
         + pen((FX - 72, 732), (FX, 778), (FX + 70, 731), 1.7, 0.6)                    # the full lower lip
         + pen((FX - 46, 745), (FX, 756), (FX + 44, 744), 1.2, 0.3) + pen((FX - 30, 754), (FX, 763), (FX + 28, 753), 1.1, 0.25))

features = (brow((893, 410), (812, 372), (731, 404)) + brow((1008, 408), (1108, 374), (1170, 414))
            + closed_eye(LX, -1) + nose + mouth + freckles + mole
            + earring(731, 624) + earring(1188, 626)
            + '<path d="%s" fill="none" stroke="%s" stroke-width="2.2" stroke-opacity="0.7"></path>' % (FACE_D, PAPER))

# ---- the eye we go into: it lies closed, then opens (the hole through the face is in the mask below) ----
A, TOPC, BOTC = 48, -42, 34                                  # half width, top and bottom of the opening (curve controls)
opening = 'M %d 0 Q 0 %d %d 0 Q 0 %d %d 0 Z' % (-A, TOPC, A, BOTC, -A)
lids_open = ('<path d="M %d 0 Q 0 %d %d 0" fill="none" stroke="%s" stroke-width="6" stroke-opacity="0.55" transform="translate(0 2.4)"></path>' % (-A, TOPC, A, NIGHT)
             + '<path d="M %d 0 Q 0 %d %d 0" fill="none" stroke="%s" stroke-width="2.4"></path>' % (-A, TOPC, A, PAPER)
             + '<path d="M %d 0 Q 0 %d %d 0" fill="none" stroke="%s" stroke-width="1.1" stroke-opacity="0.8"></path>' % (-A, BOTC, A, PAPER))
lashes_open = ''
for k in range(12):
    t = 0.1 + 0.82 * k / 11.0
    x = 2 * t * (1 - t) * 0 + (t * t - (1 - t) ** 2) * A
    y = 2 * t * (1 - t) * TOPC
    ang = math.radians(-90 + (t - 0.45) * 80)
    L = 8 + 4 * math.sin(math.pi * t) + 3 * t
    lashes_open += chalk(stroke(x, y - 1, x + L * math.cos(ang), y - 1 + L * math.sin(ang), 1.25, steps=2, wob=0.15), 0.85)
eye_closed = closed_eye(EX, 1)
crease_open = pen((EX - 44, EY - 28), (EX, EY - 42), (EX + 46, EY - 26), 1.3, 0.5)

# the mask: everything of the face shows, except the opening of the eye once it parts
BIG = 'x="-6000" y="-6000" width="14000" height="14000"'
mask = ('<mask id="introEyeMask" maskUnits="userSpaceOnUse" %s>' % BIG
        + '<rect %s fill="#FFFFFF"></rect>' % BIG
        + '<g transform="translate(%g %g)"><g style="transform-origin: 0 0; animation: introLid %gs linear both;">' % (EX, EY, INTRO_S)
        + '<path d="%s" fill="#000000"></path></g></g></mask>' % opening)

intro = ('<g class="orbit-intro" style="display: {{introDisplay}}; animation: introHide %gs linear both; cursor: pointer;" onClick="{{skipIntro}}" '
         'role="button" aria-label="A face with closed eyes. We move in toward one eye, it opens, and the orbit of stories lies inside it. Press to skip ahead, or, resting on her face, to go back in.">' % INTRO_S
         + '<g style="transform-origin: 0 0; animation: introZoom %gs linear both;">' % INTRO_S
         + '<rect %s fill="transparent"></rect>' % BIG          # a press anywhere skips the way in
         + mask
         + '<g mask="url(#introEyeMask)">' + hair + shoulders + face + features + '</g>'
         + '<g style="animation: introClosed %gs linear both;">' % INTRO_S + eye_closed + '</g>'
         + '<g style="animation: introOpenLash %gs linear both;">' % INTRO_S + crease_open + '</g>'
         + '<g transform="translate(%g %g)"><g style="transform-origin: 0 0; animation: introLid %gs linear both;">' % (EX, EY, INTRO_S)
         + '<g style="animation: introLidLine %gs linear both;">' % INTRO_S + lids_open + '</g>'
         + '<g style="animation: introOpenLash %gs linear both;">' % INTRO_S + lashes_open + '</g></g></g>'
         + '</g></g>')

# ---- the timing, as shares of the whole: hold, move in, wait, open, hold, go through ----
def zoom_frame(pct, cx, cy, s, ease=None):
    tf = ' animation-timing-function: %s;' % ease if ease else ''
    return '  %.2f%% { transform: translate(%.1fpx, %.1fpx) scale(%.4f) translate(%.1fpx, %.1fpx);%s }' % (pct, cx, cy, s, -EX, -EY, tf)
S1 = 10.0
zoom = [zoom_frame(0, EX, EY, 1), zoom_frame(12, EX, EY, 1, 'cubic-bezier(0.55, 0, 0.35, 1)')]
zoom.append(zoom_frame(46, 960, 540, S1))
# then on through the opening, the zoom quickening as we pass between the lids
for pct, s in ((74, S1), (79, 12.7), (83.5, 16.7), (87.5, 23.0), (90.5, 32.5), (93, 46.7), (95, 70.0), (96.5, 107.0), (100, 107.0)):
    zoom.append(zoom_frame(pct, 960, 540, s))
intro_css = '@keyframes introZoom {\n' + '\n'.join(zoom) + '\n}\n\n'
# the lids: closed, a flutter as if waking, then open
intro_css += ('@keyframes introLid {\n'
              '  0%, 52% { transform: scale(1, 0.001); animation-timing-function: ease-out; }\n'
              '  55% { transform: scale(1, 0.2); animation-timing-function: ease-in-out; }\n'
              '  57.5% { transform: scale(1, 0.05); animation-timing-function: cubic-bezier(0.2, 0.7, 0.2, 1); }\n'
              '  68%, 100% { transform: scale(1, 1); }\n}\n\n')
intro_css += '@keyframes introLidLine {\n  0%, 52% { opacity: 0; }\n  53.5%, 100% { opacity: 1; }\n}\n\n'
intro_css += '@keyframes introClosed {\n  0%, 52% { opacity: 1; }\n  56%, 100% { opacity: 0; }\n}\n\n'
intro_css += '@keyframes introOpenLash {\n  0%, 57% { opacity: 0; }\n  65%, 100% { opacity: 1; }\n}\n\n'
intro_css += ('@keyframes introHide {\n  0%, 95.5% { opacity: 1; visibility: visible; }\n'
              '  99% { opacity: 0; visibility: visible; }\n  100% { opacity: 0; visibility: hidden; }\n}\n\n')
# the orbit waits unseen behind the face, small, and grows to its place as we pass through the eye
orbit_frames = ['  0%, 50% { visibility: hidden; transform: scale(0.45); }', '  50.1%, 74% { visibility: visible; transform: scale(0.45); }']
for pct, k in ((79, 0.5), (83.5, 0.56), (87.5, 0.64), (90.5, 0.73), (93, 0.83), (95, 0.93), (96.5, 1.0), (100, 1.0)):
    orbit_frames.append('  %.1f%% { visibility: visible; transform: scale(%.3f); }' % (pct, k))
intro_css += '@keyframes introOrbit {\n' + '\n'.join(orbit_frames) + '\n}\n'
