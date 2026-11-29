"""Slide 10 'Is it real?': add the ground check as card D, the original airport figure (map panel, unchanged colours) and
the Kumbalangi ground-check image; then remove the separate ground-check slide.
Usage: python update_slide10_validation.py <pptx> <fig_B_airport png> <kumbalangi_map_for_slide png> <work dir>"""
import copy, os, sys
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt

PPTX, AIR, KUM, WORK = sys.argv[1:5]

# original airport figure, map panel with its colour bar (crop only, colours unchanged)
im = Image.open(AIR)
sx, sy = im.size[0] / 2000, im.size[1] / 1250                  # crop box measured on a 2000 x 1250 view
air = im.crop((int(30 * sx), int(140 * sy), int(955 * sx), int(1222 * sy)))
air_png = os.path.join(WORK, "airport_map_original_crop.png"); air.save(air_png)

prs = Presentation(PPTX)
slides = list(prs.slides)
s = [x for x in slides if any(sh.has_text_frame and "Is it real" in sh.text_frame.text for sh in x.shapes)][0]
by = {sh.name: sh for sh in s.shapes}
tree = s.shapes._spTree
next_id = max(int(e.get("id")) for e in tree.xpath(".//p:cNvPr")) + 1


def set_text(sh, text, size=None):
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    for r in p0.runs[1:]:
        r._r.getparent().remove(r._r)
    p0.runs[0].text = text
    if size:
        p0.runs[0].font.size = Pt(size)


def place(sh, x, y, w=None, h=None):
    sh.left, sh.top = Inches(x), Inches(y)
    if w is not None:
        sh.width = Inches(w)
    if h is not None:
        sh.height = Inches(h)


def clone(name):
    global next_id
    el = copy.deepcopy(by[name]._element)
    for c in el.xpath(".//p:cNvPr"):
        c.set("id", str(next_id)); c.set("name", c.get("name").replace("val2", "val3")); next_id += 1
    tree.append(el)
    return s.shapes[-1]


title = [sh for sh in s.shapes if sh.is_placeholder and sh.has_text_frame and "Is it real" in sh.text_frame.text][0]
set_text(title, "Is it real? Three independent checks and a ground check")

# card D, cloned from card C
d = {k: clone(f"val2_{k}") for k in ("card", "num", "title", "text")}
set_text(d["num"], "D")
set_text(d["title"], "Ground check on today's satellite image")
set_text(d["text"], "The 57 pixels that DeltaDTM puts at or below 0 m fall on ponds and bunded fish farms at Kumbalangi "
                    "(Esri imagery, 28 Jan 2026). It supports the ground heights, not the sinking rates.")

# four cards on the left: x 0.6, width 6.0, height 1.2
for i, key in enumerate(["val0", "val1", "val2", None]):
    y = 1.5 + i * 1.3
    card = by[f"{key}_card"] if key else d["card"]
    num = by[f"{key}_num"] if key else d["num"]
    ttl = by[f"{key}_title"] if key else d["title"]
    txt = by[f"{key}_text"] if key else d["text"]
    place(card, 0.6, y, 6.0, 1.2)
    place(num, 0.8, y + 0.18)
    place(ttl, 1.55, y + 0.1, 4.9, 0.36)
    place(txt, 1.55, y + 0.44, 4.9, 0.74)
    for p in txt.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(12)

# right: chart A on top, then the airport map (B) and the ground check (D)
place(by["val_chart"], 6.85, 1.45, 5.88, 2.35)
cap = by["Text 15"]
place(cap, 6.85, 3.8, 5.88, 0.3)
set_text(cap, "A · 15 named areas, one point each: the two independent image sets agree (r = 0.99).", 11)
H, Y = 2.45, 4.2
wa = H * air.size[0] / air.size[1]
pa = s.shapes.add_picture(air_png, Inches(6.85), Inches(Y), height=Inches(H)); pa.name = "val_airport_map"
kw = Image.open(KUM).size
wk = H * kw[0] / kw[1]
pk = s.shapes.add_picture(KUM, Inches(6.85 + wa + 0.25), Inches(Y), height=Inches(H)); pk.name = "val_ground_check"
note = s.shapes.add_textbox(Inches(6.85), Inches(Y + H + 0.02), Inches(5.88), Inches(0.36)); note.name = "val_note"
tf = note.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run()
r.text = ("B · airport 2016–17, original figure: the full range is shown, including apparent rising, so it can be compared "
          "with Pooja et al. (2021).  D · Kumbalangi, pixels at or below 0 m.")
r.font.size = Pt(9.5)
try:
    r.font.color.rgb = cap.text_frame.paragraphs[0].runs[0].font.color.rgb
except Exception:
    pass

# remove the separate ground-check slide
ids = prs.slides._sldIdLst
for sid, sl in zip(list(ids), list(prs.slides)):
    if any(sh.has_text_frame and "Ground check: the lowest pixels" in sh.text_frame.text for sh in sl.shapes):
        prs.part.drop_rel(sid.rId); ids.remove(sid)
prs.save(PPTX)
print("slides:", len(prs.slides), "| airport", round(wa, 2), "in wide | ground check", round(wk, 2), "in wide | right edge",
      round(6.85 + wa + 0.25 + wk, 2))
