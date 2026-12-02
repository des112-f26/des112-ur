<p align="center"><img src="docs/assets/icon-1024.png" width="120" alt="Ur app icon: an open eye with an orbit of stories inside"></p>

# Ur

**Time as Culture.** Step through my eye into my soul, where twelve stories circle a Sámi drum sun: my people's assimilation, my parents' love, and me, born between two worlds.

*ur*: Norwegian for a clock. *ur-*: the first, as in *urfolk*, indigenous peoples.

- **Live demo:** https://des112-f26.github.io/des112-ur/app/
- **Documentation site:** https://des112-f26.github.io/des112-ur/
- **Screen recording:** [docs/assets/ur-demo.mp4](docs/assets/ur-demo.mp4)

DES 112 UI/UX/AI, Fall 2026 · Final project by Josefine

## What it is

What if time is not only something we experience, but something we inherit? Ur is an interactive storytelling experience about time, cultural heritage and identity, based on my own life.

It begins with an illustration of me. You move closer and enter through my eye into a visual representation of my soul: a circular system of twelve stories around a Sámi drum sun, where different moments in time can coexist. The stories begin with the forced assimilation of the Sámi people, my Indigenous heritage; move into my parents' love story (my father is Sámi, my mother comes from a Norwegian upper-class background); and end with me, born into a cultural history I did not choose.

You can speed the stories up or hold them still. The hard stories are heavy to drag through, while the love stories move freely, and northern lights pour out in the story's colours while time moves. The sun is my father and the Earth is my mother; they are not together anymore, which is why they are not connected. The sun is white because it should not be in focus: the stories are the most important part. At the end you return to the same portrait, with a deeper understanding of the history inside it.

I designed it for half-Sámi people like me, but also for other people who come from a multicultural background where the cultures don't share the same values, and for people in general who feel torn between who they are and who they have to perform as.

The design draws on five interviews about how people experience time, four with my family and one with my friend Sofie, and on sources about the Sámi drum, Sámi myths, the Lule Sámi language and Sámi poetry (see Credits).

## How to use it

1. Watch my eye open, or tap anywhere to skip.
2. Tap a small circle to spool time to that story.
3. Drag the Earth round the sun to wind time back and forth.
4. Drag the Moon round the Earth to fine-tune (one turn is one story).
5. Tap the sun to go back out to my face.

Keyboard: Tab to the story circles and press Enter; Escape skips the way in. The app respects *reduce motion* and can be added to a phone's home screen.

## Tools

- **Claude and Claude Design:** the app was designed by prompting on a Claude Design canvas (the boards are in [`src/design`](src/design)).
- **SVG, CSS animation and vanilla JavaScript:** no frameworks, no build step for the site itself.
- **Python and Playwright:** the scripts in [`src/build`](src/build) generate the app from the boards, export the static site, and render the icon, screen recording and stills.
- **GitHub Pages:** hosting, from the `docs/` folder.

## How I used AI

<!-- DRAFT: check this matches how you worked, and add your own reflection. -->
I made Ur by talking to Claude on a Claude Design canvas, in Norwegian and English. Every version came from a prompt, and I steered each one by looking at the result and asking again: twelve stories round the sun, colours for each story's feeling, heavy stories that are hard to drag through, northern lights in the story's colour, and the way in through my eye. Claude wrote the SVG drawings, the CSS animation and the JavaScript for dragging, exported the web app, drew the identity explorations and built the documentation site from my texts. The story, the interviews, the research and the choices are mine. The key prompts are on the documentation site, under Process.

It was good at aesthetics when it was given references. Sometimes I had to draw my ideas as well as prompt, to give a clearer picture. I decided the whole personality of the app: the way things moved toward each other and the relationships between the elements, down to the detail.

## Next steps

I would play with three ideas: where the clock starts; a visual for the start and the end, or whether it is eternal; and letting you drag the line between the stories, to show that time is flexible.

## Credits

- **Interviews:** my grandmother, my dad, my sister Lotte, my mom and my friend Sofie.
- **My face:** drawn from a photo of me.
- **Main inspiration:** *Runebomme*, illustration by O. H. de Lode for [Knud Leem](https://no.wikipedia.org/wiki/Knud_Leem)'s *Beskrivelse over Finmarkens Lapper, deres Tungemaal, Levemaade og forrige Afgudsdyrkelse* (1767).
- **Sources:** [Sámi drum](https://en.wikipedia.org/wiki/S%C3%A1mi_drum) (Wikipedia); [Runebomme – samiske trommer](https://snl.no/runebomme_-_samiske_trommer) and [Lulesamisk](https://snl.no/lulesamisk) (Store norske leksikon); [Samiske trommesymboler](https://sjamanforbundet.no/artikler/samiske-trommesymboler) (Sjamanistisk Forbund); [Samiske mytiske fortellinger](https://samiskeveivisere.no/article/samiske-mytiske-fortellinger/), Harald Gaski (Samiske veivisere); [The Sámi Narrative](https://wheretheleavesfall.com/stories/the-sami-narrative), Anna Souter (Where the Leaves Fall); [Ildstedene synger](https://www.norgeshistorie.no/kilder/oljealder-og-overflod/K1910-Ildstedene-synger.html) (Norgeshistorie).
- **Poems:** Paulus Utsi, "Mitt land" and "Så lenge" (1974), from *Ildstedene synger*, edited and translated by Laila Stien (1984).
- **Type:** Ur Rune, a heading alphabet drawn for this project from runes and the figures on Sámi drums (`src/build/runefont.py`); Figtree (documentation site text); Crimson Text (wordmark); both SIL Open Font License.
- **Are.na board:** [Running out of time](https://www.are.na/ui-ux-uc-davis-v4s7pns60my/running-out-of-time-josefine)

*Culture is complex, but love shouldn't be.*

## What is in this repository

```
docs/                  everything GitHub Pages serves
  index.html           the documentation site
  app/                 the working demo (index.html, css/, js/, icons/, manifest)
  assets/              icon, wordmark, identity explorations, screen recording, stills, QR code,
                       process images, and folders for Are.na pictures and sketches
src/
  design/project/      the Claude Design boards Ur was made on (Orbit.dc.html is the app)
  build/               the scripts that build the app and its media (see src/README.md)
```

## Run it locally

```
cd docs
python3 -m http.server 8000
```

Then open http://localhost:8000 (the site) or http://localhost:8000/app/ (the demo).

## Publish

In the repository's **Settings → Pages**, choose **Deploy from a branch**, branch `main`, folder `/docs`. The site appears at https://des112-f26.github.io/des112-ur/ after a minute or two.
