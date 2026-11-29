"""Add a 'Ground check' slide (Kumbalangi imagery of the at-or-below-0 m pixels) after slide 10 of the final deck,
reusing the card style of slide 10. Usage: python add_ground_check_slide.py <pptx> <kumbalangi png> <work dir>"""
import copy, os, sys
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Inches

PPTX, IMG, WORK = sys.argv[1:4]
os.makedirs(WORK, exist_ok=True)

# crop the figure to the map itself (drop the matplotlib title and footer: the slide has its own)
a = np.asarray(Image.open(IMG).convert("L"))
dark = a < 235
rows = np.nonzero(dark.mean(1) > 0.6)[0]; cols = np.nonzero(dark.mean(0) > 0.6)[0]
crop = Image.open(IMG).crop((cols.min(), rows.min(), cols.max() + 1, rows.max() + 1))
map_png = os.path.join(WORK, "kumbalangi_map_for_slide.png"); crop.save(map_png)

prs = Presentation(PPTX)
src = prs.slides[9]                                   # slide 10: "Is it real? Three independent checks"
assert "Is it real" in "".join(sh.text_frame.text for sh in src.shapes if sh.has_text_frame)
new = prs.slides.add_slide(src.slide_layout)
for ph in list(new.placeholders):                     # start empty, then copy the header and cards from slide 10
    ph._element.getparent().remove(ph._element)
by = {sh.name: sh for sh in src.shapes}
tree = new.shapes._spTree


def clone(name, dx=0, dy=0):
    el = copy.deepcopy(by[name]._element)
    tree.append(el)
    sh = new.shapes[-1]
    sh.left, sh.top = sh.left + dx, sh.top + dy
    return sh


def set_text(sh, text):
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    r0 = p0.runs[0]
    for r in p0.runs[1:]:
        r._r.getparent().remove(r._r)
    r0.text = text


hdr = [sh for sh in src.shapes if sh.is_placeholder and sh.has_text_frame]
kicker = [s for s in hdr if "STEP 5" in s.text_frame.text][0]
title = [s for s in hdr if "Is it real" in s.text_frame.text][0]
for sh, txt in ((kicker, "VALIDATION  ·  GROUND CHECK"), (title, "Ground check: the lowest pixels on today's satellite image")):
    el = copy.deepcopy(sh._element); tree.append(el); set_text(new.shapes[-1], txt)
slno = [s for s in src.shapes if s.name.startswith("Slide Number")][0]
tree.append(copy.deepcopy(slno._element))

# picture on the left, same top and height as the cards block of slide 10
top, height = Inches(1.6), Inches(5.0)
w = int(height * crop.size[0] / crop.size[1])
new.shapes.add_picture(map_png, Inches(0.6), top, width=w, height=height).name = "ground_check_map"
dx = Inches(0.6) + w + Inches(0.38) - by["val0_card"].left
cards = [
    ("1", "57 pixels at or below 0 m (DeltaDTM)",
     "36 in the focus area; 17 together at Kumbalangi, −0.02 to −0.56 m. In the projection they are already at sea level in 2025."),
    ("2", "What today's imagery shows",
     "Esri World Imagery (Vantor, 28 Jan 2026, 0.34 m): the Kumbalangi squares sit on water-filled ponds and bunded fish and prawn farms at the backwater edge."),
    ("3", "What it confirms, and what it does not",
     "It supports the ground heights used in the projection. A photo cannot show millimetres per year, so it is not a check of the sinking rate."),
]
for i, (num, t, body) in enumerate(cards):
    clone(f"val{i}_card", dx)
    set_text(clone(f"val{i}_num", dx), num)
    set_text(clone(f"val{i}_title", dx), t)
    set_text(clone(f"val{i}_text", dx), body)
cap = clone("Text 15", -by["Text 15"].left + Inches(0.6))
cap.width = w
cap.top = top + height + Inches(0.04)
set_text(cap, "Yellow squares: 80 m pixels at or below 0 m (label = height). Imagery © Esri, Vantor.")

# move the new slide to position 11 (right after slide 10)
ids = prs.slides._sldIdLst
el = ids[-1]; ids.remove(el); ids.insert(10, el)
prs.save(PPTX)
print("slides now:", len(prs.slides), "| picture", round(w / 914400, 2), "x", round(height / 914400, 2), "in | cards start at",
      round((by["val0_card"].left + dx) / 914400, 2), "in")
