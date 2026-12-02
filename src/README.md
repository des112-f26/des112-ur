# Source

## design/project

The boards from the Claude Design canvas "Two Faces Talking", where Ur was designed. Each `.dc.html` file is one artboard:

| File | Board |
|---|---|
| `Main.dc.html` | The Past & The Future (version 1) |
| `Abstract.dc.html` | Abstract conversation |
| `Drum.dc.html` | Drum storytelling |
| `Books.dc.html` | Two books |
| `Calendars.dc.html` | Two calendars |
| `Wordless.dc.html` | Wordless story |
| `Orbit.dc.html` | The orbit: the app itself |

They need the canvas's runtime to play; `build/render_board.py` renders a still of one without it.

## build

| Script | What it does |
|---|---|
| `clock.py` | Generates `Orbit.dc.html`: the drum sun, the twelve stories, the Earth, the Moon, the northern lights and the timing. Run `python3 clock.py ../design` (it also runs `intro_face.py` and `intro_head.py`, the face and the way in through her eye). |
| `export_site.py` | Turns the board into the static web app: `SITE_NAME=Ur python3 export_site.py ../design/project/Orbit.dc.html ../../docs/app` |
| `site_src/orbit.js` | The app's interactions: dragging the Earth, Moon and sun, the weight of each story, tapping a story, the way in and out. |
| `identity.py` | Draws the wordmark and icon explorations, the final icon and wordmark, and the app's icon set: `python3 identity.py ../../docs/app ../../docs/assets` |
| `record.py` | Renders the screen recording frame by frame (then `ffmpeg -framerate 30 -i frames/f%05d.jpg -c:v libx264 -pix_fmt yuv420p ur-demo.mp4`). |
| `stills.py` | Sharp stills, the phone view, the video poster and the social image for the site. |
| `runefont.py` | Draws Ur Rune, the heading alphabet: straight broad-pen strokes like runes and drum figures. `python3 runefont.py ../../docs/assets/fonts/ur-rune.ttf ../../docs/assets/fonts/ur-rune.woff` |
| `make_qr.py` | The QR code for the live demo, checked by decoding it back. |
| `render_board.py` | A still of an earlier board, for the process images. |

The scripts need Python 3 with Playwright (Chromium), Pillow, fontTools and OpenCV.
