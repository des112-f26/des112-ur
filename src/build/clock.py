import sys, os, re, math, random
root = sys.argv[1]
src = open(os.path.join(root, 'project/Abstract.dc.html'), encoding='utf-8').read()

sun_d = re.search(r'<path d="(M 3\.6 -96\.9[^"]*)" fill="#1B1A17" fill-rule="evenodd">', src).group(1)
land_d = re.search(r'<path d="(M -4\.2 -16\.2[^"]*)" fill="#3F9A5B"', src).group(1)

PEN = '#4F4B46'

def pencil(d, w=2.4, extra=''):
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round" %s></path>'
            '<path d="%s" transform="translate(0.9 0.7)" fill="none" stroke="%s" stroke-opacity="0.45" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round" %s></path>') % (d, PEN, w, extra, d, PEN, w * 0.45, extra)

def circ(r):
    return 'M %g 0 A %g %g 0 1 1 %g 0 A %g %g 0 1 1 %g 0 Z' % (r, r, r, -r, r, r, r)

RE = 140          # earth radius (the clock's hub)
RS = 425          # the Earth's orbit: the long, fast hand (wide enough that the Moon clears the sun's rays)
MOR = 185         # the Moon's orbit round the Earth
GK = 0.92         # the whole sky drawn a little smaller so the wider orbit still fits the frame
ES = 1.0          # the Earth's size on its orbit (big enough to show each story up close)
SS = 1.1          # the sun's size in the middle
RM, MR = 188, 28  # moon centre and moon radius: the short, slow hand
TIP = RS - 159.7  # tip of the sun's long ray

# clock face: faint ring and twelve hour ticks
ticks = []
for i in range(12):
    a = math.radians(i * 30 - 90)
    c, s = math.cos(a), math.sin(a)
    if i == 0:
        for off in (-7, 7):
            ox, oy = -s * off, c * off
            ticks.append('M %.1f %.1f L %.1f %.1f' % (472 * c + ox, 472 * s + oy, 504 * c + ox, 504 * s + oy))
    else:
        r0 = 470 if i % 3 == 0 else 480
        ticks.append('M %.1f %.1f L %.1f %.1f' % (r0 * c, r0 * s, 500 * c, 500 * s))
PAPER = '#EFE8D8'
# engraved clock face: ink lines cut out of the dark sky by a paper edge, so they read on sky and snow alike
NIGHT = '#15140F'
face = ('<circle cx="0" cy="0" r="514" fill="none" stroke="%s" stroke-opacity="0.85" stroke-width="5"></circle>' % NIGHT
        + '<circle cx="0" cy="0" r="514" fill="none" stroke="%s" stroke-opacity="0.75" stroke-width="1.4"></circle>' % PAPER
        + '<path d="%s" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"></path>' % (' '.join(ticks), NIGHT)
        + '<path d="%s" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round"></path>' % (' '.join(ticks), PAPER))

# the path between the memories is strung with the same ornaments that hang from the Earth: ring, star, double ring
def ornament(kind):
    if kind == 'ring':
        return '<circle cx="0" cy="0" r="4" fill="#15140F" stroke="%s" stroke-width="1.4"></circle>' % PAPER
    if kind == 'rings':
        return ('<circle cx="-3.4" cy="0" r="3.4" fill="#15140F" stroke="%s" stroke-width="1.3"></circle>'
                '<circle cx="3.4" cy="0" r="3.4" fill="#15140F" stroke="%s" stroke-width="1.3"></circle>') % (PAPER, PAPER)
    return '<path d="%s" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round"></path>' % (
        ' '.join('M %.1f %.1f L %.1f %.1f' % (-4.5 * math.cos(math.radians(t)), -4.5 * math.sin(math.radians(t)),
                                             4.5 * math.cos(math.radians(t)), 4.5 * math.sin(math.radians(t))) for t in (0, 60, 120)), PAPER)
chain = ['ring', 'star', 'rings', 'ring', 'star', 'ring']
orbits = ''
n = 0
for gap in range(12):
    for off in (10.5, 15.0, 19.5):
        ang = gap * 30 + off
        # they pulse in time with the sun
        orbits += ('<g transform="rotate(%.1f) translate(0 -%d)" opacity="0.85"><g class="anim" style="transform-origin: 0 0; animation: ornPulse 2.4s ease-in-out infinite; animation-play-state: {{play}};">' % (ang, RS)
                   + ornament(chain[n % len(chain)]) + '</g></g>')
        n += 1

# ---- drum-painting brush (same hand as the earlier drum symbols) ----
INK = '#1B1A17'
rnd = random.Random(23)

def fnum(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')

def brush(pts, w, taper=True, jitter=0.5):
    n = len(pts)
    left, right = [], []
    ph = rnd.random() * 6.28
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        t = i / (n - 1)
        k = min(1.0, 0.45 + 2.2 * t) * min(1.0, 0.35 + 2.2 * (1 - t)) if taper else 1.0
        ww = max(w * k * (0.85 + 0.22 * math.sin(ph + t * 7.0)) + rnd.uniform(-jitter, jitter), 1.2)
        left.append((x + nx * ww / 2, y + ny * ww / 2))
        right.append((x - nx * ww / 2, y - ny * ww / 2))
    return 'M ' + ' L '.join(fnum(a) + ' ' + fnum(b) for a, b in left + right[::-1]) + ' Z'

def bline(x1, y1, x2, y2, steps=6, wob=0.6):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        if 0 < i < steps:
            x += rnd.uniform(-wob, wob)
            y += rnd.uniform(-wob, wob)
        pts.append((x, y))
    return pts

def stroke(x1, y1, x2, y2, w, taper=True, steps=6, wob=0.6):
    return brush(bline(x1, y1, x2, y2, steps, wob), w, taper)

def bring(r, w, wob=1.2, n=72):
    outer, inner = [], []
    ph = rnd.random() * 6.28
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r + wob * math.sin(3 * a + ph) + rnd.uniform(-0.4, 0.4)
        ww = w * (0.85 + 0.25 * math.sin(2 * a + ph * 1.7)) + rnd.uniform(-0.5, 0.5)
        outer.append(((rr + ww / 2) * math.cos(a), (rr + ww / 2) * math.sin(a)))
        inner.append(((rr - ww / 2) * math.cos(a), (rr - ww / 2) * math.sin(a)))
    return ('M ' + ' L '.join(fnum(x) + ' ' + fnum(y) for x, y in outer) + ' Z M '
            + ' L '.join(fnum(x) + ' ' + fnum(y) for x, y in inner[::-1]) + ' Z')

def ink(d):
    return '<path d="%s" fill="%s" fill-rule="evenodd"></path>' % (d, INK)

# ---- the Earth as a drum-world, engraved: sky over the world line, the land below with a goahti and reindeer ----
EI = 134   # inside the drum frame
HZ = 12    # the world line
LWK = 0.58  # engraving: thinner lines than the painted brush

def goahti(gx, gy):
    s = []
    s.append(stroke(gx - 26, gy + 23, gx - 2, gy - 21, 5.5 * LWK))
    s.append(stroke(gx + 26, gy + 23, gx + 2, gy - 21, 5.5 * LWK))
    s.append(stroke(gx - 2, gy - 21, gx + 9, gy - 34, 3.6 * LWK, steps=3))
    s.append(stroke(gx + 2, gy - 21, gx - 9, gy - 34, 3.6 * LWK, steps=3))
    s.append(stroke(gx - 31, gy + 23, gx + 31, gy + 23, 5 * LWK, taper=False))
    s.append(brush(bline(gx - 8, gy + 23, gx, gy + 8, 3, 0.3) + bline(gx, gy + 8, gx + 8, gy + 23, 3, 0.3)[1:], 3.4 * LWK))
    return s

def reindeer(rx, ry, k=1.0):
    p = lambda x, y: (rx + x * k, ry + y * k)
    def st(a, b, w, steps=4):
        (x1, y1), (x2, y2) = p(*a), p(*b)
        return stroke(x1, y1, x2, y2, w * max(k, 0.8) * LWK, steps=steps, wob=0.4)
    s = [brush([p(-22, 0), p(-8, -3), p(8, -3), p(21, 0)], 7.5 * max(k, 0.8) * LWK, taper=False)]
    for a, b in [((-17, 0), (-20, 24)), ((-10, 0), (-9, 24)), ((10, 0), (11, 24)), ((17, 0), (20, 24))]:
        s.append(st(a, b, 3.4, 3))
    s.append(st((-21, 0), (-31, -14), 5, 3))
    s.append(st((-31, -14), (-42, -10), 4.4, 3))
    s.append(st((20, -1), (26, -6), 3, 2))
    for a, b in [((-30, -15), (-25, -34)), ((-27, -26), (-17, -30)), ((-26, -31), (-33, -40)),
                 ((-33, -15), (-40, -32)), ((-38, -25), (-47, -27))]:
        s.append(st(a, b, 2.8, 3))
    return s

def pine(tx, ty):
    s = [stroke(tx, ty + 28, tx, ty - 26, 3.6 * LWK, steps=5)]
    for yy, w in [(-18, 6), (-8, 9), (2, 12), (12, 14)]:
        s.append(stroke(tx, ty + yy, tx - w, ty + yy + 9, 2.8 * LWK, steps=2))
        s.append(stroke(tx, ty + yy, tx + w, ty + yy + 9, 2.8 * LWK, steps=2))
    return s

figures = goahti(-66, 56) + pine(-18, 54) + reindeer(48, 60) + reindeer(94, 34, 0.68)
world_line = brush(bline(-math.sqrt(EI * EI - HZ * HZ) + 2, HZ, math.sqrt(EI * EI - HZ * HZ) - 2, HZ, 14, 0.9), 3.6, taper=False)

def wavy_lines(y_from, y_to, step, x_half=150, amp=0.8):
    out = []
    y = y_from
    while y <= y_to:
        ph = rnd.random() * 6.28
        pts = ['%.0f %.1f' % (x, y + amp * math.sin(x / 19.0 + ph)) for x in range(-x_half, x_half + 1, 10)]
        out.append('M ' + ' L '.join(pts))
        y += step
    return ' '.join(out)

sky_lines = wavy_lines(-140, HZ - 4, 4.4)
land_dash = ' '.join('M %.0f %.0f h %.0f' % (rnd.uniform(-130, 120), rnd.uniform(HZ + 6, 132), rnd.uniform(3, 9)) for _ in range(70))

# the drum frame from the engraving: two rings with fine hatching between, pendants hanging below
FR0, FR1 = EI + 2, EI + 12
frame_hatch = ' '.join('M %.1f %.1f L %.1f %.1f' % (FR0 * math.cos(math.radians(a)), FR0 * math.sin(math.radians(a)),
                                                     FR1 * math.cos(math.radians(a + 1.2)), FR1 * math.sin(math.radians(a + 1.2)))
                       for a in [i * 2.5 for i in range(144)])
pend = []
for ang, L, kind in [(56, 9, 'ring'), (70, 12, 'star'), (84, 13, 'rings'), (98, 13, 'ring'), (112, 12, 'star'), (126, 9, 'ring')]:
    a = math.radians(ang)
    x0, y0 = FR1 * math.cos(a), FR1 * math.sin(a)
    x1, y1 = x0, y0 + L
    pend.append('<path d="M %.1f %.1f V %.1f" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round"></path>' % (x0, y0, y1, PAPER))
    if kind == 'ring':
        pend.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="%s" stroke-width="1.4"></circle>' % (x1, y1 + 4, NIGHT, PAPER))
    elif kind == 'rings':
        pend.append('<circle cx="%.1f" cy="%.1f" r="3.4" fill="%s" stroke="%s" stroke-width="1.3"></circle><circle cx="%.1f" cy="%.1f" r="3.4" fill="%s" stroke="%s" stroke-width="1.3"></circle>' % (x1 - 3.4, y1 + 3.4, NIGHT, PAPER, x1 + 3.4, y1 + 3.4, NIGHT, PAPER))
    else:
        cx_, cy_ = x1, y1 + 4.5
        pend.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round"></path>' % (
            ' '.join('M %.1f %.1f L %.1f %.1f' % (cx_ - 4.5 * math.cos(math.radians(t)), cy_ - 4.5 * math.sin(math.radians(t)),
                                                 cx_ + 4.5 * math.cos(math.radians(t)), cy_ + 4.5 * math.sin(math.radians(t))) for t in (0, 60, 120)), PAPER))

# ---- the ring round the Earth is the northern lights: a soft glow with curtains of fine rays that drift and shimmer ----
ar = random.Random(77)
def aurora_rays(n, r_in, len_lo, len_hi, jitter):
    d = []
    for i in range(n):
        a = math.radians(i * 360.0 / n + ar.uniform(-jitter, jitter))
        L = ar.uniform(len_lo, len_hi) * (0.75 + 0.25 * math.sin(i * 0.37) ** 2)
        r0 = r_in + ar.uniform(-1.5, 2.5)
        d.append('M %.1f %.1f L %.1f %.1f' % (r0 * math.cos(a), r0 * math.sin(a), (r0 + L) * math.cos(a), (r0 + L) * math.sin(a)))
    return ' '.join(d)
def aurora_loop(r0, a1, k1, a2, k2, ph):
    pts = []
    for deg in range(0, 360, 4):
        t = math.radians(deg)
        r = r0 + a1 * math.sin(k1 * t + ph) + a2 * math.sin(k2 * t + ph * 2.3)
        pts.append('%.1f %.1f' % (r * math.cos(t), r * math.sin(t)))
    return 'M ' + ' L '.join(pts) + ' Z'

# an aura of northern-light colours: no lines, only soft glow that breathes and slowly shifts round the Earth
aura_bands = [  # radius, wobble, colour, width, opacity, seconds per turn
    (FR0 + 10, (5, 3, 3, 5, 0.6), '#3EE6C8', 26, 0.55, 60),
    (FR0 + 24, (8, 2, 5, 4, 1.9), '#2BB3D9', 30, 0.4, -75),
    (FR0 + 38, (10, 3, 6, 2, 3.3), '#7A5CFA', 34, 0.34, 90),
]
aurora_ring = ('<g class="anim" style="transform-origin: 0 0; animation: auroraBreathe 6s ease-in-out infinite alternate; animation-play-state: {{play}};">'
               '<circle cx="0" cy="0" r="%d" fill="url(#orbitAuroraGlow)"></circle></g>' % (FR0 + 60))
for i, (r0, (a1, k1, a2, k2, ph), col, w, op, secs) in enumerate(aura_bands):
    aurora_ring += ('<g class="anim" style="transform-origin: 0 0; animation: spin %ds linear infinite%s, auroraShimmer %.1fs ease-in-out infinite alternate; animation-play-state: {{play}};">'
                    % (abs(secs), ' reverse' if secs < 0 else '', 4.5 + i * 1.3)
                    + '<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-opacity="%g" filter="url(#orbitAuraBlur)"></path></g>'
                    % (aurora_loop(r0, a1, k1, a2, k2, ph), col, w, op))

# northern lights that pour out of the Earth while you hold and drag it: the soft aura, and waves of light rolling outward
ripples = ''
for i, (col, ph) in enumerate([('#3EE6C8', 0.3), ('#2BB3D9', 1.7), ('#7A5CFA', 2.9), ('#8FF3E4', 4.1)]):
    ripples += ('<g class="anim" style="opacity: 0; transform-origin: 0 0; animation: auroraOut 2.8s ease-out %.2fs infinite; animation-play-state: {{play}};">' % (i * 0.7)
                + '<path d="%s" fill="none" stroke="%s" stroke-width="16" stroke-opacity="1" filter="url(#orbitAuraBlur)"></path></g>'
                % (aurora_loop(FR0 + 6, 5, 3 + i, 3, 7 - i, ph), col))
drag_lights = '<g style="opacity: {{auroraOn}}; transition: opacity 0.7s ease;">' + aurora_ring + ripples + '</g>'

earth = ('<clipPath id="orbitEarthClip"><circle cx="0" cy="0" r="%d"></circle></clipPath>' % FR0
         + drag_lights
         + '<circle cx="0" cy="0" r="%d" fill="#F3EEE3"></circle>' % FR0)
# the engraved lines sit above day and night, like ink on a drum skin

# ---- the story painted on the Earth, acted out as it goes round the sun ----
# A rich Norwegian lady falls in love with a Sámi boy, a love they are not allowed to have.
# One round of the Earth is one telling: the figures turn, walk, reach, hold hands, are pushed apart
# by a church rising between them, and walk home; the heart is born, grows, breaks, and its halves stay tied by a thread.
# black and white, like the engraving: her dress dark, his gákti a mid grey, hearts in ink, lit windows left as paper
DRESS, GAKTI, RED, GOLD = '#2E2C27', '#8F8A7F', '#2E2C27', PAPER
HEART = 'M 0 24 C -30 4 -22 -22 -8 -20 C -3 -19 0 -14 0 -11 C 0 -14 3 -19 8 -20 C 22 -22 30 4 0 24 Z'
HALF_L = 'M 0 24 C -30 4 -22 -22 -8 -20 C -3 -19 0 -14 0 -11 L -4 -3 L 2 4 L -3 12 Z'
HALF_R = 'M 0 24 C 30 4 22 -22 8 -20 C 3 -19 0 -14 0 -11 L -4 -3 L 2 4 L -3 12 Z'
G = 84  # where feet stand

def ln(x1, y1, x2, y2, w=3.0, steps=3):
    return ink(stroke(x1, y1, x2, y2, w * LWK, steps=steps, wob=0.25))

def head(x, y, r):
    return '<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="1.6"></circle>' % (x, y, r, PAPER, INK)

def anim(name, inner, base='', extra=''):
    """a group driven by one keyframe track that lasts exactly one round of the Earth"""
    t = (' transform="%s"' % base) if base else ''
    return '<g class="anim"%s style="transform-origin: 0 0; %sanimation: %s {{earthT}} linear infinite; animation-play-state: {{play}};">%s</g>' % (t, extra, name, inner)

def front_arm(track):
    # drawn hanging from the shoulder at the group's origin; the track swings it
    return '<g transform="translate(4 -49)">' + anim(track, ln(0, 0, 0, 18), 'rotate(-25)') + '</g>'

def lady_body():
    dress = 'M -4 -47 L -18 0 L 18 0 L 4 -47 Z'
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % (dress, DRESS, INK)
            + ln(-5, -38, 5, -38, 2.4) + ln(-14, -14, 14, -14, 2) + ln(0, -53, 0, -47, 2.6)
            + ln(-4, -49, -11, -31) + head(0, -59, 6.5)
            + ln(-12, -65, 12, -65, 2.8) + '<path d="M -5 -65 L -4 -72 L 5 -72 L 6 -65 Z" fill="%s" stroke="%s" stroke-width="1.3"></path>' % (INK, INK)
            + ln(5, -71, 12, -79, 2, 2)
            + '<circle cx="0" cy="-49" r="1.6" fill="%s"></circle>' % GOLD)

def boy_body():
    tunic = 'M -5 -50 L -12 -24 L 12 -24 L 5 -50 Z'
    return (ln(-4, -24, -6, 0, 3.2) + ln(4, -24, 6, 0, 3.2)
            + '<path d="%s" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % (tunic, GAKTI, INK)
            + '<path d="M -12 -26 L 12 -26" stroke="%s" stroke-width="2.4"></path><path d="M -8 -35 L 8 -35" stroke="%s" stroke-width="1.8"></path>' % (RED, GOLD)
            + ln(0, -55, 0, -50, 2.6) + ln(-4, -49, -11, -31) + head(0, -59, 6)
            + '<path d="M -6 -64 L -11 -77 L -4 -67 L -3 -79 L 0 -67 L 3 -79 L 4 -67 L 11 -77 L 6 -64 Z" fill="%s" stroke="%s" stroke-width="1.2" stroke-linejoin="round"></path>' % (GAKTI, INK)
            + '<path d="M -6.5 -64.5 L 6.5 -64.5" stroke="%s" stroke-width="2"></path>' % RED)

def house():
    s = (ln(-20, 0, -20, -26) + ln(20, 0, 20, -26) + ln(-24, 0, 24, 0) + ln(-25, -25, 0, -44) + ln(25, -25, 0, -44)
         + ln(11, -34, 11, -44, 2.6, 2) + ln(-5, 0, -5, -11, 2.4, 2) + ln(5, 0, 5, -11, 2.4, 2) + ln(-5, -11, 5, -11, 2.4, 2))
    for wx in (-15, 9):
        s += '<rect x="%g" y="-22" width="7" height="7" fill="%s" stroke="%s" stroke-width="1.2"></rect>' % (wx, GOLD, INK)
    return s

def church():
    return (ln(-16, 0, -16, -22) + ln(16, 0, 16, -22) + ln(-20, 0, 20, 0) + ln(-19, -21, 0, -33) + ln(19, -21, 0, -33)
            + ln(0, -33, 0, -58, 3) + ln(-6, -50, 6, -50, 3) + ln(-4, 0, -4, -10, 2.4, 2) + ln(4, 0, 4, -10, 2.4, 2) + ln(-4, -10, 4, -10, 2.4, 2))

def hut():
    return ''.join(ink(d) for d in goahti(0, -23))

def at(x, y, inner, s=1.0):
    return '<g transform="translate(%g %g) scale(%g)">%s</g>' % (x, y, s, inner)

def aurora_sky():
    out = ''
    for (y0, col, amp) in [(-92, '#3FE0A0', 7), (-80, '#36C2C0', 6), (-104, '#8E7BE6', 5)]:
        pts = ' L '.join('%d %.1f' % (x, y0 + amp * math.sin(x / 17.0 + y0)) for x in range(-70, 71, 5))
        out += '<path d="M %s" fill="none" stroke="%s" stroke-width="4" stroke-opacity="0.75" stroke-linecap="round"></path>' % (pts, col)
    return out

# --- keyframe tracks (percent of one round) ---
tracks = {}
def track(name, frames):
    tracks[name] = '@keyframes %s {\n%s\n}' % (name, '\n'.join('  %g%% { %s }' % (p, css) for p, css in frames))

def tx(x, y=G):
    return 'transform: translate(%gpx, %gpx);' % (x, y)

# where each stands: home, walk to meet, step closer, hold, pushed apart, walk home
track('ladyMove', [(0, tx(-42)), (10, tx(-42)), (22, tx(-24)), (26, tx(-24)), (36, tx(-14)), (56, tx(-14)),
                   (64, tx(-48)), (78, tx(-48)), (90, tx(-42)), (100, tx(-42))])
track('boyMove', [(0, tx(40)), (10, tx(40)), (22, tx(24)), (26, tx(24)), (36, tx(14)), (56, tx(14)),
                  (64, tx(48)), (78, tx(48)), (90, tx(40)), (100, tx(40))])
# which way each faces: turned away at home, toward each other in between
face_l = lambda s: 'transform: scale(%g, 1);' % s
track('ladyFace', [(0, face_l(-1)), (8, face_l(-1)), (10, face_l(1)), (76, face_l(1)), (78, face_l(-1)), (100, face_l(-1))])
track('boyFace', [(0, face_l(1)), (8, face_l(1)), (10, face_l(-1)), (76, face_l(-1)), (78, face_l(1)), (100, face_l(1))])
# a small bob while walking
bob = [(0, 'transform: translateY(0px);')]
for a, b in [(10, 22), (26, 36), (78, 90)]:
    bob.append((a, 'transform: translateY(0px);'))
    k = 0
    p = a + 0.75
    while p < b:
        bob.append((round(p, 2), 'transform: translateY(%gpx);' % (-2.4 if k % 2 == 0 else 0)))
        k += 1
        p += 0.75
    bob.append((b, 'transform: translateY(0px);'))
bob.append((100, 'transform: translateY(0px);'))
track('walkBob', bob)
# the front arm: hanging, reaching out, holding hands, pushed back, reaching again, hanging
rot = lambda d: 'transform: rotate(%gdeg);' % d
track('armSwing', [(0, rot(-25)), (20, rot(-25)), (24, rot(-100)), (30, rot(-100)), (36, rot(-44)), (56, rot(-44)),
                   (60, rot(-20)), (66, rot(-100)), (76, rot(-100)), (78, rot(-25)), (100, rot(-25))])
# the heart: born small between them, rises and grows while they hold hands, gone when it breaks
hw = lambda o, x, y, s: 'opacity: %g; transform: translate(%gpx, %gpx) scale(%g);' % (o, x, y, s)
track('heartWhole', [(0, hw(0, 0, -10, 0.01)), (22, hw(0, 0, -10, 0.01)), (25, hw(1, 0, -10, 0.36)), (31, hw(1, 0, -16, 0.42)),
                     (42, hw(1, 0, -32, 0.9)), (57, hw(1, 0, -32, 0.9)), (58, hw(0, 0, -32, 0.95)), (100, hw(0, 0, -32, 0.95))])
hh = lambda o, x, y, r, s: 'opacity: %g; transform: translate(%gpx, %gpx) rotate(%gdeg) scale(%g);' % (o, x, y, r, s)
for name, sgn in (('halfL', -1), ('halfR', 1)):
    track(name, [(0, hh(0, 0, -32, 0, 0.9)), (57.5, hh(0, 0, -32, 0, 0.9)), (58, hh(1, 4 * sgn, -32, 8 * sgn, 0.9)),
                 (62, hh(1, 14 * sgn, -36, 14 * sgn, 0.8)), (74, hh(1, 46 * sgn, -30, 10 * sgn, 0.6)),
                 (94, hh(1, 46 * sgn, -30, 10 * sgn, 0.6)), (100, hh(0, 46 * sgn, -30, 10 * sgn, 0.6))])
track('thread', [(0, 'opacity: 0;'), (76, 'opacity: 0;'), (81, 'opacity: 1;'), (94, 'opacity: 1;'), (100, 'opacity: 0;')])
# the church rises out of the ground between them, and sinks again once they are home
ch = lambda o, s: 'opacity: %g; transform: scaleY(%g);' % (o, s)
track('churchRise', [(0, ch(0, 0.01)), (57, ch(0, 0.01)), (58, ch(1, 0.05)), (64, ch(1, 1)), (84, ch(1, 1)), (92, ch(0, 0.01)), (100, ch(0, 0.01))])
# northern lights while they are together

def figure(move, face, body, base_x, base_face):
    inner = anim('walkBob', body + front_arm('armSwing'))
    return anim(move, anim(face, inner, 'scale(%g 1)' % base_face), 'translate(%g %g)' % (base_x, G))

story = (
    at(-70, 82, house(), 0.7) + at(72, 82, hut(), 0.6)
    + '<g transform="translate(0 82)">' + anim('churchRise', church(), 'scale(1 0.01)', extra='opacity: 0; ') + '</g>'
    + figure('ladyMove', 'ladyFace', lady_body(), -42, -1)
    + figure('boyMove', 'boyFace', boy_body(), 40, 1)
    + anim('heartWhole', '<path d="%s" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round"></path>' % (HEART, RED, INK), extra='opacity: 0; ')
    + anim('halfL', '<path d="%s" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round"></path>' % (HALF_L, RED, INK), extra='opacity: 0; ')
    + anim('halfR', '<path d="%s" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round"></path>' % (HALF_R, RED, INK), extra='opacity: 0; ')
    + anim('thread', '<path d="M -42 -38 Q 0 -88 42 -38" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="2 5" stroke-linecap="round"></path>' % INK, extra='opacity: 0; ')
)
scene_css = '\n\n'.join(tracks.values())

# the story keeps to where there is light: a small upright stage, always pushed toward the sun inside the lit half
STORY_K, STORY_D = 1, 0   # the drum fills the whole Earth
ground = ink(brush(bline(-92, 87, 92, 87, 12, 0.6), 3.2, taper=True))
earth_story = '<g transform="translate(0 -14)">' + ground + story + '</g>'

# ---- the story as small circles along the Earth's path, like beads on the orbit ----
# Circle i sits where the Earth will be after i twelfths of a round and holds the story frozen at that moment,
# so when the big Earth passes over a small circle, it shows that same moment, alive.
def lerp_track(frames, p):
    for (p0, v0), (p1, v1) in zip(frames, frames[1:]):
        if p0 <= p <= p1:
            t = 0 if p1 == p0 else (p - p0) / (p1 - p0)
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * t for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * t
    return frames[-1][1]

T_LADY_X = [(0, -42), (10, -42), (22, -24), (26, -24), (36, -14), (56, -14), (64, -48), (78, -48), (90, -42), (100, -42)]
T_BOY_X = [(0, 40), (10, 40), (22, 24), (26, 24), (36, 14), (56, 14), (64, 48), (78, 48), (90, 40), (100, 40)]
T_FACE = [(0, -1), (8, -1), (10, 1), (76, 1), (78, -1), (100, -1)]
T_ARM = [(0, -25), (20, -25), (24, -100), (30, -100), (36, -44), (56, -44), (60, -20), (66, -100), (76, -100), (78, -25), (100, -25)]
T_HEART = [(0, (0, -10, 0.01)), (22, (0, -10, 0.01)), (25, (1, -10, 0.36)), (31, (1, -16, 0.42)), (42, (1, -32, 0.9)),
           (57, (1, -32, 0.9)), (58, (0, -32, 0.95)), (100, (0, -32, 0.95))]
T_HALF = [(0, (0, 0, -32, 0, 0.9)), (57.5, (0, 0, -32, 0, 0.9)), (58, (1, 4, -32, 8, 0.9)), (62, (1, 14, -36, 14, 0.8)),
          (74, (1, 46, -30, 10, 0.6)), (94, (1, 46, -30, 10, 0.6)), (100, (0, 46, -30, 10, 0.6))]
T_THREAD = [(0, 0), (76, 0), (81, 1), (94, 1), (100, 0)]
T_CHURCH = [(0, (0, 0.01)), (57, (0, 0.01)), (58, (1, 0.05)), (64, (1, 1)), (84, (1, 1)), (92, (0, 0.01)), (100, (0, 0.01))]

def still_figure(body, x, face, arm):
    return ('<g transform="translate(%.1f %d) scale(%g 1)">' % (x, G, face) + body
            + '<g transform="translate(4 -49) rotate(%.0f)">' % arm + ln(0, 0, 0, 18) + '</g></g>')

def still_story(p):
    s = at(-70, 82, house(), 0.7) + at(72, 82, hut(), 0.6)
    o, sy = lerp_track(T_CHURCH, p)
    if o > 0.02:
        s += '<g transform="translate(0 82) scale(1 %.2f)" opacity="%.2f">%s</g>' % (sy, o, church())
    arm = lerp_track(T_ARM, p)
    face = lerp_track(T_FACE, p)
    s += still_figure(lady_body(), lerp_track(T_LADY_X, p), face, arm)
    s += still_figure(boy_body(), lerp_track(T_BOY_X, p), -face, arm)
    o, y, k = lerp_track(T_HEART, p)
    if o > 0.02:
        s += '<g transform="translate(0 %.1f) scale(%.2f)" opacity="%.2f"><path d="%s" fill="%s" stroke="%s" stroke-width="2.2"></path></g>' % (y, k, o, HEART, RED, INK)
    o, x, y, r, k = lerp_track(T_HALF, p)
    if o > 0.02:
        for d, sg in ((HALF_L, -1), (HALF_R, 1)):
            s += '<g transform="translate(%.1f %.1f) rotate(%.0f) scale(%.2f)" opacity="%.2f"><path d="%s" fill="%s" stroke="%s" stroke-width="2.2"></path></g>' % (x * sg, y, r * sg, k, o, d, RED, INK)
    o = lerp_track(T_THREAD, p)
    if o > 0.02:
        s += '<path d="M -42 -38 Q 0 -88 42 -38" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="2 5" stroke-linecap="round" opacity="%.2f"></path>' % (INK, o)
    return '<g transform="translate(0 -14)">' + ground + s + '</g>'

THUMB_R, THUMB_K = 36, 0.3
thumbs = '<clipPath id="orbitThumbClip"><circle cx="0" cy="0" r="%d"></circle></clipPath>' % (THUMB_R - 3)
for i in range(12):
    ang = i * 30
    thumbs += ('<g transform="rotate(%d) translate(0 -%d) rotate(%d)">' % (ang, RS, -ang)
               + '<circle cx="0" cy="0" r="%d" fill="%s" stroke="%s" stroke-width="1.6"></circle>' % (THUMB_R, '#F3EEE3', PAPER)
               + '<circle cx="0" cy="0" r="%d" fill="none" stroke="%s" stroke-width="0.9"></circle>' % (THUMB_R - 3, INK)
               + '<g clip-path="url(#orbitThumbClip)"><g transform="scale(%g)">%s</g></g></g>' % (THUMB_K, still_story(i * 100.0 / 12)))
earth_ink = (''
             + '<circle cx="0" cy="0" r="%d" fill="none" stroke="%s" stroke-opacity="0.85" stroke-width="1.6"></circle>' % (FR0, PAPER)
             + ''.join(pend))


# =====================================================================================================
# Twelve stories, one in each small circle. The big circle (the Earth) stops at each in turn for as long
# as the old long hand took to go round once (one "hour" of the clock), then glides on to the next.
#   1-4  the assimilation of the Sámi       5-8  the rich Norwegian girl and the Sámi boy: a forbidden love
#   9-12 their child, who fits into neither culture and feels like a stranger
# Each story is acted out over one slot; a frame of drum ornaments round the big circle falls away one by one
# as the slot runs out.
# =====================================================================================================
N_ST = 12
DWELL = 0.9          # share of a slot the Earth rests on a story; the rest is the glide to the next
DARK, MID = '#2E2C27', '#8F8A7F'

class Node:
    def render(self, mode, p=0.0):
        raise NotImplementedError

class Static(Node):
    def __init__(self, markup):
        self.m = markup
    def render(self, mode, p=0.0):
        return self.m

class Grp(Node):
    def __init__(self, transform, kids):
        self.t, self.kids = transform, kids
    def render(self, mode, p=0.0):
        return '<g transform="%s">%s</g>' % (self.t, ''.join(k.render(mode, p) for k in self.kids))

KEYS = ('tx', 'ty', 'rot', 'sx', 'sy', 'op')
DEFAULT = {'tx': 0, 'ty': 0, 'rot': 0, 'sx': 1, 'sy': 1, 'op': 1}
STORY_KF = {}

def full(frames):
    out, last = [], dict(DEFAULT)
    for pc, v in frames:
        cur = dict(last)
        cur.update(v)
        out.append((pc, cur))
        last = cur
    return out

def lerp_frames(frames, p):
    for (p0, v0), (p1, v1) in zip(frames, frames[1:]):
        if p0 <= p <= p1:
            t = 0 if p1 == p0 else (p - p0) / (p1 - p0)
            return {k: v0[k] + (v1[k] - v0[k]) * t for k in KEYS}
    return frames[-1][1]

def tf(v):
    return 'translate(%.2f %.2f) rotate(%.2f) scale(%.3f %.3f)' % (v['tx'], v['ty'], v['rot'], max(v['sx'], 0.001) if v['sx'] >= 0 else min(v['sx'], -0.001), max(v['sy'], 0.001))

class Actor(Node):
    """a part that moves through one slot (or, with dur='earthT', through the whole round)"""
    def __init__(self, name, frames, kids, dur='slotT'):
        self.name, self.frames, self.kids, self.dur = name, full(frames), kids, dur
        rows = []
        for pc, v in self.frames:
            rows.append('  %g%% { transform: translate(%.2fpx, %.2fpx) rotate(%.2fdeg) scale(%.3f, %.3f); opacity: %.3f; }'
                        % (pc, v['tx'], v['ty'], v['rot'], v['sx'] if abs(v['sx']) > 0.001 else 0.001, max(v['sy'], 0.001), v['op']))
        STORY_KF[name] = '@keyframes %s {\n%s\n}' % (name, '\n'.join(rows))
    def render(self, mode, p=0.0):
        inner = ''.join(k.render(mode, p) for k in self.kids)
        if mode == 'still':
            v = lerp_frames(self.frames, p)
            if v['op'] < 0.03:
                return ''
            return '<g transform="%s" opacity="%.2f">%s</g>' % (tf(v), v['op'], inner)
        v0 = self.frames[0][1]
        delay = ' {{halfNeg}}' if self.dur == 'slotT' else ''
        return ('<g class="anim" transform="%s" opacity="%.2f" style="transform-origin: 0 0; animation: %s {{%s}} linear%s infinite; animation-play-state: {{play}};">%s</g>'
                % (tf(v0), v0['op'], self.name, self.dur, delay, inner))

def bob(name, ranges):
    fr = [(0, {'ty': 0})]
    for a, b in ranges:
        fr.append((a, {'ty': 0}))
        k, q = 0, a + 0.8
        while q < b:
            fr.append((round(q, 2), {'ty': -2.2 if k % 2 == 0 else 0}))
            k += 1
            q += 0.8
        fr.append((b, {'ty': 0}))
    fr.append((100, {'ty': 0}))
    return fr

# ---- drawings (feet or base at y = 0) ----
def deer(k=1.0):
    return ''.join(ink(d) for d in reindeer(0, -24 * k, k))

def farm(angle):
    return '<g transform="translate(4 -49) rotate(%g)">%s</g>' % (angle, ln(0, 0, 0, 18))

def arm_actor(name, frames):
    return Grp('translate(4 -49)', [Actor(name, frames, [Static(ln(0, 0, 0, 18))])])

def priest_body():
    robe = 'M -5 -50 L -15 0 L 15 0 L 5 -50 Z'
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % (robe, DARK, INK)
            + ln(0, -55, 0, -50, 2.6) + ln(-4, -49, -11, -31) + head(0, -59, 6)
            + '<path d="M -3 -51.5 L 3 -51.5" stroke="%s" stroke-width="2.2"></path>' % PAPER
            + ln(-9, -66, 9, -66, 2.6) + '<path d="M -5 -66 L -4 -70 L 4 -70 L 5 -66 Z" fill="%s"></path>' % INK)

def raised_cross():
    return ln(4, -49, 14, -66) + ln(14, -82, 14, -62, 2.6) + ln(9, -76, 19, -76, 2.6)

def father_body():
    coat = 'M -6 -50 L -13 -18 L 13 -18 L 6 -50 Z'
    return (ln(-4, -18, -6, 0, 3.2) + ln(4, -18, 6, 0, 3.2)
            + '<path d="%s" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % (coat, DARK, INK)
            + ln(0, -55, 0, -50, 2.6) + ln(-4, -49, -11, -31) + head(0, -59, 6)
            + '<rect x="-5" y="-78" width="10" height="12" fill="%s"></rect>' % INK + ln(-9, -66, 9, -66, 2.8))

def child_sami():
    return '<g transform="scale(0.68)">' + boy_body() + farm(-25) + '</g>'

def child_norsk():
    return ('<g transform="scale(0.68)">' + ln(-4, -24, -6, 0, 3.2) + ln(4, -24, 6, 0, 3.2)
            + '<path d="M -5 -50 L -11 -24 L 11 -24 L 5 -50 Z" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % (DARK, INK)
            + ln(0, -55, 0, -50, 2.6) + ln(-4, -49, -11, -31) + farm(-25) + head(0, -59, 6)
            + '<path d="M -7 -63 Q 0 -73 7 -63 Z" fill="%s" stroke="%s" stroke-width="1.2"></path>' % (DARK, INK) + ln(-7, -63, 12, -63, 2.4) + '</g>')

def child_mix():
    # half gákti, half Norwegian jacket; half the four winds hat, half a cap
    return ('<g transform="scale(0.68)">' + ln(-4, -24, -6, 0, 3.2) + ln(4, -24, 6, 0, 3.2)
            + '<path d="M -5 -50 L -11 -24 L 0 -24 L 0 -50 Z" fill="%s"></path>' % MID
            + '<path d="M 0 -50 L 0 -24 L 11 -24 L 5 -50 Z" fill="%s"></path>' % DARK
            + '<path d="M -5 -50 L -11 -24 L 11 -24 L 5 -50 Z" fill="none" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % INK
            + ln(0, -55, 0, -50, 2.6) + ln(-4, -49, -11, -31) + farm(-25) + head(0, -59, 6)
            + '<path d="M -6 -64 L -11 -77 L -4 -67 L -3 -79 L 0 -67 L 0 -64 Z" fill="%s" stroke="%s" stroke-width="1.1" stroke-linejoin="round"></path>' % (MID, INK)
            + '<path d="M 0 -64 Q 4 -72 7 -63 L 0 -63 Z" fill="%s" stroke="%s" stroke-width="1.1"></path>' % (DARK, INK) + '</g>')

def drum():
    return ('<ellipse cx="0" cy="0" rx="11" ry="14" fill="%s" stroke="%s" stroke-width="1.6"></ellipse>' % (PAPER, INK)
            + ln(0, -13, 0, 13, 1.8) + ln(-10, 0, 10, 0, 1.8)
            + '<circle cx="0" cy="0" r="3.2" fill="none" stroke="%s" stroke-width="1.3"></circle>' % INK
            + ''.join('<circle cx="%g" cy="%g" r="1.1" fill="%s"></circle>' % (x, y, INK) for x, y in ((-5, -7), (5, -7), (-5, 7), (5, 7))))

FLAME = 'M 0 0 C -11 -3 -11 -16 -4 -24 C -3 -16 0 -14 2 -18 C 4 -24 2 -30 -1 -37 C 11 -28 14 -14 10 -6 C 8 -2 4 0 0 0 Z'
def flames():
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="1.6" stroke-linejoin="round"></path>' % (FLAME, PAPER, INK)
            + '<g transform="translate(1 -2) scale(0.5)"><path d="%s" fill="%s"></path></g>' % (FLAME, DARK))

def logs():
    return ln(-13, 2, 13, -3, 3) + ln(-13, -3, 13, 2, 3)

def school():
    s = (ln(-30, 0, -30, -30) + ln(30, 0, 30, -30) + ln(-34, 0, 34, 0) + ln(-34, -29, 34, -29) + ln(-34, -29, -22, -42) + ln(34, -29, 22, -42) + ln(-22, -42, 22, -42)
         + ln(-4, 0, -4, -12, 2.4, 2) + ln(4, 0, 4, -12, 2.4, 2) + ln(-4, -12, 4, -12, 2.4, 2) + ln(26, -42, 26, -66, 2.2))
    for row in (-25, -17):
        for wx in (-26, -18, 10, 18):
            s += '<rect x="%g" y="%g" width="5" height="5" fill="%s" stroke="%s" stroke-width="1"></rect>' % (wx, row, PAPER, INK)
    # the flag with its Nordic cross
    s += '<rect x="26" y="-66" width="14" height="9" fill="%s" stroke="%s" stroke-width="1"></rect>' % (MID, INK)
    s += '<path d="M 30.5 -66 V -57 M 26 -61.5 H 40" stroke="%s" stroke-width="2"></path>' % PAPER
    return s

def bell():
    return ('<path d="M -5 0 Q -5 -9 0 -9 Q 5 -9 5 0 Z" fill="%s" stroke="%s" stroke-width="1.3"></path>' % (DARK, INK)
            + ln(0, -9, 0, -14, 2) + '<circle cx="0" cy="1.5" r="1.4" fill="%s"></circle>' % INK)

def joik_waves():
    out = ''
    for k, (y0, amp) in enumerate([(-6, 3), (0, 4), (6, 3)]):
        pts = ' L '.join('%d %.1f' % (x, y0 + amp * math.sin(x / 5.0 + k)) for x in range(0, 61, 3))
        out += '<path d="M %s" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round"></path>' % (pts, INK)
    return out

def xmark():
    return ln(-15, -15, 15, 15, 5) + ln(15, -15, -15, 15, 5)

def komse():
    return ('<path d="M -17 0 Q -19 -9 -10 -10 L 12 -10 Q 19 -10 17 0 Z" fill="%s" stroke="%s" stroke-width="1.5"></path>' % (MID, INK)
            + '<path d="M -15 -10 Q -11 -24 -1 -10" fill="none" stroke="%s" stroke-width="1.6"></path>' % INK
            + head(-8, -12, 3.6) + ln(-12, -5, 12, -5, 1.4))

def star(r=4):
    return ln(-r, 0, r, 0, 1.6, 2) + ln(0, -r, 0, r, 1.6, 2)

def heart_shape(fill=None):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round"></path>' % (HEART, fill or DARK, INK)

def half_shape(d):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round"></path>' % (d, DARK, INK)

def place(x, y, markup, s=1.0, flip=False):
    return Static('<g transform="translate(%g %g) scale(%g %g)">%s</g>' % (x, y, -s if flip else s, s, markup))

def walker(sid, nm, body, frames, ranges, arm=None, flip=False, extra=None):
    """a figure that walks along the ground; frames move it (tx), ranges are when it walks"""
    kids = [Static(body)]
    if arm is not None:
        kids.append(arm_actor('s%d_%sArm' % (sid, nm), arm))
    if extra:
        kids += extra
    inner = Actor('s%d_%sBob' % (sid, nm), bob(None, ranges), [Grp('scale(%d 1)' % (-1 if flip else 1), kids)])
    return Grp('translate(0 %d)' % G, [Actor('s%d_%s' % (sid, nm), frames, [inner])])

# ---- the twelve stories ----
def story_1():   # the drum is taken and burned
    s = 1
    return [place(-76, 82, hut(), 0.55),
            Grp('translate(-46 %d)' % G, [Static(boy_body()), arm_actor('s1_arm', [(0, {'rot': -25}), (10, {'rot': -25}), (18, {'rot': -95}), (32, {'rot': -95}), (42, {'rot': -25}), (100, {'rot': -25})])]),
            Grp('translate(48 %d) scale(-1 1)' % G, [Static(priest_body() + raised_cross())]),
            place(8, 86, logs()),
            Grp('translate(8 84)', [Actor('s1_fire', [(0, {'sy': 0.8, 'sx': 0.9}), (8, {'sy': 1}), (16, {'sy': 0.85}), (24, {'sy': 1.05}), (32, {'sy': 0.9}), (40, {'sy': 1}),
                                                      (46, {'sy': 1.6, 'sx': 1.4}), (54, {'sy': 1.75, 'sx': 1.5}), (62, {'sy': 1.3, 'sx': 1.2}), (70, {'sy': 1.1, 'sx': 1}),
                                                      (78, {'sy': 0.95}), (86, {'sy': 1.05}), (100, {'sy': 0.8, 'sx': 0.9})], [Static(flames())])]),
            Actor('s1_drum', [(0, {'tx': -26, 'ty': 44}), (30, {'tx': -26, 'ty': 44}), (38, {'tx': -10, 'ty': 18, 'rot': 120}), (46, {'tx': 6, 'ty': 58, 'rot': 220, 'sx': 0.7, 'sy': 0.7}),
                              (52, {'op': 0, 'sx': 0.3, 'sy': 0.3, 'ty': 70}), (100, {'op': 0, 'tx': 6, 'ty': 70, 'rot': 220, 'sx': 0.3, 'sy': 0.3})], [Static(drum())])] + [
            Actor('s1_smoke%d' % k, [(0, {'tx': 8, 'ty': 48, 'op': 0}), (50 + 7 * k, {'tx': 8, 'ty': 48, 'op': 0}), (53 + 7 * k, {'op': 0.8}),
                                     (68 + 7 * k, {'tx': 14 - 6 * k, 'ty': -10, 'op': 0, 'sx': 2.2, 'sy': 2.2}), (100, {'tx': 14 - 6 * k, 'ty': -10, 'op': 0, 'sx': 2.2, 'sy': 2.2})],
                  [Static('<circle cx="0" cy="0" r="5" fill="none" stroke="%s" stroke-width="1.4"></circle>' % INK)]) for k in range(3)]

def story_2():   # the church comes, the goahti fades
    return [place(-84, G, deer(0.55)),
            Grp('translate(-48 82)', [Actor('s2_goahti', [(0, {}), (42, {}), (78, {'op': 0.25}), (100, {'op': 0.25})], [Static('<g transform="scale(0.7)">%s</g>' % hut())])]),
            Grp('translate(36 82)', [Actor('s2_church', [(0, {'sy': 0.01, 'op': 0}), (8, {'sy': 0.01, 'op': 1}), (40, {'sy': 1}), (100, {'sy': 1})], [Static('<g transform="scale(1.2)">%s</g>' % church())])]),
            Grp('translate(70 36)', [Static(ln(0, -20, 0, -14, 2)), Actor('s2_bell', [(0, {'op': 0}), (40, {'op': 0}), (44, {'op': 1}), (50, {'rot': 22}), (56, {'rot': -22}), (62, {'rot': 22}), (68, {'rot': -22}),
                                                                                      (74, {'rot': 18}), (80, {'rot': -10}), (86, {'rot': 0}), (100, {'rot': 0})], [Static(bell())])])] + [
            Actor('s2_ring%d' % k, [(0, {'tx': 70, 'ty': 30, 'op': 0}), (46 + 8 * k, {'tx': 70, 'ty': 30, 'op': 0, 'sx': 0.6, 'sy': 0.6}), (50 + 8 * k, {'op': 0.9}),
                                    (62 + 8 * k, {'op': 0, 'sx': 2, 'sy': 2}), (100, {'tx': 70, 'ty': 30, 'op': 0, 'sx': 2, 'sy': 2})],
                  [Static('<path d="M -10 -6 Q -14 0 -10 6 M 10 -6 Q 14 0 10 6" fill="none" stroke="%s" stroke-width="1.4"></path>' % INK)]) for k in range(3)]

def story_3():   # taken to the boarding school: the four winds hat is left behind
    return [place(-76, 82, hut(), 0.55), place(56, 82, school(), 0.85),
            walker(3, 'child', '', [(0, {'tx': -50}), (12, {'tx': -50}), (68, {'tx': 26}), (100, {'tx': 26})], [(12, 68)],
                   extra=[Actor('s3_sami', [(0, {}), (56, {}), (62, {'op': 0}), (100, {'op': 0})], [Static(child_sami())]),
                          Actor('s3_norsk', [(0, {'op': 0}), (56, {'op': 0}), (62, {'op': 1}), (100, {'op': 1})], [Static(child_norsk())])]),
            Actor('s3_hat', [(0, {'op': 0, 'tx': -6, 'ty': 86}), (40, {'op': 0, 'tx': -6, 'ty': 86}), (46, {'op': 0.9, 'tx': -6, 'ty': 86, 'rot': 70}), (100, {'op': 0.7, 'tx': -6, 'ty': 86, 'rot': 70})],
                  [Static('<g transform="scale(0.68)"><path d="M -6 0 L -11 -13 L -4 -3 L -3 -15 L 0 -3 L 3 -15 L 4 -3 L 11 -13 L 6 0 Z" fill="%s" stroke="%s" stroke-width="1.2" stroke-linejoin="round"></path></g>' % (MID, INK))])]

def story_4():   # the joik is forbidden
    return [Grp('translate(-50 %d)' % G, [Static(boy_body() + farm(-30))]),
            Grp('translate(-36 24)', [Actor('s4_waves', [(0, {'op': 0, 'sx': 0.2}), (8, {'op': 0, 'sx': 0.2}), (34, {'op': 1, 'sx': 1}), (52, {'op': 1, 'sx': 1}), (72, {'op': 0.12, 'sx': 1}), (100, {'op': 0.12, 'sx': 1})], [Static(joik_waves())])]),
            Grp('translate(52 %d) scale(-1 1)' % G, [Static(priest_body() + ln(4, -49, 17, -63))]),
            Grp('translate(-6 24)', [Actor('s4_x', [(0, {'op': 0, 'sx': 1.8, 'sy': 1.8}), (44, {'op': 0, 'sx': 1.8, 'sy': 1.8}), (50, {'op': 1, 'sx': 1, 'sy': 1}), (100, {'op': 1, 'sx': 1, 'sy': 1})], [Static(xmark())])])]

def story_5():   # they meet
    return [place(-72, 82, house(), 0.68), place(78, G, deer(0.55)),
            walker(5, 'lady', lady_body(), [(0, {'tx': -48}), (8, {'tx': -48}), (38, {'tx': -20}), (100, {'tx': -20})], [(8, 38)],
                   arm=[(0, {'rot': -25}), (40, {'rot': -25}), (48, {'rot': -100}), (100, {'rot': -100})]),
            walker(5, 'boy', boy_body(), [(0, {'tx': 46}), (8, {'tx': 46}), (38, {'tx': 20}), (100, {'tx': 20})], [(8, 38)],
                   arm=[(0, {'rot': -25}), (40, {'rot': -25}), (48, {'rot': -100}), (100, {'rot': -100})], flip=True),
            Grp('translate(0 -6)', [Actor('s5_heart', [(0, {'op': 0, 'sx': 0.01, 'sy': 0.01}), (50, {'op': 0, 'sx': 0.01, 'sy': 0.01}), (56, {'op': 1, 'sx': 0.42, 'sy': 0.42}),
                                                       (62, {'sx': 0.52, 'sy': 0.52}), (68, {'sx': 0.42, 'sy': 0.42}), (74, {'sx': 0.52, 'sy': 0.52}), (80, {'sx': 0.45, 'sy': 0.45}), (100, {'sx': 0.45, 'sy': 0.45})], [Static(heart_shape())])])]

def story_6():   # in love
    stars = [(-70, -50, 0), (-40, -64, 1), (44, -58, 2), (72, -40, 3)]
    return [place(-74, 82, house(), 0.62), place(76, 82, hut(), 0.55),
            Grp('translate(-14 %d)' % G, [Static(lady_body() + farm(-44))]),
            Grp('translate(14 %d) scale(-1 1)' % G, [Static(boy_body() + farm(-44))]),
            Grp('translate(0 -30)', [Actor('s6_heart', [(0, {'sx': 0.3, 'sy': 0.3, 'ty': 24}), (6, {'sx': 0.3, 'sy': 0.3, 'ty': 24}), (34, {'sx': 0.9, 'sy': 0.9, 'ty': 0}),
                                                        (42, {'sx': 0.82, 'sy': 0.82}), (50, {'sx': 0.95, 'sy': 0.95}), (58, {'sx': 0.82, 'sy': 0.82}), (66, {'sx': 0.95, 'sy': 0.95}),
                                                        (74, {'sx': 0.82, 'sy': 0.82}), (82, {'sx': 0.95, 'sy': 0.95}), (90, {'sx': 0.88, 'sy': 0.88}), (100, {'sx': 0.88, 'sy': 0.88})], [Static(heart_shape())])])] + [
            Grp('translate(%d %d)' % (x, y), [Actor('s6_star%d' % k, [(0, {'op': 0}), (20 + 9 * k, {'op': 0}), (26 + 9 * k, {'op': 1}), (40 + 9 * k, {'op': 0.35}), (54 + 9 * k, {'op': 1}), (100, {'op': 1})], [Static(star())])])
            for x, y, k in stars]

def story_7():   # forbidden: the father comes, a church rises between them, the heart breaks
    return [Grp('translate(0 82)', [Actor('s7_church', [(0, {'sy': 0.01, 'op': 0}), (30, {'sy': 0.01, 'op': 0}), (31, {'op': 1}), (50, {'sy': 1}), (100, {'sy': 1})], [Static(church())])]),
            walker(7, 'lady', lady_body(), [(0, {'tx': -16}), (30, {'tx': -16}), (50, {'tx': -52}), (100, {'tx': -52})], [],
                   arm=[(0, {'rot': -44}), (30, {'rot': -44}), (40, {'rot': -20}), (56, {'rot': -100}), (100, {'rot': -100})]),
            walker(7, 'boy', boy_body(), [(0, {'tx': 16}), (30, {'tx': 16}), (50, {'tx': 52}), (100, {'tx': 52})], [],
                   arm=[(0, {'rot': -44}), (30, {'rot': -44}), (40, {'rot': -20}), (56, {'rot': -100}), (100, {'rot': -100})], flip=True),
            walker(7, 'father', father_body() + farm(-110), [(0, {'tx': -110, 'op': 0}), (8, {'tx': -104, 'op': 0}), (12, {'op': 1}), (28, {'tx': -80}), (100, {'tx': -80})], [(10, 28)]),
            Grp('translate(0 -34)', [Actor('s7_heart', [(0, {'sx': 0.8, 'sy': 0.8}), (48, {'sx': 0.8, 'sy': 0.8}), (50, {'op': 0}), (100, {'op': 0})], [Static(heart_shape())])]),
            Actor('s7_halfL', [(0, {'op': 0, 'tx': 0, 'ty': -34, 'sx': 0.8, 'sy': 0.8}), (49, {'op': 0}), (50, {'op': 1, 'tx': -3, 'rot': -8}), (72, {'tx': -46, 'ty': -28, 'rot': -14, 'sx': 0.6, 'sy': 0.6}), (100, {'tx': -46, 'ty': -28, 'rot': -14, 'sx': 0.6, 'sy': 0.6})], [Static(half_shape(HALF_L))]),
            Actor('s7_halfR', [(0, {'op': 0, 'tx': 0, 'ty': -34, 'sx': 0.8, 'sy': 0.8}), (49, {'op': 0}), (50, {'op': 1, 'tx': 3, 'rot': 8}), (72, {'tx': 46, 'ty': -28, 'rot': 14, 'sx': 0.6, 'sy': 0.6}), (100, {'tx': 46, 'ty': -28, 'rot': 14, 'sx': 0.6, 'sy': 0.6})], [Static(half_shape(HALF_R))])]

def story_8():   # in secret, at night: the halves find each other along the thread
    return [Static('<path d="M 62 -54 A 12 12 0 1 0 72 -36 A 9 9 0 1 1 62 -54 Z" fill="%s" stroke="%s" stroke-width="1.4"></path>' % (PAPER, INK)),
            place(-60, -40, star(3.5)), place(-24, -62, star(3)), place(30, -66, star(3.5)),
            place(-76, 82, house(), 0.6), place(78, 82, hut(), 0.55),
            Grp('translate(-42 %d)' % G, [Static(lady_body() + farm(-110))]),
            Grp('translate(42 %d) scale(-1 1)' % G, [Static(boy_body() + farm(-110))]),
            Static('<path d="M -40 -22 Q 0 -80 40 -22" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="2 5" stroke-linecap="round"></path>' % INK),
            Actor('s8_halfL', [(0, {'tx': -42, 'ty': -24, 'sx': 0.55, 'sy': 0.55, 'rot': -10}), (18, {'tx': -42, 'ty': -24}), (64, {'tx': -3, 'ty': -46, 'rot': 0}), (66, {'op': 0}), (100, {'op': 0, 'tx': -3, 'ty': -46})], [Static(half_shape(HALF_L))]),
            Actor('s8_halfR', [(0, {'tx': 42, 'ty': -24, 'sx': 0.55, 'sy': 0.55, 'rot': 10}), (18, {'tx': 42, 'ty': -24}), (64, {'tx': 3, 'ty': -46, 'rot': 0}), (66, {'op': 0}), (100, {'op': 0, 'tx': 3, 'ty': -46})], [Static(half_shape(HALF_R))]),
            Grp('translate(0 -46)', [Actor('s8_heart', [(0, {'op': 0, 'sx': 0.55, 'sy': 0.55}), (64, {'op': 0, 'sx': 0.55, 'sy': 0.55}), (66, {'op': 1}), (72, {'sx': 0.72, 'sy': 0.72}),
                                                        (78, {'sx': 0.58, 'sy': 0.58}), (84, {'sx': 0.7, 'sy': 0.7}), (100, {'sx': 0.62, 'sy': 0.62})], [Static(heart_shape())])])]

def story_9():   # the child is born: the heart comes down into the komse
    return [Grp('translate(-32 %d)' % G, [Static(lady_body() + farm(-40))]),
            Grp('translate(32 %d) scale(-1 1)' % G, [Static(boy_body() + farm(-40))]),
            place(0, 86, komse()),
            Actor('s9_heart', [(0, {'tx': 0, 'ty': -50, 'sx': 0.7, 'sy': 0.7}), (8, {'tx': 0, 'ty': -50, 'sx': 0.7, 'sy': 0.7}), (44, {'ty': 62, 'sx': 0.22, 'sy': 0.22}), (54, {'op': 0}), (100, {'op': 0, 'ty': 62, 'sx': 0.22, 'sy': 0.22})], [Static(heart_shape())]),
            Grp('translate(-8 52)', [Actor('s9_star', [(0, {'op': 0}), (52, {'op': 0}), (58, {'op': 1, 'sx': 1.4, 'sy': 1.4}), (66, {'op': 0.5, 'sx': 1, 'sy': 1}), (74, {'op': 1, 'sx': 1.3, 'sy': 1.3}),
                                                       (82, {'op': 0.6, 'sx': 1, 'sy': 1}), (100, {'op': 1, 'sx': 1.2, 'sy': 1.2})], [Static(star(5))])])]

def story_10():  # between two worlds
    return [place(-76, 82, house(), 0.62), place(78, 82, hut(), 0.55),
            Actor('s10_roads', [(0, {}), (72, {}), (88, {'op': 0}), (100, {'op': 0})],
                  [Static('<path d="M -8 88 L -58 88 M 8 88 L 58 88" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="3 5"></path>' % INK)]),
            walker(10, 'child', child_mix(), [(0, {'tx': 0}), (8, {'tx': 0}), (26, {'tx': -30}), (34, {'tx': -30}), (56, {'tx': 30}), (64, {'tx': 30}), (80, {'tx': 0}), (100, {'tx': 0})],
                   [(8, 26), (34, 56), (64, 80)])]

def story_11():  # outside: both groups step away from the child
    left = Actor('s11_left', [(0, {}), (24, {}), (34, {'tx': -10, 'op': 0.4}), (100, {'tx': -10, 'op': 0.4})],
                 [place(x, G, child_norsk()) for x in (-84, -68, -52)])
    right = Actor('s11_right', [(0, {}), (54, {}), (64, {'tx': 10, 'op': 0.4}), (100, {'tx': 10, 'op': 0.4})],
                  [place(x, G, child_sami(), flip=True) for x in (52, 68, 84)])
    return [left, right,
            walker(11, 'child', child_mix(), [(0, {'tx': 0}), (8, {'tx': 0}), (24, {'tx': -30}), (30, {'tx': -30}), (40, {'tx': 0}), (54, {'tx': 30}), (60, {'tx': 30}),
                                              (70, {'tx': 0}), (78, {'tx': 0, 'sx': 0.85, 'sy': 0.85}), (100, {'tx': 0, 'sx': 0.85, 'sy': 0.85})],
                   [(8, 24), (30, 40), (40, 54), (60, 70)])]

def story_12():  # a stranger: both worlds fade, the halves drift away, the child stands alone
    return [Grp('translate(-74 82)', [Actor('s12_house', [(0, {}), (10, {}), (60, {'op': 0.12}), (100, {'op': 0.12})], [Static('<g transform="scale(0.62)">%s</g>' % house())])]),
            Grp('translate(76 82)', [Actor('s12_hut', [(0, {}), (10, {}), (60, {'op': 0.12}), (100, {'op': 0.12})], [Static('<g transform="scale(0.55)">%s</g>' % hut())])]),
            place(0, G, child_mix()),
            Actor('s12_halfL', [(0, {'tx': -4, 'ty': -6, 'sx': 0.5, 'sy': 0.5}), (14, {'tx': -4, 'ty': -6}), (70, {'tx': -62, 'ty': -40, 'rot': -30, 'op': 0.2}), (100, {'tx': -62, 'ty': -40, 'rot': -30, 'op': 0.2})], [Static(half_shape(HALF_L))]),
            Actor('s12_halfR', [(0, {'tx': 4, 'ty': -6, 'sx': 0.5, 'sy': 0.5}), (14, {'tx': 4, 'ty': -6}), (70, {'tx': 62, 'ty': -40, 'rot': 30, 'op': 0.2}), (100, {'tx': 62, 'ty': -40, 'rot': 30, 'op': 0.2})], [Static(half_shape(HALF_R))]),
            Grp('translate(0 58)', [Actor('s12_ring', [(0, {'op': 0, 'sx': 1.3, 'sy': 1.3}), (40, {'op': 0, 'sx': 1.3, 'sy': 1.3}), (70, {'op': 1, 'sx': 1, 'sy': 1}), (100, {'op': 1, 'sx': 1, 'sy': 1})],
                                                    [Static('<circle cx="0" cy="0" r="34" fill="none" stroke="%s" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"></circle>' % INK)])])]

STORIES = [story_1, story_2, story_3, story_4, story_5, story_6, story_7, story_8, story_9, story_10, story_11, story_12]
STILL_AT = [38, 72, 50, 60, 72, 62, 74, 58, 34, 30, 62, 78]
built = [f() for f in STORIES]

def story_markup(nodes, mode, p=0.0):
    return ''.join(n.render(mode, p) for n in nodes)

# =====================================================================================================
# The whole round is filled like a Sámi drum skin: lines divide it into worlds. The upper world above,
# the story acted out in the middle world, the land and the lower world below, and a band of small signs
# round the rim. Each story has its own small drum figures in the registers, telling the same thing.
# =====================================================================================================
DR_OUT, DR_IN = 133.5, 123.5         # the rim band
MAIN_K, MAIN_GY = 0.84, 44           # the acted story in the middle world and its ground line
MAIN_T = 'translate(0 %.2f) scale(%g)' % (MAIN_GY - MAIN_K * 87, MAIN_K)
L_UP, L_LOW = -90, 94                # the upper world line and the lower world line
DEEP_Y = 107                         # signs floating in the lower world

def chord(y, r=DR_IN):
    return math.sqrt(max(r * r - y * y, 0.0))

def dline(y, w):
    c = chord(y) - 1.5
    return ink(brush(bline(-c, y, c, y, max(4, int(c / 14)), 0.5), w, taper=False))

def _g(x, y, s, inner, flip=False):
    return '<g transform="translate(%.1f %.1f) scale(%.3f %.3f)">%s</g>' % (x, y, -s if flip else s, s, inner)

def stick(hat='', arms='out', robe=False, held=''):
    """a little drum figure, feet at 0, about 22 tall"""
    s = ''
    if robe:
        s += '<path d="M -1.8 -12.5 L -5.8 0 L 5.8 0 L 1.8 -12.5 Z" fill="%s"></path>' % INK
    else:
        s += ln(0, -12.5, 0, -6.2, 2.6, 2) + ln(0, -6.6, -3.8, 0, 2.3, 2) + ln(0, -6.6, 3.8, 0, 2.3, 2)
    if held == 'drum':     # the noaidi with his drum and hammer
        s += ln(0, -11, -5, -10, 2.1, 2) + '<ellipse cx="-7.2" cy="-10" rx="3" ry="4" fill="%s" stroke="%s" stroke-width="1.1"></ellipse>' % (PAPER, INK)
        s += ln(0, -11, 4.6, -15, 2.1, 2) + ln(4.6, -15, 6.6, -19.5, 1.8, 2)
    elif held == 'cross':  # the priest holding up the cross
        s += ln(0, -11, -4.5, -6.5, 2.1, 2) + ln(0, -11, 5, -15, 2.1, 2) + ln(5.4, -11, 5.4, -24, 2.2, 2) + ln(2.6, -20.5, 8.2, -20.5, 2.2, 2)
    elif arms == 'up':
        s += ln(0, -11, -5, -16.5, 2.1, 2) + ln(0, -11, 5, -16.5, 2.1, 2)
    elif arms == 'down':
        s += ln(0, -11, -4.4, -6, 2.1, 2) + ln(0, -11, 4.4, -6, 2.1, 2)
    else:
        s += ln(-6, -10.6, 6, -10.6, 2.1, 2)
    s += '<circle cx="0" cy="-15.4" r="2.5" fill="%s"></circle>' % INK
    if hat == 'sami':
        s += '<path d="M -2.4 -17.2 L -4.8 -22 L -1.2 -18.8 L 0 -23.4 L 1.2 -18.8 L 4.8 -22 L 2.4 -17.2 Z" fill="%s"></path>' % INK
    elif hat == 'norsk':
        s += '<rect x="-2.1" y="-22.6" width="4.2" height="4.6" fill="%s"></rect><path d="M -4.2 -17.8 H 4.2" stroke="%s" stroke-width="1.3"></path>' % (INK, INK)
    elif hat == 'lady':
        s += '<path d="M -4.8 -17.9 H 4.8 M 2 -20 L 5 -24" stroke="%s" stroke-width="1.2" stroke-linecap="round"></path><path d="M -2 -18 L -1.6 -20.8 L 2 -20.8 L 2.3 -18 Z" fill="%s"></path>' % (INK, INK)
    elif hat == 'cap':
        s += '<path d="M -2.8 -17 Q 0 -21 2.8 -17 Z M 0 -17.2 H 4.6" fill="%s" stroke="%s" stroke-width="1"></path>' % (INK, INK)
    elif hat == 'mix':     # half the four winds hat, half a cap
        s += '<path d="M -2.4 -17.2 L -4.8 -22 L -1.2 -18.8 L 0 -23.4 L 0 -17.2 Z" fill="%s"></path><path d="M 0 -17.2 Q 2.2 -20.6 2.9 -17.2 Z" fill="none" stroke="%s" stroke-width="1"></path>' % (INK, INK)
    elif hat == 'priest':
        s += '<rect x="-2.8" y="-19.6" width="5.6" height="2" fill="%s"></rect>' % INK
    return s

def star_sign():
    s = ''
    for a, r in ((0, 7), (90, 7), (45, 4.4), (135, 4.4)):
        c, d = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        s += ln(-c, -10 - d, c, -10 + d, 1.9, 2)
    return s

def sun_sign():
    # the drum sun: a rhomb with its rays
    s = '<path d="M 0 -17.5 L 7.5 -10 L 0 -2.5 L -7.5 -10 Z" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"></path>' % (PAPER, INK)
    s += '<path d="M 0 -13.2 L 3.2 -10 L 0 -6.8 L -3.2 -10 Z" fill="%s"></path>' % INK
    for a in (45, 135, 225, 315):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += ln(5.6 * c, -10 + 5.6 * d, 10 * c, -10 + 10 * d, 1.8, 2)
    return s

ITEM = {
    'deer':   lambda: _g(0, 0, 0.32, deer(1.0)),
    'deerR':  lambda: _g(0, 0, 0.32, deer(1.0), flip=True),
    'pine':   lambda: _g(0, 0, 0.37, ''.join(ink(d) for d in pine(0, -28))),
    'goahti': lambda: _g(0, 0, 0.36, hut()),
    'house':  lambda: _g(0, 0, 0.45, house()),
    'church': lambda: _g(0, 0, 0.36, church()),
    'school': lambda: _g(0, 0, 0.31, school()),
    'drum':   lambda: _g(0, -9.6, 0.68, drum()),
    'flame':  lambda: _g(0, 0, 0.52, flames()),
    'bell':   lambda: _g(0, 0, 1.3, bell()),
    'heart':  lambda: _g(0, -10.6, 0.42, heart_shape()),
    'halfL':  lambda: _g(0, -10.6, 0.42, half_shape(HALF_L)),
    'halfR':  lambda: _g(0, -10.6, 0.42, half_shape(HALF_R)),
    'x':      lambda: _g(0, -10, 0.52, xmark()),
    'komse':  lambda: _g(0, 0, 0.78, komse()),
    'star':   star_sign,
    'sun':    sun_sign,
    'moon':   lambda: '<path d="M -1 -18.4 A 8.4 8.4 0 1 0 6.4 -4.6 A 6.6 6.6 0 1 1 -1 -18.4 Z" fill="%s" stroke="%s" stroke-width="1.3" stroke-linejoin="round"></path>' % (DARK, INK),
    'cross':  lambda: ln(0, 0, 0, -20, 2.8, 2) + ln(-5.6, -14, 5.6, -14, 2.8, 2),
    'joik':   lambda: ''.join('<path d="M -10 %.1f q 2.5 -3.4 5 0 t 5 0 t 5 0 t 5 0" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round"></path>' % (y, INK) for y in (-15, -10, -5)),
    'book':   lambda: ('<path d="M 0 -4 L -9.5 -7 L -9.5 -17 L 0 -14 Z M 0 -4 L 9.5 -7 L 9.5 -17 L 0 -14 Z" fill="%s" stroke="%s" stroke-width="1.3" stroke-linejoin="round"></path>' % (PAPER, INK)
                         + '<path d="M -7.5 -13.4 L -2 -11.6 M -7.5 -10.4 L -2 -8.6 M 2 -11.6 L 7.5 -13.4 M 2 -8.6 L 7.5 -10.4" stroke="%s" stroke-width="0.9"></path>' % INK),
    'flag':   lambda: (ln(-4.5, 0, -4.5, -21, 2.4, 2) + '<rect x="-4.5" y="-21" width="13" height="8.4" fill="%s" stroke="%s" stroke-width="1"></rect>' % (MID, INK)
                       + '<path d="M -0.4 -21 V -12.6 M -4.5 -16.8 H 8.5" stroke="%s" stroke-width="1.8"></path>' % PAPER),
    'bird':   lambda: '<path d="M -7.5 -11.5 Q -3.8 -17 0 -11 Q 3.8 -17 7.5 -11.5" fill="none" stroke="%s" stroke-width="1.6" stroke-linecap="round"></path>' % INK,
    'fish':   lambda: ('<path d="M -8.5 -10 Q -1.5 -16 5 -10 Q -1.5 -4 -8.5 -10 Z M 4.4 -10 L 9.6 -14 L 9.2 -6 Z" fill="%s"></path>' % INK
                       + '<circle cx="-4.6" cy="-10.8" r="0.9" fill="%s"></circle>' % PAPER),
    'boat':   lambda: ('<path d="M -10.5 -6 L 10.5 -6 Q 7 -1 0 -1 Q -7 -1 -10.5 -6 Z" fill="%s"></path>' % INK + ln(0, -6, 0, -19, 1.9, 2)
                       + '<path d="M 1.2 -18 L 1.2 -8 L 8 -8 Z" fill="%s" stroke="%s" stroke-width="1.1" stroke-linejoin="round"></path>' % (PAPER, INK)),
    'man_s':  lambda: stick('sami', 'out'),
    'man_n':  lambda: stick('norsk', 'down'),
    'joiker': lambda: stick('sami', 'up') + ''.join('<path d="M %.1f -19 q 1.6 1.6 0 3.2" fill="none" stroke="%s" stroke-width="1.1" stroke-linecap="round"></path>' % (x, INK) for x in (4.2, 6.4)),
    'noaidi': lambda: stick('sami', held='drum'),
    'priest': lambda: stick('priest', robe=True, held='cross'),
    'lady':   lambda: stick('lady', 'down', robe=True),
    'child_s': lambda: _g(0, 0, 0.74, stick('sami', 'down')),
    'child_n': lambda: _g(0, 0, 0.74, stick('cap', 'down')),
    'child_m': lambda: _g(0, 0, 0.74, stick('mix', 'down')),
}
# how big each kind stands in the land row, so they read as one family of signs
LOW_K = {'deer': 1.1, 'deerR': 1.1, 'pine': 1.4, 'goahti': 1.2, 'house': 1.2, 'church': 1.25, 'school': 1.2, 'komse': 1.0, 'heart': 0.9}

def put(code, x, base, k):
    return _g(x, base, k, ITEM[code]())

def float_at(code, x, cy, k):
    return _g(x, cy + 10 * k, k, ITEM[code]())

UP_X, LOW_X, DEEP_X = (-44, -22, 0, 22, 44), (-64, -38, -13, 13, 38, 64), (-36, -12, 12, 36)
FILL = [
    # 1-4: the assimilation. The land row is slowly taken over, from the right, one story at a time.
    dict(up=['cross', 'flame', 'drum', 'flame', 'cross'], low=['deer', 'pine', 'noaidi', 'goahti', 'pine', 'deerR'], deep=['fish', 'boat', 'boat', 'fish'], sky=('sun', 'cross')),
    dict(up=['cross', 'bell', 'cross', 'bell', 'cross'], low=['deer', 'pine', 'goahti', 'church', 'pine', 'house'], deep=['fish', 'boat', 'cross', 'fish'], sky=('sun', 'cross')),
    dict(up=['book', 'cross', 'flag', 'cross', 'book'], low=['goahti', 'child_s', 'child_s', 'child_n', 'child_n', 'school'], deep=['fish', 'book', 'book', 'fish'], sky=('sun', 'flag')),
    dict(up=['joik', 'x', 'cross', 'x', 'joik'], low=['deer', 'joiker', 'pine', 'priest', 'church', 'house'], deep=['fish', 'x', 'x', 'fish'], sky=('sun', 'cross')),
    # 5-8: the forbidden love. Her world on the left, his on the right.
    dict(up=['star', 'bird', 'heart', 'bird', 'star'], low=['house', 'pine', 'lady', 'man_s', 'deer', 'goahti'], deep=['bird', 'heart', 'heart', 'bird'], sky=('sun', 'moon')),
    dict(up=['star', 'heart', 'sun', 'heart', 'star'], low=['house', 'pine', 'deerR', 'deer', 'pine', 'goahti'], deep=['heart', 'bird', 'bird', 'heart'], sky=('star', 'moon')),
    dict(up=['cross', 'halfL', 'x', 'halfR', 'cross'], low=['house', 'man_n', 'church', 'priest', 'pine', 'goahti'], deep=['halfL', 'cross', 'cross', 'halfR'], sky=('cross', 'moon')),
    dict(up=['star', 'moon', 'star', 'moon', 'star'], low=['house', 'pine', 'lady', 'man_s', 'pine', 'goahti'], deep=['star', 'halfL', 'halfR', 'star'], sky=('moon', 'star')),
    # 9-12: their child, between the two worlds and outside both.
    dict(up=['star', 'sun', 'komse', 'sun', 'star'], low=['house', 'lady', 'komse', 'man_s', 'pine', 'goahti'], deep=['fish', 'star', 'star', 'fish'], sky=('sun', 'moon')),
    dict(up=['house', 'star', 'child_m', 'star', 'goahti'], low=['house', 'child_n', 'child_n', 'child_s', 'child_s', 'goahti'], deep=['halfL', 'fish', 'fish', 'halfR'], sky=('sun', 'moon')),
    dict(up=['x', 'halfL', 'child_m', 'halfR', 'x'], low=['child_n', 'child_n', 'child_n', 'child_s', 'child_s', 'child_s'], deep=['x', 'fish', 'fish', 'x'], sky=('sun', 'moon')),
    dict(up=['halfL', 'star', 'x', 'star', 'halfR'], low=['house', 'pine', 'pine', 'pine', 'pine', 'goahti'], deep=['bird', 'fish', 'fish', 'bird'], sky=('moon', 'star')),
]

# small signs in the open sky of the middle world, kept clear of what each story acts out up there
MID_X = ((-64, -70), (-30, -77), (30, -77), (64, -70))
MID_SIGNS = [['bird', 'star', 'star', 'bird'], ['star', 'bird', 'bird', 'star'], ['bird', 'star', 'star', 'bird'], ['star', 'bird', 'bird', 'star'],
             ['star', 'bird', 'bird', 'star'], [None] * 4, ['star', None, None, 'star'], [None] * 4,
             ['bird', 'star', 'star', 'bird'], ['bird', 'star', 'star', 'bird'], ['star', 'bird', 'bird', 'star'], [None, 'star', 'star', None]]

def fill_markup(i):
    f = FILL[i]
    s = ''.join(put(c, x, L_UP - 1.5, 0.68) for c, x in zip(f['up'], UP_X))
    s += ''.join(put(c, x, L_LOW - 1.5, LOW_K.get(c, 1.28)) for c, x in zip(f['low'], LOW_X))
    s += ''.join(float_at(c, x, DEEP_Y, 0.62) for c, x in zip(f['deep'], DEEP_X))
    s += float_at(f['sky'][0], -98, -46, 0.8) + float_at(f['sky'][1], 98, -46, 0.8)
    s += ''.join(float_at(c, x, y, 0.7) for c, (x, y) in zip(MID_SIGNS[i], MID_X) if c)
    s += put('pine', -104, MAIN_GY - 1, 1.65) + put('pine', 104, MAIN_GY - 1, 1.65)
    return '<g opacity="0.9">' + s + '</g>'

def full_story(i, mode, p=0.0):
    return fill_markup(i) + '<g transform="%s">%s</g>' % (MAIN_T, story_markup(built[i], mode, p))

# the drum skin that stays: the rim band with its signs, and the lines between the worlds
RIM_KINDS = ['rhomb', 'tri', 'ticks', 'tri']
def rim_glyph(kind):
    if kind == 'rhomb':
        return '<path d="M 0 -3.8 L 2.8 0 L 0 3.8 L -2.8 0 Z" fill="%s"></path>' % INK
    if kind == 'tri':      # a little goahti pointing out from the rim
        return '<path d="M -3.4 3 L 0 -3.6 L 3.4 3 Z" fill="none" stroke="%s" stroke-width="1.1" stroke-linejoin="round"></path>' % INK
    return ln(-1.8, -3.4, -1.8, 3.4, 2, 2) + ln(1.8, -3.4, 1.8, 3.4, 2, 2)
N_RIM = 36
rim_signs = ''.join('<g transform="rotate(%.1f) translate(0 -%.1f)">%s</g>' % (k * 360.0 / N_RIM + 5, (DR_IN + DR_OUT) / 2, rim_glyph(RIM_KINDS[k % len(RIM_KINDS)]))
                    for k in range(N_RIM))
drum_skin = ('<g opacity="0.92">' + ink(bring(DR_OUT, 1.7, wob=0.35)) + ink(bring(DR_IN, 1.2, wob=0.35)) + rim_signs
             + dline(L_UP, 2.2) + dline(MAIN_GY, 3.0) + dline(L_LOW, 2.2) + '</g>')

# which story the big circle shows: each visible while the Earth rests on its small circle, fading across the glide
SLOT = 100.0 / N_ST
vis_tracks = []
vis_frames = []
for i in range(N_ST):
    lo, hi = (i - 0.5) * SLOT, (i + 0.5) * SLOT
    f = 0.03 * SLOT
    if i == 0:
        fr = [(0, {'op': 1}), (hi - f, {'op': 1}), (hi + f, {'op': 0}), (100 - 0.5 * SLOT - f, {'op': 0}), (100 - 0.5 * SLOT + f, {'op': 1}), (100, {'op': 1})]
    else:
        fr = [(0, {'op': 0}), (lo - f, {'op': 0}), (lo + f, {'op': 1}), (hi - f, {'op': 1}), (hi + f, {'op': 0}), (100, {'op': 0})]
    vis_tracks.append(Actor('storyVis%d' % i, fr, [Static(full_story(i, 'anim'))], dur='earthT'))
    vis_frames.append(fr)
story = ''.join(v.render('anim') for v in vis_tracks)
earth_story = drum_skin + story

# each story has the colour of its mood, like hand-tinted paper: warm when there is hope and love,
# red for fire and heartbreak, blue when it is sad, violet for the secret night, grey when it is cold and empty
MOOD = [
    '#E8A98C',   # 1 the drum is burned: fire and loss
    '#C4BFD3',   # 2 the church comes: cold and afraid
    '#A9C0DE',   # 3 the boarding school: sad, a child taken away
    '#93A9D0',   # 4 the joik is forbidden: silenced, grief
    '#F0D88E',   # 5 they meet: warm, curious, hopeful
    '#EDB3BF',   # 6 in love: joy
    '#DE8F8B',   # 7 forbidden: anger and a broken heart
    '#B9A9DC',   # 8 in secret at night: longing
    '#B7D7A2',   # 9 the child is born: new life
    '#9FCBC4',   # 10 between two worlds: unsure
    '#A3B6D8',   # 11 outside both groups: lonely
    '#BFC4CA',   # 12 a stranger: cold and empty
]
# the big circle takes on the colour of the story it shows, fading with it from one story to the next
earth_tint = ''.join(Actor('storyVis%d' % i, vis_frames[i], [Static('<circle cx="0" cy="0" r="%d" fill="%s"></circle>' % (FR0, MOOD[i]))], dur='earthT').render('anim')
                     for i in range(N_ST))
earth = earth + earth_tint

# the northern lights that pour out of the Earth take the colour of the story being told: the lights are drawn
# once, in white, as a mask, and twelve coloured glows (one per story, fading with the story) shine through it
import colorsys
def aurora_tones(hexcol):
    """a family of tones around the story's colour, for northern lights with depth: pale and light near the Earth,
    the true colour, a deeper one shifted one way round the colour wheel and a brighter accent shifted the other"""
    r, g, b = (int(hexcol[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    def tone(dh, L, S):
        rr, gg, bb = colorsys.hls_to_rgb((h + dh / 360.0) % 1.0, L, max(0.0, min(1.0, S)))
        return '#%02X%02X%02X' % (round(rr * 255), round(gg * 255), round(bb * 255))
    S = s * 1.5 + 0.3
    return {'pale': tone(-6, 0.86, S), 'light': tone(-3, 0.74, S), 'mid': tone(0, 0.58, S + 0.08),
            'deep': tone(-15, 0.42, S + 0.1), 'dark': tone(-22, 0.3, S), 'accent': tone(14, 0.64, S + 0.1)}
lights_white = aurora_ring + ripples
for col in ('#3EE6C8', '#2BB3D9', '#7A5CFA', '#8FF3E4'):
    lights_white = lights_white.replace('stroke="%s"' % col, 'stroke="#FFFFFF"')
lights_white = lights_white.replace('url(#orbitAuroraGlow)', 'url(#orbitAuroraGlowMask)')
tints = ('<radialGradient id="orbitAuroraGlowMask" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="196">'
         '<stop offset="0.66" stop-color="#FFFFFF" stop-opacity="0.6"></stop><stop offset="0.76" stop-color="#FFFFFF" stop-opacity="0.38"></stop>'
         '<stop offset="0.88" stop-color="#FFFFFF" stop-opacity="0.2"></stop><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"></stop></radialGradient>')
def blob_grad(gid, col, op):
    return ('<radialGradient id="%s"><stop offset="0" stop-color="%s" stop-opacity="%g"></stop>'
            '<stop offset="0.55" stop-color="%s" stop-opacity="%g"></stop><stop offset="1" stop-color="%s" stop-opacity="0"></stop></radialGradient>'
            % (gid, col, op, col, op * 0.5, col))
# where the drifting patches of other tones sit round the Earth: (tone, x, y, radius, strength)
BLOBS_A = (('accent', 170, -40, 150, 0.85), ('dark', -150, 120, 170, 0.8), ('pale', -40, -175, 120, 0.75))
BLOBS_B = (('deep', 120, 160, 160, 0.8), ('light', -175, -60, 140, 0.7))
tint_layers = ''
for i in range(N_ST):
    t = aurora_tones(MOOD[i])
    # the base: pale close to the Earth, through the light and true colour, to a deeper tone at the outer edge
    tints += ('<radialGradient id="orbitAuroraTint%d" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="330">'
              '<stop offset="0.4" stop-color="%s"></stop><stop offset="0.5" stop-color="%s"></stop>'
              '<stop offset="0.66" stop-color="%s"></stop><stop offset="0.86" stop-color="%s"></stop><stop offset="1" stop-color="%s"></stop></radialGradient>'
              % (i, t['pale'], t['light'], t['mid'], t['deep'], t['dark']))
    layer = '<circle cx="0" cy="0" r="360" fill="url(#orbitAuroraTint%d)"></circle>' % i
    for name, blobs, secs, rev in (('A', BLOBS_A, 38, ''), ('B', BLOBS_B, 53, ' reverse')):
        layer += ('<g class="anim" style="transform-origin: 0 0; animation: spin %ds linear infinite%s; animation-play-state: {{play}};">' % (secs, rev))
        for j, (tn, x, y, r, op) in enumerate(blobs):
            gid = 'orbitAuroraBlob%d%s%d' % (i, name, j)
            tints += blob_grad(gid, t[tn], op)
            layer += '<circle cx="%d" cy="%d" r="%d" fill="url(#%s)"></circle>' % (x, y, r, gid)
        layer += '</g>'
    tint_layers += Actor('storyVis%d' % i, vis_frames[i], [Static(layer)], dur='earthT').render('anim')
story_lights = ('<g style="opacity: {{auroraOn}}; transition: opacity 0.7s ease;"><defs>' + tints + '</defs>'
                + '<mask id="orbitAuroraMask" maskUnits="userSpaceOnUse" x="-420" y="-420" width="840" height="840">' + lights_white + '</mask>'
                + '<g mask="url(#orbitAuroraMask)">' + tint_layers + '</g></g>')
assert drag_lights in earth
earth = earth.replace(drag_lights, story_lights)

# the small circles: each holds a still from its own story, as a small drum
THUMB_DRUM_K = (THUMB_R - 2.5) / 136.0
thumbs = '<clipPath id="orbitThumbClip"><circle cx="0" cy="0" r="%d"></circle></clipPath>' % (THUMB_R - 3)
for i in range(N_ST):
    ang = i * 30
    # the inner group grows a little when the pointer is over it (see .orbit-thumb in the style)
    thumbs += ('<g transform="rotate(%d) translate(0 -%d) rotate(%d)" data-story="%d" role="button" aria-label="Wind the time back to story %d" style="cursor: pointer;" onClick="{{pickStory}}"><g class="orbit-thumb">' % (ang, RS, -ang, i, i + 1)
               + '<circle cx="0" cy="0" r="%d" fill="%s" stroke="%s" stroke-width="1.6"></circle>' % (THUMB_R, MOOD[i], PAPER)
               + '<g clip-path="url(#orbitThumbClip)"><g transform="scale(%g)">%s%s</g></g></g></g>'
               % (THUMB_DRUM_K, drum_skin, full_story(i, 'still', STILL_AT[i])))

# the countdown: drum ornaments laid along the Moon's own path, appearing one by one behind it while a story lasts
FRAME_R = MOR        # on the Moon's orbit, so the Moon strings them as it goes round
N_TICK = 30
tick_nodes = []
for k in range(N_TICK):
    a = math.radians(k * 360.0 / N_TICK)
    x, y = FRAME_R * math.sin(a), -FRAME_R * math.cos(a)
    # The Moon goes round once in each story, starting at the bottom. The signs only ever appear behind it:
    # each one shows up once the Moon (and its rays) have passed, so a trail of signs follows the Moon.
    # The oldest signs fade away one by one at the back of the trail, which grows through the first part of
    # the story and then shortens, so the last sign is gone just as the story ends and the next one counts afresh.
    f = ((k * 360.0 / N_TICK - 180) % 360) / 360.0
    laid = 100.0 * f + 3.0
    gone = laid + 0.6 * (100.0 - laid)
    if laid + 0.6 >= 99.6:
        fr = [(0, {'op': 0}), (100, {'op': 0})]          # the Moon reaches this one only as the story ends
    else:
        fr = [(0, {'op': 0}), (laid - 0.6, {'op': 0, 'sx': 0.4, 'sy': 0.4, 'ty': -4}),
              (laid + 0.5, {'op': 1, 'sx': 1, 'sy': 1, 'ty': 0}), (max(gone - 0.5, laid + 0.6), {'op': 1, 'sx': 1, 'sy': 1, 'ty': 0}),
              (min(gone + 0.6, 99.9), {'op': 0, 'sx': 0.6, 'sy': 0.6, 'ty': 3}), (100, {'op': 0})]
    tick_nodes.append(Grp('translate(%.1f %.1f)' % (x, y), [Actor('tick%d' % k, fr, [Static(ornament(chain[k % len(chain)]))])]))
countdown = ''.join(t.render('anim') for t in tick_nodes)
earth_ink = ('<circle cx="0" cy="0" r="%d" fill="none" stroke="%s" stroke-opacity="0.85" stroke-width="1.6"></circle>' % (FR0, PAPER) + countdown)

# the Earth's round: steady and slow, one small circle per story (and the same turned back, for the upright parts)
def orbit_steady(name, sign):
    return '@keyframes %s {\n  from { transform: rotate(0deg); }\n  to { transform: rotate(%ddeg); }\n}' % (name, sign * 360)
orbit_css = orbit_steady('orbitTurn', 1) + '\n\n' + orbit_steady('orbitBack', -1)
scene_css = '\n\n'.join(STORY_KF.values()).replace('%%', '%')

# day and night, drawn INSIDE the sun's own rotating group so the lit half can never drift away from the sun.
# Night is engraved: lines parallel to the day/night edge, heavier the deeper into the night, cross-hatched at the far side.
night_lines = []
y = 58.0
while y <= FR0:
    t = (y - 58.0) / (FR0 - 58.0)
    w = 0.25 + 2.0 * t ** 0.9
    night_lines.append('<path d="M -140 %.1f H 140" stroke="%s" stroke-width="%.2f"></path>' % (y, INK, w))
    y += 3.3
cross = []
for i in range(-30, 31):
    x0 = i * 4.2
    cross.append('M %.1f 60 L %.1f 150' % (x0, x0 + 52))
earth_shade = '<circle cx="0" cy="0" r="%d" fill="url(#orbitShade)"></circle>' % FR0
earth_light = ('<circle cx="0" cy="0" r="%d" fill="url(#orbitDay)"></circle>' % FR0
               + '<g clip-path="url(#orbitEarthClip)" fill="none" stroke-linecap="round" opacity="0.85">' + ''.join(night_lines)
               + '<path d="%s" stroke="%s" stroke-width="0.8" stroke-opacity="0.75" clip-path="url(#orbitNightDeep)"></path></g>' % (' '.join(cross), INK))

# ---- the Moon: a real moon's face, engraved, inside the Sámi drum moon's ring and rays ----
MD = 32
moon_rays = []
for kk in range(8):
    a = math.radians(kk * 45 + 22.5)
    moon_rays.append(stroke(43 * math.cos(a), 43 * math.sin(a), 56 * math.cos(a), 56 * math.sin(a), 3.6, steps=3, wob=0.3))

def blob_pts(cx_, cy_, rx, ry, rot=0.0, n=28):
    ph = [rnd.random() * 6.28 for _ in range(3)]
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1 + 0.16 * math.sin(2 * t + ph[0]) + 0.1 * math.sin(3 * t + ph[1]) + 0.06 * math.sin(5 * t + ph[2])
        x, y = rx * k * math.cos(t), ry * k * math.sin(t)
        pts.append((cx_ + x * math.cos(rot) - y * math.sin(rot), cy_ + x * math.sin(rot) + y * math.cos(rot)))
    return pts

def inside(pts, x, y):
    c = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c

seas = [blob_pts(*b) for b in [(-9, -7, 12, 8, 0.4), (11, 9, 9, 7, -0.3), (-13, 15, 6, 4.5, 0.2), (14, -14, 5, 4, 0.6)]]
maria = ''.join('<path d="M %s Z" fill="#D3CCBF"></path>' % ' L '.join(fnum(x) + ' ' + fnum(y) for x, y in s) for s in seas)
dots = []
while len(dots) < 150:
    x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
    if any(inside(s, x, y) for s in seas):
        dots.append('<circle cx="%.1f" cy="%.1f" r="0.55"></circle>' % (x, y))
craters = ''
for x, y, r in [(-4, -21, 3.2), (19, 3, 3.6), (-21, 2, 2.6), (3, 21, 2.8), (6, -6, 2), (-12, -16, 1.6), (23, -9, 1.5), (-6, 9, 1.8)]:
    craters += '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="0.8"></circle>' % (x, y, r, INK)
    craters += '<path d="M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f" fill="none" stroke="%s" stroke-width="0.9" stroke-opacity="0.75"></path>' % (
        x - r * 0.7, y + r * 0.1, r * 0.7, r * 0.7, x + r * 0.1, y - r * 0.7, INK)
moon_night = []
x = -MD + 1.0
while x <= MD:
    moon_night.append('<path d="M %.1f -34 V 34" stroke="%s" stroke-width="1"></path>' % (x, INK))
    x += 2.3

# phase tracks over one synodic month (the moon catching the sun's direction again): full, waning, new, waxing, full.
# Seen in a frame where the sun is to the right: the left half is dark, an ellipse of width |cos e| widens the dark
# into a crescent (dark ellipse) or narrows it into a gibbous moon (an ellipse cut out of the dark)
def phase_track(name, sign):
    rows = []
    for i in range(41):
        u = i / 40.0
        k = max(0.0, sign * math.cos(2 * math.pi * u))
        rows.append('  %g%% { transform: scale(%.3f, 1); }' % (u * 100, max(k, 0.001)))
    return '@keyframes %s {\n%s\n}' % (name, '\n'.join(rows))
# lit fully when it passes between the Earth and the sun, dark when it slips behind the Earth into its shadow;
# in between, the lit side faces the sun
phase_css = phase_track('moonPhaseD', 1) + '\n\n' + phase_track('moonPhaseL', -1)
moon = ('<clipPath id="orbitMoonClip"><circle cx="0" cy="0" r="%d"></circle></clipPath>' % MD
        + '<circle cx="0" cy="0" r="%d" fill="url(#orbitMoonFace)"></circle>' % MD
        + '<g clip-path="url(#orbitMoonClip)">' + maria + '<g fill="%s" fill-opacity="0.55">' % INK + ''.join(dots) + '</g>' + craters + '</g>'
        # night side, engraved, with a soft edge like a real moon; it faces away from the sun in the middle
        + '<g class="anim" style="transform-origin: 0 0; animation: orbitTurn {{earthT}} linear infinite; animation-play-state: {{play}};"><g class="anim" style="transform-origin: 0 0; animation: moonOrbit {{monthT}} linear infinite reverse; animation-play-state: {{play}};"><g class="anim" style="transform-origin: 0 0; animation: moonAim {{synT}} linear infinite; animation-play-state: {{play}};"><g transform="rotate(90)">'
        + '<g mask="url(#orbitMoonPhase)"><circle cx="0" cy="0" r="%d" fill="#141A2E" fill-opacity="0.55"></circle>' % MD
        + '<g clip-path="url(#orbitMoonClip)" fill="none" opacity="0.75">' + ''.join(moon_night) + '</g></g></g></g></g></g>'
        # the Sámi drum moon: a ring and eight short rays
        + ink(bring(MD + 2, 3.6, wob=0.6)) + ''.join('<path d="%s" fill="%s"></path>' % (d, PAPER) for d in moon_rays))

# ---- the sun: Beaivi, hand-coloured yellow with engraved hatching, and a burst of fine engraved rays ----
sun_hatch = ' '.join('M %d -130 L %d 130' % (x, x + 75) for x in range(-240, 200, 4))
sun_drawing = ('<path d="%s" fill="#FBF8F1" fill-rule="evenodd"></path>' % sun_d
               + '<path d="%s" fill="none" stroke="%s" stroke-opacity="0.32" stroke-width="0.7" clip-path="url(#orbitSunClip)"></path>' % (sun_hatch, INK)
               + '<path d="%s" fill="none" fill-rule="evenodd" stroke="%s" stroke-width="1.3" stroke-linejoin="round"></path>' % (sun_d, INK))
sun = ('<clipPath id="orbitSunClip"><path d="%s" clip-rule="evenodd"></path></clipPath>' % sun_d
       # everything but the long ray, and the long ray on its own (it points along -x, from the ring's edge)
       + '<clipPath id="orbitSunBody"><path d="M -220 -220 H 220 V 220 H -220 Z M -220 -22 H -84 V 22 H -220 Z" clip-rule="evenodd"></path></clipPath>'
       + '<clipPath id="orbitSunRay"><rect x="-220" y="-22" width="136" height="44"></rect></clipPath>'
       + '<g class="anim" style="transform-origin: 0 0; animation: sunBreath 2.4s ease-in-out infinite; animation-play-state: {{play}};"><g clip-path="url(#orbitSunBody)">' + sun_drawing + '</g></g>'
       + '<g transform="translate(-80 0)"><g class="anim" style="transform-origin: 0 0; animation: rayReach 2.4s ease-in-out infinite; animation-play-state: {{play}};">'
       + '<g transform="translate(80 0)"><g clip-path="url(#orbitSunRay)">' + sun_drawing + '</g></g></g></g>')

burst = []
for i in range(96):
    a = math.radians(i * 3.75)
    r0 = 116
    r1 = 146 + (32 if i % 2 == 0 else 12) + rnd.uniform(-5, 5)
    burst.append('M %.1f %.1f L %.1f %.1f' % (r0 * math.cos(a), r0 * math.sin(a), r1 * math.cos(a), r1 * math.sin(a)))
sun_light = ('<circle cx="0" cy="0" r="215" fill="url(#orbitSunHalo)"></circle>'
             + '<g class="anim" style="transform-origin: 0 0; animation: burstPulse 2.4s ease-in-out infinite; animation-play-state: {{play}};">'
             + '<path d="%s" fill="none" stroke="%s" stroke-opacity="0.55" stroke-width="0.8" stroke-linecap="round"></path></g>' % (' '.join(burst), PAPER))


# ---- the eye's threads: vessels branching out from behind the sun, in northern-light colours.
# They are masked so they only show where the sun is NOT shining: never close to the sun,
# and never in the wedge of sky its long ray points into; the wedge turns with the sun.
vr = random.Random(31)
EYE_R = 600

def vessel(x, y, ang, length, w0, depth, out_list, target=None):
    pts = [(x, y)]
    curv = vr.uniform(-0.004, 0.004)
    step = 10.0
    n = int(length / step)
    next_branch = vr.uniform(60, 110)
    walked = 0.0
    for i in range(n):
        curv += vr.uniform(-0.0012, 0.0012)
        curv = max(-0.007, min(0.007, curv))
        if target is not None:
            diff = math.atan2(math.sin(target - ang), math.cos(target - ang))
            ang += max(-0.035, min(0.035, diff * 0.05))
        ang += curv * step + vr.uniform(-0.03, 0.03)
        x += step * math.cos(ang)
        y += step * math.sin(ang)
        pts.append((x, y))
        walked += step
        if depth > 0 and walked > next_branch and i < n - 4:
            side = vr.choice((-1, 1))
            wt = w0 * (1 - 0.7 * walked / length)
            vessel(x, y, ang + side * vr.uniform(0.4, 0.75), (length - walked) * vr.uniform(0.5, 0.8),
                   max(1.2, wt * 0.68), depth - 1, out_list)
            next_branch = walked + vr.uniform(70, 130)
    left, right = [], []
    m = len(pts)
    for i, (px, py) in enumerate(pts):
        a = pts[min(i + 1, m - 1)]
        b = pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        t = i / (m - 1)
        ww = max(0.6, w0 * (1 - 0.82 * t)) * (0.92 + 0.12 * math.sin(i * 0.7))
        left.append((px + nx * ww / 2, py + ny * ww / 2))
        right.append((px - nx * ww / 2, py - ny * ww / 2))
    out_list.append('M ' + ' L '.join('%.0f %.0f' % q for q in left + right[::-1]) + ' Z')

vein_paths = []
for base, length, w0 in [(-38, 560, 8.5), (-142, 560, 8.5), (36, 540, 8), (144, 540, 8),
                         (-90, 380, 4.5), (90, 360, 4.5), (2, 420, 5), (178, 420, 5), (-64, 320, 3.6), (118, 320, 3.6)]:
    a = math.radians(base + vr.uniform(-6, 6))
    vessel(110 * math.cos(a), 110 * math.sin(a), a, length, w0, 3, vein_paths,
           target=(0.0 if math.cos(a) > 0.2 else (math.pi if math.cos(a) < -0.2 else None)))
vein_d = ' '.join(vein_paths)

def wedge(half_deg, r=760):
    pts = ['0 0']
    for k in range(-8, 9):
        a = math.radians(-90 + half_deg * k / 8.0)
        pts.append('%.0f %.0f' % (r * math.cos(a), r * math.sin(a)))
    return 'M ' + ' L '.join(pts) + ' Z'

shine_wedges = ''.join('<path d="%s" fill="#000" fill-opacity="0.24"></path>' % wedge(h) for h in (30, 40, 50, 60, 70))
veins = ('<g mask="url(#orbitShine)"><g clip-path="url(#orbitEyeClip)">'
         '<path d="%s" fill="none" stroke="url(#orbitAurora)" stroke-width="7" stroke-opacity="0.34" stroke-linejoin="round"></path>'
         '<path d="%s" fill="url(#orbitAurora)"></path></g></g>' % (vein_d, vein_d))

# the moon's dark half always faces away from the sun: in the moon hand's frame the sun sits at
# angle phi = 360 * (t / syn), so the shadow turns by atan2 of the moon->sun vector
turn, prev = [], None
for i in range(101):
    phi = math.radians(3.6 * i)
    psi = math.degrees(math.atan2(-RS * math.cos(phi) + RM, RS * math.sin(phi)))
    if prev is not None:
        while psi < prev - 180: psi += 360
        while psi > prev + 180: psi -= 360
    prev = psi
    turn.append('  %d%% { transform: rotate(%.1fdeg); }' % (i, psi))
moon_turn = '@keyframes moonTurn {\n' + '\n'.join(turn) + '\n}'
# The Moon's shading is turned toward the sun as seen from the Earth; from the Moon itself the sun sits a little
# to one side (up to some 25 degrees), so this small turn, repeating once a synodic month, aims it exactly.
aim = []
for i in range(73):
    a = 2 * math.pi * i / 72.0
    d = math.degrees(math.atan2(RS + MOR * math.cos(a), -MOR * math.sin(a))) - 90
    aim.append('  %.3f%% { transform: rotate(%.2fdeg); }' % (i * 100 / 72.0, d))
moon_turn += '\n\n@keyframes moonAim {\n' + '\n'.join(aim) + '\n}'

pulse_dot = '<circle cx="0" cy="0" r="22" fill="#F3C64B" fill-opacity="0.35"></circle><circle cx="0" cy="0" r="9" fill="#E9A81C" stroke="%s" stroke-width="1.5"></circle>' % PEN

# the hands: a pencil shaft from the Earth's edge out to each body
moon_shaft = ''
sun_shaft = ''

html = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Orbit sketch</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
body { margin: 0; }

.orbit-thumb {
  transform-origin: 0 0;
  transition: transform 0.3s cubic-bezier(0.2, 0.8, 0.3, 1.25);
}
.orbit-thumb:hover {
  transform: scale(1.25);
}

.orbit-bg {
  background-color: #15140F;
}

@keyframes starTwinkle {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.15; }
}

@keyframes starShimmer {
  0%, 100% { opacity: 1; }
  18% { opacity: 0.4; }
  30% { opacity: 0.95; }
  52% { opacity: 0.15; }
  70% { opacity: 0.85; }
  84% { opacity: 0.45; }
}

@keyframes starGlint {
  0% { transform: rotate(0deg) scale(0.3); opacity: 0.3; }
  50% { transform: rotate(45deg) scale(1.1); opacity: 1; }
  100% { transform: rotate(90deg) scale(0.3); opacity: 0.3; }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@keyframes moonOrbit {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

%(orbitCss)s

%(sceneCss)s

%(phaseCss)s

%(moonTurn)s

@keyframes ornPulse {
  0% { transform: scale(0.85); opacity: 0.55; }
  50% { transform: scale(1.3); opacity: 1; }
  100% { transform: scale(0.85); opacity: 0.55; }
}

@keyframes sunBreath {
  0% { transform: scale(1); }
  50% { transform: scale(1.05); }
  100% { transform: scale(1); }
}

@keyframes rayReach {
  0% { transform: scaleX(1); }
  50% { transform: scaleX(1.32); }
  100% { transform: scaleX(1); }
}

@keyframes burstPulse {
  0% { transform: scale(0.94); opacity: 0.45; }
  50% { transform: scale(1.14); opacity: 1; }
  100% { transform: scale(0.94); opacity: 0.45; }
}

@keyframes auroraOut {
  0% { opacity: 1; transform: scale(1); }
  100% { opacity: 0; transform: scale(2); }
}

@keyframes auroraShimmer {
  from { opacity: 0.35; }
  to { opacity: 1; }
}

@keyframes auroraBreathe {
  from { opacity: 0.5; transform: scale(0.99); }
  to { opacity: 1; transform: scale(1.03); }
}

%(introCss)s

@media (prefers-reduced-motion: reduce) {
  .anim { animation: none !important; }
  .orbit-intro { display: none !important; }
  .orbit-intro-zoom { animation: none !important; }
}
</style>
</helmet>
<div class="orbit-bg" style="position: relative; width: 1920px; height: 1080px; overflow: hidden;">
  <svg viewBox="0 0 1920 1080" width="1920" height="1080" role="img" data-rs="%(RSE)s" aria-label="An old copper engraving set against a dark, starry night sky. The yellow drum sun sits in the middle, pulsing its rays and always turning its longest ray toward the Earth. Twelve small circles ring the sun, strung together with drum ornaments that pulse in time with the sun; each holds a story of its own, told in black-and-white drum figures: first the assimilation of the Sámi (a drum taken and burned, a church rising as the goahti fades, a child taken to the boarding school and leaving the four winds hat behind, the joik crossed out), then a rich Norwegian girl and a Sámi boy whose love is forbidden (they meet, fall in love, are torn apart by her father and the church, and meet again in secret), and last their child, born into a komse, caught between the house and the goahti, turned away by Norwegian and Sámi children alike, and left a stranger in both worlds. The Earth is the big circle: it moves slowly from small circle to small circle and plays each story large as it passes, for as long as the long hand of a clock takes to go round once, while a frame of drum ornaments fills in round it one by one just behind the Moon, so the ring is complete when the story is over. The Moon circles the Earth once per story, lit on the side facing the sun; hold and drag the Earth or the Moon, or turn the sun like a dial, to move between and through the stories, and northern lights pour out of the Earth while you hold it" style="display: block;">
    %(sky)s
    <defs>
      <radialGradient id="orbitSunHalo">
        <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.5"></stop>
        <stop offset="0.45" stop-color="#F7F5F0" stop-opacity="0.24"></stop>
        <stop offset="0.75" stop-color="#F3F1EC" stop-opacity="0.07"></stop>
        <stop offset="1" stop-color="#F3F1EC" stop-opacity="0"></stop>
      </radialGradient>
      <radialGradient id="orbitMoonFace" cx="0.42" cy="0.4" r="0.65">
        <stop offset="0" stop-color="#F4F1EA"></stop>
        <stop offset="0.7" stop-color="#DEDAD1"></stop>
        <stop offset="1" stop-color="#C9C4BA"></stop>
      </radialGradient>
      <linearGradient id="orbitMoonNight" gradientUnits="userSpaceOnUse" x1="-32" y1="0" x2="32" y2="0">
        <stop offset="0" stop-color="#1B2238" stop-opacity="0.5"></stop>
        <stop offset="0.38" stop-color="#1B2238" stop-opacity="0.42"></stop>
        <stop offset="0.58" stop-color="#1B2238" stop-opacity="0"></stop>
        <stop offset="1" stop-color="#1B2238" stop-opacity="0"></stop>
      </linearGradient>
      <linearGradient id="orbitDay" gradientUnits="userSpaceOnUse" x1="0" y1="-134" x2="0" y2="134">
        <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.25"></stop>
        <stop offset="0.3" stop-color="#FFFFFF" stop-opacity="0"></stop>
        <stop offset="0.6" stop-color="#15140F" stop-opacity="0"></stop>
        <stop offset="0.8" stop-color="#15140F" stop-opacity="0.38"></stop>
        <stop offset="1" stop-color="#15140F" stop-opacity="0.72"></stop>
      </linearGradient>
      <linearGradient id="orbitShade" gradientUnits="userSpaceOnUse" x1="0" y1="-134" x2="0" y2="134">
        <stop offset="0.6" stop-color="#15140F" stop-opacity="0"></stop>
        <stop offset="0.74" stop-color="#15140F" stop-opacity="0.16"></stop>
        <stop offset="0.88" stop-color="#15140F" stop-opacity="0.42"></stop>
        <stop offset="1" stop-color="#15140F" stop-opacity="0.62"></stop>
      </linearGradient>
      <filter id="orbitSoft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"></feGaussianBlur></filter>
      <filter id="orbitAuraBlur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="11"></feGaussianBlur></filter>
      <filter id="orbitSoftWide" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"></feGaussianBlur></filter>
      <radialGradient id="orbitAuroraGlow" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="196">
        <stop offset="0.66" stop-color="#3EE6C8" stop-opacity="0.55"></stop>
        <stop offset="0.76" stop-color="#2BB3D9" stop-opacity="0.34"></stop>
        <stop offset="0.88" stop-color="#7A5CFA" stop-opacity="0.2"></stop>
        <stop offset="1" stop-color="#B55CE6" stop-opacity="0"></stop>
      </radialGradient>
      <radialGradient id="orbitAuroraRay" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="190">
        <stop offset="0.72" stop-color="#7DF5C0"></stop>
        <stop offset="0.82" stop-color="#3FE0A0"></stop>
        <stop offset="0.9" stop-color="#8E7BE6"></stop>
        <stop offset="1" stop-color="#D97AC6" stop-opacity="0"></stop>
      </radialGradient>
      <filter id="orbitPhaseSoft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.4"></feGaussianBlur></filter>
      <mask id="orbitMoonPhase" maskUnits="userSpaceOnUse" x="-40" y="-40" width="80" height="80">
        <g filter="url(#orbitPhaseSoft)">
          <path d="M 0 -35 A 35 35 0 0 0 0 35 Z" fill="#fff"></path>
          <g class="anim" transform="scale(0.001 1)" style="transform-origin: 0 0; animation: moonPhaseD {{synT}} linear infinite; animation-play-state: {{play}};"><ellipse cx="0" cy="0" rx="35" ry="35" fill="#fff"></ellipse></g>
          <g class="anim" transform="scale(0.001 1)" style="transform-origin: 0 0; animation: moonPhaseL {{synT}} linear infinite; animation-play-state: {{play}};"><ellipse cx="0" cy="0" rx="35.5" ry="35.5" fill="#000"></ellipse></g>
        </g>
      </mask>
      <clipPath id="orbitNightDeep"><rect x="-150" y="98" width="300" height="60"></rect></clipPath>
    </defs>
    <g class="orbit-intro-zoom" style="transform-origin: 960px 540px; animation: {{introOrbit}};">
    <g transform="translate(960 540) scale(%(GK)s)">
      %(orbits)s
      %(thumbs)s
      <g class="anim" style="transform-origin: 0 0; animation: orbitTurn {{earthT}} linear infinite; animation-play-state: {{play}};">
        <g style="pointer-events: none;">%(sunLight)s</g>
        <g role="slider" aria-label="Hold the sun and turn it like a dial to wind the story; its long ray drags the Earth round with it. Tap it to go back out through the eye to her face" style="cursor: grab; touch-action: none;" onPointerDown="{{grabSun}}" onPointerMove="{{dragSun}}" onPointerUp="{{releaseSun}}" onPointerCancel="{{releaseSun}}"><circle cx="0" cy="0" r="150" fill="transparent"></circle><g transform="rotate(90) scale(%(SS)s)">%(sun)s</g></g>
      </g>
      <g class="anim" style="transform-origin: 0 0; animation: orbitTurn {{earthT}} linear infinite; animation-play-state: {{play}};">
        <g transform="translate(0 -%(RS)s)" role="slider" aria-label="Hold and drag the Earth round the sun to wind the story back and forth" style="cursor: grab; touch-action: none;" onPointerDown="{{grab}}" onPointerMove="{{drag}}" onPointerUp="{{release}}" onPointerCancel="{{release}}">
          <circle cx="0" cy="0" r="172" fill="transparent"></circle>
          <g class="anim" style="transform-origin: 0 0; animation: orbitBack {{earthT}} linear infinite; animation-play-state: {{play}};"><g transform="scale(%(ES)s)">%(earth)s</g></g>
          <g transform="rotate(180) scale(%(ES)s)">%(earthLight)s</g>
          <g transform="scale(%(ES)s) translate(0 %(storyD)s)"><g class="anim" style="transform-origin: 0 0; animation: orbitBack {{earthT}} linear infinite; animation-play-state: {{play}};"><g transform="scale(%(storyK)s)">%(earthStory)s</g></g></g>
          <g transform="rotate(180) scale(%(ES)s)" style="pointer-events: none;">%(earthShade)s</g>
          <g class="anim" style="transform-origin: 0 0; animation: orbitBack {{earthT}} linear infinite; animation-play-state: {{play}};"><g transform="scale(%(ES)s)">%(earthInk)s</g></g>
          <g class="anim" style="transform-origin: 0 0; animation: orbitBack {{earthT}} linear infinite; animation-play-state: {{play}};">
            <g class="anim" style="transform-origin: 0 0; animation: moonOrbit {{monthT}} linear infinite; animation-play-state: {{play}};">
              <g transform="translate(0 -%(MOR)s) scale(0.6)" role="slider" aria-label="Hold and drag the Moon round the Earth to fine-tune the story, one story for each turn" style="cursor: grab; touch-action: none;" onPointerDown="{{grabMoon}}" onPointerMove="{{dragMoon}}" onPointerUp="{{releaseMoon}}" onPointerCancel="{{releaseMoon}}">
                <circle cx="0" cy="0" r="70" fill="transparent"></circle>
                %(moon)s
              </g>
            </g>
          </g>
        </g>
      </g>
    </g>
    </g>
    %(intro)s
  </svg>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"speed":{"editor":"range","default":1,"min":0.5,"max":2,"step":0.1,"section":"Motion"},"moving":{"editor":"boolean","default":true,"section":"Motion"},"intro":{"editor":"boolean","default":true,"section":"Motion"},"$preview":{"width":1920,"height":1080}}'>
class Component extends DCLogic {
  // every animation that belongs to the Earth's round: its turn round the sun and the story acted out on it
  cycleAnims(el) {
    var names = /^(orbitTurn|orbitBack|moonOrbit|moonAim|moonPhaseD|moonPhaseL|storyVis\d+|tick\d+|s\d+_\w+)$/;
    var doc = el.ownerDocument || document;
    return doc.getAnimations().filter(function (a) { return names.test(a.animationName || ''); });
  }

  // where the pointer is round the sun, as a share of one round, from twelve o'clock clockwise
  seek(e) {
    var svg = e.currentTarget.ownerSVGElement || e.currentTarget;
    var r = svg.getBoundingClientRect();
    var ang = Math.atan2(e.clientX - (r.left + r.width / 2), (r.top + r.height / 2) - e.clientY);
    var share = (ang / (2 * Math.PI) + 1) % 1;
    var ms = share * this.roundMs;
    (this.held || []).forEach(function (a) { a.currentTime = ms; });
  }

  // the Earth rests on each story for 90% of its slot, then glides on to the next
  stepAngle(ms) {
    return 2 * Math.PI * (ms / this.roundMs);
  }

  // where the Earth is on screen at a given moment of the round
  earthAt(svg, ms) {
    var r = svg.getBoundingClientRect();
    var k = r.width / 1920;
    var a = this.stepAngle(ms);
    var rs = parseFloat(svg.getAttribute('data-rs')) || 378;   // the Earth's path, as drawn
    return { x: r.left + (960 + rs * Math.sin(a)) * k, y: r.top + (540 - rs * Math.cos(a)) * k };
  }

  angleAroundEarth(e, ms) {
    var svg = e.currentTarget.ownerSVGElement || e.currentTarget;
    var p = this.earthAt(svg, ms);
    return Math.atan2(e.clientX - p.x, p.y - e.clientY);
  }

  angleAroundSun(e) {
    var svg = e.currentTarget.ownerSVGElement || e.currentTarget;
    var r = svg.getBoundingClientRect();
    return Math.atan2(e.clientX - (r.left + r.width / 2), (r.top + r.height / 2) - e.clientY);
  }

  setAll(ms) {
    (this.held || []).forEach(function (a) { a.currentTime = ms; });
  }

  // how freely time moves through each story when you wind it: the hard stories are heavy to drag through,
  // as a sign of the struggle in them (1 = free, 0.25 = it takes four times the pull)
  ease(ms) {
    var W = [0.3, 0.4, 0.25, 0.25, 1, 1, 0.3, 0.7, 1, 0.55, 0.3, 0.25];
    var n = W.length, EDGE = 0.12;
    var s = ms / this.slotMs;            // story i is centred on s = i
    var i = Math.floor(s + 0.5);
    var f = s + 0.5 - i;                 // 0..1 across story i
    var a = W[((i % n) + n) % n];
    if (f < EDGE) { var b = W[(((i - 1) % n) + n) % n]; return b + (a - b) * (0.5 + 0.5 * f / EDGE); }
    if (f > 1 - EDGE) { var c = W[(((i + 1) % n) + n) % n]; return c + (a - c) * (0.5 + 0.5 * (1 - f) / EDGE); }
    return a;
  }

  // move time on by a pull, held back by the weight of the stories it passes through
  wind(ms, pull) {
    var R = this.roundMs, step = this.slotMs * 0.03, left = Math.abs(pull), dir = pull < 0 ? -1 : 1;
    while (left > 0) {
      var d = Math.min(step, left);
      ms += dir * d * this.ease(((ms % R) + R) % R);
      left -= d;
    }
    return ((ms % R) + R) % R;
  }

  // the way in through her eye: its animations
  introAnims() {
    return document.getAnimations().filter(function (a) { return /^intro/.test(a.animationName || ''); });
  }

  // back out through the eye to her face: the way in, played backwards and a little faster
  goOut() {
    var anims = this.introAnims();
    if (!anims.length || anims.some(function (a) { return a.playState === 'running'; })) { return; }
    anims.forEach(function (a) { a.playbackRate = -1.5; a.play(); });
  }

  stopSpool() {
    if (this.spool) { cancelAnimationFrame(this.spool); this.spool = null; }
    if (this.spooling) { this.spooling = false; this.setState({ spooling: false }); }
  }

  componentDidUpdate(prevProps) {
    // after a drag the Earth's animations follow the motion switch by hand
    if (this.held && !this.dragging && (prevProps.moving ?? true) !== (this.props.moving ?? true)) {
      var on = this.props.moving ?? true;
      this.held.forEach(function (a) { if (on) { a.play(); } else { a.pause(); } });
    }
  }

  renderVals() {
    var self = this;
    var speed = Number(this.props.speed ?? 1) || 1;
    this.roundMs = 360000 / speed;
    this.slotMs = 30000 / speed;
    // the Earth laps the sun every 30s like a minute hand, the Moon every 360s like an hour hand
    return {
      // one round of the Earth is twelve stories; each story lasts what the long hand took for one turn
      earthT: (360 / speed).toFixed(4) + 's',
      slotT: (30 / speed).toFixed(4) + 's',
      halfNeg: (-15 / speed).toFixed(4) + 's',
      moonT: (360 / speed).toFixed(4) + 's',
      // the Moon goes round once in each story, a trail of signs following it
      monthT: (30 / speed).toFixed(4) + 's',
      synT: (360 / 11 / speed).toFixed(4) + 's',
      play: (this.props.moving ?? true) ? 'running' : 'paused',
      // the Earth goes round by itself again (the motion switch stops it); dragging still winds it
      cyc: (this.props.moving ?? true) ? 'running' : 'paused',
      // hold the sun and turn it like a dial: its long ray drags the Earth, and the story, round with it
      grabSun: function (e) {
        e.preventDefault();
        e.stopPropagation();
        self.stopSpool();
        if (e.currentTarget.setPointerCapture) { e.currentTarget.setPointerCapture(e.pointerId); }
        e.currentTarget.style.cursor = 'grabbing';
        self.draggingSun = true;
        self.held = self.cycleAnims(e.currentTarget);
        self.held.forEach(function (a) { a.pause(); });
        self.sunMs = self.held.length ? (self.held[0].currentTime % self.roundMs) : 0;
        self.sunAngle = self.angleAroundSun(e);
        self.sunDown = { x: e.clientX, y: e.clientY, t: performance.now() };
      },
      dragSun: function (e) {
        if (!self.draggingSun) { return; }
        e.preventDefault();
        e.stopPropagation();
        var ang = self.angleAroundSun(e);
        var d = ang - self.sunAngle;
        while (d > Math.PI) { d -= 2 * Math.PI; }
        while (d < -Math.PI) { d += 2 * Math.PI; }
        var ms = self.wind(self.sunMs, d / (2 * Math.PI) * self.roundMs);
        self.sunMs = ms;
        self.sunAngle = ang;
        self.setAll(ms);
      },
      releaseSun: function (e) {
        if (!self.draggingSun) { return; }
        e.stopPropagation();
        self.draggingSun = false;
        e.currentTarget.style.cursor = 'grab';
        if (self.props.moving ?? true) { self.held.forEach(function (a) { a.play(); }); }
        // a tap (no turn) on the sun takes us back out through the eye to her face
        var down = self.sunDown;
        if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 6 && performance.now() - down.t < 450) { self.goOut(); }
      },
      // hold the moon and drag it round the Earth: each turn winds the story one month, one small circle
      grabMoon: function (e) {
        e.preventDefault();
        e.stopPropagation();
        self.stopSpool();
        if (e.currentTarget.setPointerCapture) { e.currentTarget.setPointerCapture(e.pointerId); }
        e.currentTarget.style.cursor = 'grabbing';
        self.draggingMoon = true;
        self.held = self.cycleAnims(e.currentTarget);
        self.held.forEach(function (a) { a.pause(); });
        var ms = self.held.length ? (self.held[0].currentTime % self.roundMs) : 0;
        self.moonMs = ms;
        self.moonAngle = self.angleAroundEarth(e, ms);
      },
      dragMoon: function (e) {
        if (!self.draggingMoon) { return; }
        e.preventDefault();
        e.stopPropagation();
        var ang = self.angleAroundEarth(e, self.moonMs);
        var d = ang - self.moonAngle;
        while (d > Math.PI) { d -= 2 * Math.PI; }
        while (d < -Math.PI) { d += 2 * Math.PI; }
        var ms = self.wind(self.moonMs, d / (2 * Math.PI) * self.slotMs);   // one turn is one story
        self.moonMs = ms;
        self.setAll(ms);
        self.moonAngle = self.angleAroundEarth(e, ms);
      },
      releaseMoon: function (e) {
        if (!self.draggingMoon) { return; }
        e.stopPropagation();
        self.draggingMoon = false;
        e.currentTarget.style.cursor = 'grab';
        if (self.props.moving ?? true) { self.held.forEach(function (a) { a.play(); }); }
      },
      // the way in: a face, its eye opening onto the orbit (switch it off and on again to watch it once more)
      introDisplay: (this.props.intro ?? true) ? 'inline' : 'none',
      introOrbit: (this.props.intro ?? true) ? 'introOrbit 10s linear both' : 'none',
      // pressing the face: on the way in or out it jumps to the end of the way; resting on the face, it goes back in
      skipIntro: function (e) {
        e.preventDefault();
        e.stopPropagation();
        var anims = self.introAnims();
        if (!anims.length) { return; }
        var atFace = anims.every(function (a) { return a.playbackRate < 0 && a.playState === 'finished'; });
        anims.forEach(function (a) {
          if (atFace) { a.playbackRate = 1; a.play(); } else { a.finish(); }
        });
      },
      // northern lights pour out of the Earth while it is held, or while time is wound back
      auroraOn: (this.state && (this.state.dragging || this.state.spooling)) ? 1 : 0,
      // and while they shine, the sun holds still and stops pulsing
      sunPlay: ((this.props.moving ?? true) && !(this.state && (this.state.dragging || this.state.spooling))) ? 'running' : 'paused',
      // press a small circle: time spools quickly round to the start of that story, then runs on from there
      pickStory: function (e) {
        e.preventDefault();
        e.stopPropagation();
        var i = Number(e.currentTarget.getAttribute('data-story')) || 0;
        var anims = self.cycleAnims(e.currentTarget);
        if (!anims.length) { return; }
        self.stopSpool();
        anims.forEach(function (a) { a.pause(); });
        self.held = anims;
        var R = self.roundMs, S = self.slotMs;
        var from = ((anims[0].currentTime % R) + R) % R;
        var to = ((((i - 0.5 + 0.04) * S) % R) + R) % R;
        var d = to - from;
        while (d > R / 2) { d -= R; }
        while (d < -R / 2) { d += R; }
        // the effort along the way: the hard stories cost more, so the spool slows down through them
        var N = 240, effort = [0];
        for (var j = 1; j <= N; j++) {
          var m = from + d * (j - 0.5) / N;
          effort.push(effort[j - 1] + Math.abs(d) / N / self.ease(((m % R) + R) % R));
        }
        var total = effort[N] || 1;
        var dur = Math.min(4200, 700 + total / S * 170);
        var t0 = performance.now();
        self.spooling = true;
        self.setState({ spooling: true });
        var at = 1;
        var step = function (now) {
          var t = Math.min(1, (now - t0) / dur);
          var k = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
          var goal = k * total;
          while (at < N && effort[at] < goal) { at++; }
          var lo = effort[at - 1], hi = effort[at];
          var frac = hi > lo ? Math.min(1, Math.max(0, (goal - lo) / (hi - lo))) : 1;
          var ms = from + d * (at - 1 + frac) / N;
          self.setAll(((ms % R) + R) % R);
          if (t < 1) {
            self.spool = requestAnimationFrame(step);
          } else {
            self.spool = null;
            self.spooling = false;
            self.setState({ spooling: false });
            if (self.props.moving ?? true) { anims.forEach(function (a) { a.play(); }); }
          }
        };
        self.spool = requestAnimationFrame(step);
      },
      // hold the big circle and drag it round to wind the story yourself; let go and it runs on from there
      grab: function (e) {
        e.preventDefault();
        e.stopPropagation();
        self.stopSpool();
        if (e.currentTarget.setPointerCapture) { e.currentTarget.setPointerCapture(e.pointerId); }
        e.currentTarget.style.cursor = 'grabbing';
        self.dragging = true;
        self.setState({ dragging: true });
        self.held = self.cycleAnims(e.currentTarget);
        self.held.forEach(function (a) { a.pause(); });
        self.earthMs = self.held.length ? (((self.held[0].currentTime % self.roundMs) + self.roundMs) % self.roundMs) : 0;
        self.earthAngle = self.angleAroundSun(e);
      },
      drag: function (e) {
        if (!self.dragging) { return; }
        e.preventDefault();
        var ang = self.angleAroundSun(e);
        var d = ang - self.earthAngle;
        while (d > Math.PI) { d -= 2 * Math.PI; }
        while (d < -Math.PI) { d += 2 * Math.PI; }
        self.earthAngle = ang;
        self.earthMs = self.wind(self.earthMs, d / (2 * Math.PI) * self.roundMs);
        self.setAll(self.earthMs);
      },
      release: function (e) {
        if (!self.dragging) { return; }
        self.dragging = false;
        self.setState({ dragging: false });
        e.currentTarget.style.cursor = 'grab';
        if (self.props.moving ?? true) { self.held.forEach(function (a) { a.play(); }); }
      }
    };
  }
}
</script>
</body>
</html>
'''
# ---- the starry night sky behind everything: engraved level lines and small stars left as paper, no circle ----
srnd = random.Random(7)
tile_lines = []
for j in range(20):
    y0 = j * 4.6 + 2
    ph = srnd.random() * 6.28
    tile_lines.append('M ' + ' L '.join('%d %.1f' % (x, y0 + 0.45 * math.sin(x / 61.0 * 2 + ph) * math.sin(math.pi * x / 480.0)) for x in range(0, 481, 24)))
sky = ('<defs><pattern id="orbitSkyLines" patternUnits="userSpaceOnUse" width="480" height="92">'
       '<path d="%s" fill="none" stroke="#EFE8D8" stroke-width="1" stroke-opacity="0.07"></path></pattern></defs>' % ' '.join(tile_lines)
       + '<rect x="0" y="0" width="1920" height="1080" fill="url(#orbitSkyLines)"></rect>')
STAR = '#EFE8D8'
SPARKLE = 'M 0 -1 L 0.12 -0.12 L 1 0 L 0.12 0.12 L 0 1 L -0.12 0.12 L -1 0 L -0.12 -0.12 Z'
BEATS = (('starTwinkle', 2.9, -0.4), ('starShimmer', 3.6, -1.7), ('starTwinkle', 4.4, -2.6),
         ('starShimmer', 5.3, -0.9), ('starTwinkle', 6.1, -3.8), ('starShimmer', 7.2, -5.1))

def star_mark(x, y, r):
    mark = '<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s"></circle>' % (x, y, r, STAR)
    if r >= 1.3:
        k = 2.0 + srnd.random() * 1.4                 # a small four-point cross on the brighter ones
        mark += '<path d="M %.1f %.1f h %.1f M %.1f %.1f v %.1f" stroke="%s" stroke-width="0.7" stroke-linecap="round"></path>' % (x - k, y, 2 * k, x, y - k, 2 * k, STAR)
    return mark

def star_life(x0, y0, x1, y1, n_twinkle, n_bright, skip=None):
    """stars that shine: twinkling ones in six different beats (some soft, some flickering),
    and bright ones with a glow whose four-point sparkle grows, turns and glints"""
    def place():
        while True:
            x, y = srnd.uniform(x0, x1), srnd.uniform(y0, y1)
            if math.hypot(x - 960, y - 540) < 170:
                continue
            if skip and skip[0] - 6 <= x <= skip[2] + 6 and skip[1] - 6 <= y <= skip[3] + 6:
                continue
            return x, y
    beats = [[] for _ in BEATS]
    for k in range(n_twinkle):
        x, y = place()
        beats[k % len(BEATS)].append(star_mark(x, y, srnd.choice((0.7, 0.85, 1.0, 1.1, 1.3, 1.5))))
    out = ''.join('<g opacity="0.6"><g class="anim" style="animation: %s %.1fs ease-in-out infinite; animation-delay: %.1fs; animation-play-state: {{play}};">%s</g></g>'
                  % (kf, dur, delay, ''.join(beats[g])) for g, (kf, dur, delay) in enumerate(BEATS))
    for k in range(n_bright):
        x, y = place()
        L = srnd.uniform(4.2, 7)
        dur = srnd.uniform(4.5, 8.5)
        out += ('<g transform="translate(%.1f %.1f)" opacity="0.65">' % (x, y)
                + '<g class="anim" style="transform-origin: 0 0; animation: starGlint %.1fs ease-in-out infinite; animation-delay: %.1fs; animation-play-state: {{play}};">' % (dur, -srnd.uniform(0, dur))
                + '<circle cx="0" cy="0" r="%.1f" fill="url(#orbitStarGlow)"></circle>' % (L * 1.1)
                + '<path d="%s" transform="scale(%.1f)" fill="%s"></path>' % (SPARKLE, L, STAR)
                + '<path d="%s" transform="rotate(45) scale(%.1f)" fill="%s" opacity="0.75"></path></g>' % (SPARKLE, L * 0.45, STAR)
                + '<circle cx="0" cy="0" r="1.1" fill="%s"></circle></g>' % STAR)
    return out

still = []
n = 0
while n < 175:
    x, y = srnd.random() * 1920, srnd.random() * 1080
    if math.hypot(x - 960, y - 540) < 165:          # keep the sun clear
        continue
    n += 1
    still.append(star_mark(x, y, srnd.choice((0.55, 0.65, 0.75, 0.85, 1.0, 1.0, 1.25))))
sky = sky.replace('</pattern></defs>', '</pattern><radialGradient id="orbitStarGlow"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.3"></stop>'
                  '<stop offset="0.3" stop-color="%s" stop-opacity="0.2"></stop><stop offset="1" stop-color="%s" stop-opacity="0"></stop></radialGradient></defs>' % (STAR, STAR), 1)
sky += '<g opacity="0.6">' + ''.join(still) + '</g>'
sky += star_life(0, 0, 1920, 1080, 115, 10)
# for the website, whose sky reaches past this frame: more living stars round it (scripts/export_site.py adds them)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site_src', 'sky_outer.frag'), 'w').write(
    star_life(-760, -1100, 2680, 2180, 470, 28, skip=(0, 0, 1920, 1080)))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intro_face.py'), encoding='utf-8').read())

for k, v in {'%(sky)s': sky, '%(intro)s': intro, '%(introCss)s': intro_css, '%(face)s': face, '%(orbits)s': orbits, '%(earth)s': earth, '%(moon)s': moon, '%(sun)s': sun,
             '%(pulse)s': pulse_dot, '%(sunShaft)s': sun_shaft, '%(moonShaft)s': moon_shaft,
             '%(RS)s': str(RS), '%(MOR)s': str(MOR), '%(GK)s': str(GK), '%(RSE)s': '%g' % (RS * GK), '%(orbitCss)s': orbit_css, '%(ES)s': str(ES), '%(SS)s': str(SS), '%(RM)s': str(RM), '%(moonTurn)s': moon_turn, '%(earthLight)s': earth_light, '%(earthShade)s': earth_shade, '%(earthInk)s': earth_ink, '%(sunLight)s': sun_light, '%(veins)s': veins, '%(shineWedges)s': shine_wedges, '%(sceneCss)s': scene_css, '%(earthStory)s': earth_story, '%(storyK)s': str(STORY_K), '%(storyD)s': str(STORY_D), '%(thumbs)s': thumbs, '%(phaseCss)s': phase_css}.items():
    html = html.replace(k, v)
html = html.replace('%%', '%')
cycle_names = r'orbitTurn|orbitBack|moonOrbit|moonAim|moonPhaseD|moonPhaseL|storyVis\d+|tick\d+|s\d+_\w+'
html, n_cyc = re.subn(r'(animation: (?:%s) [^;"]*; animation-play-state: )\{\{play\}\}' % cycle_names, r'\1{{cyc}}', html)
# the sun's pulse (its body breathing, the long ray reaching, the burst of fine rays) rests while the northern lights show
html, n_sun = re.subn(r'(animation: (?:sunBreath|rayReach|burstPulse) [^;"]*; animation-play-state: )\{\{play\}\}', r'\1{{sunPlay}}', html)
assert n_sun == 3, n_sun
print('cycle animations held still:', n_cyc)
assert '%(' not in html

open(os.path.join(root, 'project/Orbit.dc.html'), 'w', encoding='utf-8').write(html)
print('ok', len(html))
