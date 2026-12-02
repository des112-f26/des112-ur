# QR code for the live demo, as a crisp SVG (cream on night) and a PNG, checked by decoding it back
#   python3 make_qr.py <url> <out dir>
import sys, os, cv2, numpy as np
url, out = sys.argv[1], sys.argv[2]
p = cv2.QRCodeEncoder_Params(); p.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_M
img = cv2.QRCodeEncoder.create(p).encode(url)           # one pixel per module, with a quiet zone
n = img.shape[0]
q = 4                                                    # keep a 4-module quiet zone
dark = img < 128
ys, xs = np.where(dark)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
core = dark[y0:y1 + 1, x0:x1 + 1]
m = core.shape[0]
size = m + 2 * q
rects = ''.join('<rect x="%d" y="%d" width="1" height="1"/>' % (x + q, y + q) for y in range(m) for x in range(m) if core[y, x])
for name, fg, bg in (('qr-demo.svg', '#15140F', '#F3EEE3'),):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" shape-rendering="crispEdges">'
           '<rect width="%d" height="%d" fill="%s"/><g fill="%s">%s</g></svg>' % (size, size, size, size, bg, fg, rects))
    open(os.path.join(out, name), 'w').write(svg)
# a PNG too, and decode it to be sure it reads
big = np.kron(np.pad(~core, q, constant_values=True).astype(np.uint8) * 255, np.ones((16, 16), dtype=np.uint8))
cv2.imwrite(os.path.join(out, 'qr-demo.png'), big)
val, pts, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(os.path.join(out, 'qr-demo.png')))
print('modules', m, 'decodes to:', repr(val), 'OK' if val == url else 'MISMATCH')
