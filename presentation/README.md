# Final presentation (12 minutes)

* `Kochi_Subsidence_Final_Presentation_253318.pptx`: the deck. Open it in PowerPoint and press F5.
* `Kochi_Subsidence_Final_Presentation_253318.pdf`: a backup copy. It has no animation, and the GIF shows its first frame only.

## Slides and timing (methodology first)

| # | Slide | Time | Clicks |
|---|---|---|---|
| 1 | Is Kochi Sinking? (title) | 0:20 | |
| 2 | Kochi is low, reclaimed and facing a rising sea | 1:00 | |
| 3 | Five steps from radar images to a map anyone can use | 1:00 | 5 (one per step) |
| 4 | Step 1: choosing the data, 26 dry-season images and 48 pairs | 1:00 | |
| 5 | Step 2: from radar phase to millimetres of movement | 1:15 | |
| 6 | Step 3: stacking 48 interferograms into a time series | 1:15 | |
| 7 | Step 4: from line of sight to vertical, and signal versus noise | 1:00 | |
| 8 | Results: where Kochi is sinking | 1:15 | |
| 9 | Results: year by year (animated) | 0:45 | |
| 10 | Step 5: is it real? Three independent checks | 1:00 | 3 (A, B, C) |
| 11 | Sharing it: the web and mobile portal | 1:15 | |
| 12 | What this project shows | 0:45 | |
| 13 | Thank you, questions | 0:10 | |

The speaker notes on every slide give a script with the time. `[Click]` in the notes marks where to click.

## Interactive parts

* **Workflow navigation:** on slide 3, each step's **Details ›** link jumps to its slide. Every step slide has a **↩ Workflow**
  button (top right) that jumps back. Both links work only in slideshow mode.
* **Click builds:**
  * Slide 3 reveals the five steps one at a time.
  * Slide 10 reveals the checks A, B and C one at a time.
  * Every slide fades in.
* **Animated map:** on slide 9, a GIF steps through the dry seasons 2017 to December 2024. It plays by itself in slideshow mode.
* **Native charts:** the year-by-year bars (slide 9) and the validation scatter (slide 10) are PowerPoint charts, so the data can
  be edited.
* **Live portal:** the five buttons on slide 11 open the GeoNode pages. Start GeoNode first with `START_GEONODE.bat`.

## Rebuilding

The deck is built from scripts in `build/`, using only the published data and the report figures:

1. `python build/make_ppt_figs.py <geonode_package> <kochi-subsidence> build/img` makes the figures and the GIF.
2. `node build/build_deck.js out.pptx` builds the deck. It needs `pptxgenjs`, `react`, `react-dom`, `react-icons` and `sharp`
   on `NODE_PATH`, and `PPTX_SKILL` pointing to the pptx skill folder, for its theme helper.
3. `python build/add_motion.py out.pptx` adds the fades and the click builds.

Checked on 2026-11-17 in PowerPoint:
* the file passes the pptx validator;
* all 13 slides were rendered and inspected;
* every slide has a transition;
* slide 3 has 5 click builds and slide 10 has 3;
* every hyperlink resolves.
