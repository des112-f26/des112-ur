# Builds the static website from the Orbit board: one clean folder with index.html at the top,
# css/orbit.css, js/orbit.js and favicon.svg, all linked by relative paths.
#   python3 scripts/export_site.py <Orbit.dc.html> <out folder>
import os, re, shutil, sys

SRC, OUT = sys.argv[1], sys.argv[2]
SITE_NAME = os.environ.get('SITE_NAME', 'Josefines world')   # the app's name (the board's title on the canvas by default)
HERE = os.path.dirname(os.path.abspath(__file__))
h = open(SRC, encoding='utf-8').read()

style = re.search(r'<helmet>\s*<style>(.*?)</style>', h, re.S).group(1)
body = re.search(r'</helmet>(.*?)</x-dc>', h, re.S).group(1).strip()

# ---- the board's tweak values, fixed: normal speed, always moving ----
speed = 1.0
vals = {
    'earthT': '%.4fs' % (360 / speed), 'slotT': '%.4fs' % (30 / speed), 'halfNeg': '%.4fs' % (-15 / speed),
    'moonT': '%.4fs' % (360 / speed), 'monthT': '%.4fs' % (30 / speed), 'synT': '%.4fs' % (360 / 11 / speed),
    'play': 'running', 'cyc': 'running', 'sunPlay': 'running',
    'introDisplay': 'inline', 'introOrbit': 'introOrbit 10s linear both',
}

# the northern lights while dragging: switched by the script
body, n = re.subn(r'<g style="opacity: \{\{auroraOn\}\};', '<g class="orbit-aurora" style="opacity: 0;', body)
assert n == 1, n
# drag handles: the script hooks these up
for kind, grab in (('sun', 'grabSun'), ('earth', 'grab'), ('moon', 'grabMoon')):
    body, n = re.subn(r' onPointerDown="\{\{%s\}\}"' % grab, ' data-drag="%s"' % kind, body)
    assert n == 1, (kind, n)
body = re.sub(r' onPointer(?:Move|Up|Cancel)="\{\{\w+\}\}"', '', body)
# small circles: buttons the keyboard can reach too
body, n = re.subn(r'(data-story="\d+" role="button")', r'class="orbit-pick" tabindex="0" \1', body)
assert n == 12, n
body = body.replace(' onClick="{{pickStory}}"', '')
# the way in: pressing the face skips it (the script hooks this up)
body, n = re.subn(r' onClick="\{\{skipIntro\}\}"', ' data-skip-intro=""', body)
assert n == 1, n

for k, v in vals.items():
    body = body.replace('{{%s}}' % k, v)
    style = style.replace('{{%s}}' % k, v)
left = set(re.findall(r'\{\{\w+\}\}', body + style))
assert not left, left

# ---- the sky reaches past the old 16:9 frame, so any window shape is filled with stars ----
m = re.search(r'<rect x="0" y="0" width="1920" height="1080" fill="url\(#orbitSkyLines\)"></rect><g opacity="([\d.]+)">(.*?)</g>', body, re.S)
assert m and '<g' not in m.group(2)
BIG = 'x="-2400" y="-2400" width="6720" height="5880"'
sky = ('<defs><pattern id="orbitSkyStars" patternUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080">'
       '<g opacity="%s">%s</g></pattern></defs>' % (m.group(1), m.group(2))
       + '<rect %s fill="url(#orbitSkyLines)"></rect><rect %s fill="url(#orbitSkyStars)"></rect>' % (BIG, BIG)
       # living stars beyond the old frame too, so tall phones and wide screens shine all over
       + open(os.path.join(HERE, 'site_src', 'sky_outer.frag'), encoding='utf-8').read().replace('{{play}}', 'running'))
body = body[:m.start()] + sky + body[m.end():]

# ---- the stage fills the window; the drawing is framed on the orbit and scales to fit any screen ----
# The Earth's path plus the Moon's reach is under 600 units from the sun, so a 1210-unit square holds it all with a little air.
body, n = re.subn(r'<div class="orbit-bg" style="[^"]*">', '<main class="orbit-bg orbit-stage">', body, count=1)
assert n == 1
assert body.endswith('</div>')
body = body[:-len('</div>')] + '</main>'
body, n = re.subn(r'<svg viewBox="0 0 1920 1080" width="1920" height="1080" role="img"',
                  '<svg viewBox="355 -65 1210 1210" preserveAspectRatio="xMidYMid meet" role="group"', body, count=1)
assert n == 1
m = re.search(r'(<svg [^>]*?)aria-label="([^"]*)"', body)
desc = m.group(2)
body = body[:m.start()] + m.group(1) + 'aria-label="%s, an animated Sámi drum story" aria-describedby="orbit-about"' % SITE_NAME + body[m.end():]

# ---- styles: the board's own, plus the page around it ----
style = style.replace("""
.orbit-thumb:hover {
  transform: scale(1.25);
}""", """
@media (hover: hover) {
  .orbit-pick:hover .orbit-thumb {
    transform: scale(1.25);
  }
}
.orbit-pick:focus {
  outline: none;
}
.orbit-pick:focus-visible .orbit-thumb {
  transform: scale(1.25);
  filter: drop-shadow(0 0 5px #FBF8F1);
}""")
assert '.orbit-pick:focus-visible' in style
style = re.sub(r'\nbody \{ margin: 0; \}\n', '\n', style)
page_css = """/* Orbit: the page around the drawing */
*, *::before, *::after { box-sizing: border-box; }
html, body {
  margin: 0;
  height: 100%;
  background: #15140F;
}
body {
  overflow: hidden;
  -webkit-tap-highlight-color: transparent;
}
.orbit-stage {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100vh;
  height: 100dvh;
}
.orbit-stage > svg {
  display: block;
  width: 100%;
  height: 100%;
  user-select: none;
  -webkit-user-select: none;
}
.orbit-back {
  position: fixed;
  z-index: 5;
  top: max(14px, env(safe-area-inset-top));
  left: max(14px, env(safe-area-inset-left));
  padding: 8px 14px;
  border-radius: 999px;
  border: 1px solid rgba(239, 232, 216, 0.28);
  background: rgba(21, 20, 15, 0.6);
  color: #EFE8D8;
  font: 500 14px/1 system-ui, -apple-system, "Segoe UI", sans-serif;
  text-decoration: none;
  opacity: 0.8;
  transition: opacity 0.2s, background 0.2s;
}
.orbit-back:hover, .orbit-back:focus-visible { opacity: 1; background: rgba(21, 20, 15, 0.9); }
.orbit-back:focus-visible { outline: 2px solid #F0D88E; outline-offset: 3px; }
.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  margin: -1px;
  padding: 0;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
  border: 0;
}

/* ---- the drawing (generated from the Orbit board) ---- */
"""
css = page_css + style.strip() + '\n'

short = ('An animated Sámi drum story: the Earth circles a drum sun through twelve small stories, '
         'from the assimilation of the Sámi to a forbidden love and the child caught between two worlds.')
html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>%(name)s</title>
  <meta name="description" content="%(short)s">
  <meta name="theme-color" content="#15140F">
  <meta property="og:title" content="%(name)s">
  <meta property="og:description" content="%(short)s">
  <meta property="og:image" content="icons/icon-512.png">
  <link rel="icon" href="icons/icon.svg" type="image/svg+xml">
  <link rel="icon" href="icons/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
  <link rel="manifest" href="manifest.webmanifest">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-title" content="%(name)s">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <link rel="stylesheet" href="css/orbit.css">
</head>
<body>
<a class="orbit-back" href="../" aria-label="Back to the %(name)s website">&larr; %(name)s &middot; the project</a>
<h1 class="visually-hidden">%(name)s</h1>
<p class="visually-hidden" id="orbit-about">%(desc)s</p>
%(body)s
<script src="js/orbit.js" defer></script>
</body>
</html>
""" % {'short': short, 'desc': desc, 'body': body, 'name': SITE_NAME}

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'css'))
os.makedirs(os.path.join(OUT, 'js'))
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(OUT, 'css', 'orbit.css'), 'w', encoding='utf-8').write(css)
shutil.copy(os.path.join(HERE, 'site_src', 'orbit.js'), os.path.join(OUT, 'js', 'orbit.js'))
# so the site can be added to a home screen and opens full screen like an app (icons: scripts/make_icon.py)
manifest = {
    'name': SITE_NAME, 'short_name': SITE_NAME, 'description': short, 'lang': 'en',
    'start_url': './', 'scope': './', 'display': 'fullscreen', 'orientation': 'any',
    'background_color': '#15140F', 'theme_color': '#15140F',
    'icons': [
        {'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icons/icon-maskable-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'maskable'},
        {'src': 'icons/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        {'src': 'icons/icon.svg', 'sizes': 'any', 'type': 'image/svg+xml', 'purpose': 'any'},
    ],
}
import json
open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
for root, _, files in os.walk(OUT):
    for f in sorted(files):
        p = os.path.join(root, f)
        print('%8d  %s' % (os.path.getsize(p), os.path.relpath(p, OUT)))
