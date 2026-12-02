# Sharp stills for the documentation site, taken from the same choreography as the screen recording,
# plus the phone view, the video poster and the social image.
#   python3 stills.py <docs folder>
import os, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright

DOCS = os.path.abspath(sys.argv[1])
APP = os.path.join(DOCS, 'app', 'index.html')
ST = os.path.join(DOCS, 'assets', 'stills')
PR = os.path.join(DOCS, 'assets', 'process')
os.makedirs(ST, exist_ok=True); os.makedirs(PR, exist_ok=True)
JS = re.search(r'JS = r"""(.*?)"""', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'record.py')).read(), re.S).group(1)

def run_to(pg, t_end, fps=30):
    k = 0
    while k / fps <= t_end + 1e-9:
        pg.evaluate('t => REC(t)', k / fps)
        k += 1

def jpg(png, out, q=86, size=None):
    im = Image.open(png).convert('RGB')
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(out, quality=q, optimize=True, progressive=True)
    os.remove(png)

shots = [  # name, time, clip in CSS px (x, y, w, h) on a 1920x1080 window, output size
    ('hero-eye', 7.15, (420, 0, 1080, 1080), (900, 900)),
    ('eye', 7.35, (300, 60, 1320, 825), (1200, 750)),
    ('drag-heavy', 35.6, (410, 470, 960, 600), (1200, 750)),
    ('aurora', 31.0, (840, 380, 720, 450), (1200, 750)),
    ('moon-trail', 43.2, (660, 680, 560, 350), (1200, 750)),
    ('orbit', 24.0, (0, 0, 1920, 1080), (1600, 900)),
    ('face', 61.4, (0, 0, 1920, 1080), (1600, 900)),
]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, t, clip, size in shots:
        pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
        pg.goto('file://' + APP); pg.wait_for_timeout(600)
        pg.evaluate(JS)
        run_to(pg, t)
        pg.evaluate("() => { document.querySelectorAll('div').forEach(d => { if (d.style.zIndex === '99') d.style.display = 'none'; }); }") if name in ('orbit', 'face', 'aurora', 'moon-trail') else None
        tmp = os.path.join(ST, name + '.png')
        pg.screenshot(path=tmp, clip={'x': clip[0], 'y': clip[1], 'width': clip[2], 'height': clip[3]})
        jpg(tmp, os.path.join(ST, name + '.jpg'), size=size)
        pg.close()
    # the poster for the recording: the Earth dragged through the love story, northern lights out
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('file://' + APP); pg.wait_for_timeout(600); pg.evaluate(JS); run_to(pg, 31.0)
    tmp = os.path.join(DOCS, 'assets', 'ur-demo-poster.png'); pg.screenshot(path=tmp)
    jpg(tmp, os.path.join(DOCS, 'assets', 'ur-demo-poster.jpg'), q=84)
    pg.close()
    # on a phone, a story playing
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    pg.goto('file://' + APP); pg.wait_for_timeout(600); pg.evaluate(JS); run_to(pg, 24.5)
    pg.evaluate("() => { document.querySelectorAll('div').forEach(d => { if (d.style.zIndex === '99') d.style.display = 'none'; }); }")
    tmp = os.path.join(ST, 'phone.png'); pg.screenshot(path=tmp)
    jpg(tmp, os.path.join(ST, 'phone.jpg'), size=(390 * 2, 844 * 2))
    pg.close()
    # the social image: icon, wordmark and the line (a file next to the assets, so its pictures load)
    A = os.path.join(DOCS, 'assets')
    page_og = os.path.join(A, '_og.html')
    open(page_og, 'w', encoding='utf-8').write(
        '<html><body style="margin:0;width:1200px;height:630px;background:#15140F;'
        'background-image:repeating-linear-gradient(0deg,rgba(239,232,216,.04) 0 1px,transparent 1px 7px);'
        'display:flex;align-items:center;gap:64px;padding:0 90px;box-sizing:border-box;font-family:Crimson Text,serif;color:#F3EEE3">'
        '<img src="icon-1024.png" style="width:360px;height:360px;border-radius:80px;box-shadow:0 20px 60px rgba(0,0,0,.6)">'
        '<div><img src="wordmark.svg" style="width:520px;margin-left:-48px;display:block">'
        '<div style="font-size:46px;line-height:1.15;margin-top:4px">A clock inside her eye</div>'
        '<div style="font-size:23px;color:#ABA597;margin-top:14px;font-family:sans-serif">Twelve S\u00e1mi drum stories in orbit</div></div></body></html>')
    pg = b.new_page(viewport={'width': 1200, 'height': 630})
    pg.goto('file://' + page_og)
    pg.wait_for_timeout(400)
    tmp = os.path.join(A, 'og.png'); pg.screenshot(path=tmp)
    jpg(tmp, os.path.join(A, 'og.jpg'), q=86)
    os.remove(page_og)
    b.close()

# The process images in docs/assets/process were rendered from the earlier canvas boards (render_board.py)
# and from screenshots taken while the orbit was being built.
for root, _, files in os.walk(os.path.join(DOCS, 'assets')):
    for f in sorted(files):
        if f.endswith('.jpg'):
            print('%8d  %s' % (os.path.getsize(os.path.join(root, f)), os.path.relpath(os.path.join(root, f), DOCS)))
