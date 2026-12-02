# Plain local render of a canvas board (not the real viewer): fills its holes from renderVals() and shoots frames.
import re, sys, os, json
from playwright.sync_api import sync_playwright
SRC, OUT = sys.argv[1], sys.argv[2]
TIMES = [float(t) for t in sys.argv[3].split(',')]
W, H = 1920, 1080
h = open(SRC, encoding='utf-8').read()
style = re.search(r'<helmet>.*?<style>(.*?)</style>', h, re.S).group(1)
body = re.search(r'</helmet>(.*?)</x-dc>', h, re.S).group(1)
cls = re.search(r'(class Component extends DCLogic \{.*?\n\})\s*</script>', h, re.S).group(1)
body = re.sub(r'\s on[A-Z]\w*="\{\{\w+\}\}"', '', body)
page = ('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;overflow:hidden}%s</style></head><body>'
        '<div id="root"></div></body></html>') % ''
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=float(os.environ.get('DSF', '1')))
    pg.set_content(page)
    vals = pg.evaluate("""(src) => { class DCLogic { constructor(){ this.props = {}; } }
        const C = new Function('DCLogic', src + '\\nreturn Component;')(DCLogic); return new C().renderVals(); }""", cls)
    extra = json.loads(os.environ.get('VALS', '{}'))
    vals.update(extra)
    def fill(s):
        return re.sub(r'\{\{(\w+)\}\}', lambda m: str(vals.get(m.group(1), m.group(0))), s)
    st, bd = fill(style), fill(body)
    left = set(re.findall(r'\{\{\w+\}\}', st + bd))
    pg.set_content('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;overflow:hidden}%s</style></head><body>%s</body></html>' % (st, bd))
    pg.wait_for_timeout(500)
    for t in TIMES:
        pg.evaluate("t=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000;}}", t)
        pg.wait_for_timeout(120)
        pg.screenshot(path='%s_%g.png' % (OUT, t))
    b.close()
print(os.path.basename(SRC), 'left holes:', left)
