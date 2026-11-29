"""Add slide transitions (fade) to every slide, and click-by-click fade-in builds on chosen slides, by inserting standard
<p:transition> and <p:timing> XML. Shapes are found by the objectName given in build_deck.js.
Run: python add_motion.py deck.pptx   (rewrites the file in place)"""
import re, sys, zipfile, shutil, os

DECK = sys.argv[1]
BUILDS = {3: [f"step{i}_" for i in range(1, 6)], 10: [f"val{i}_" for i in range(3)]}  # slide -> one click per prefix
TRANSITION = '<p:transition spd="med"><p:fade/></p:transition>'


def timing(groups):
    """groups: list of lists of (spid, is_sp). One click per group; all shapes of a group fade in together."""
    nid = [2]

    def n():
        nid[0] += 1
        return nid[0]

    clicks, bld = [], []
    for g in groups:
        a, b = n(), n()
        effects = []
        for k, (spid, is_sp) in enumerate(g):
            c, d, e = n(), n(), n()
            node = "clickEffect" if k == 0 else "withEffect"
            effects.append(
                f'<p:par><p:cTn id="{c}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{node}">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                f'<p:set><p:cBhvr><p:cTn id="{d}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
                f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
                f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{e}" dur="500"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
                f'</p:childTnLst></p:cTn></p:par>')
            if is_sp:
                bld.append(f'<p:bldP spid="{spid}" grpId="0" animBg="1"/>')
        clicks.append(f'<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
                      f'<p:par><p:cTn id="{b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                      + "".join(effects) + '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            + "".join(clicks) +
            '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>' + "".join(bld) + '</p:bldLst></p:timing>')


tmp = DECK + ".tmp"
with zipfile.ZipFile(DECK) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        m = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", item.filename)
        if m:
            xml = data.decode("utf-8")
            assert "<p:transition" not in xml and "<p:timing" not in xml, f"{item.filename} already has motion"
            k = int(m.group(1))
            extra = TRANSITION
            if k in BUILDS:
                groups = []
                for pre in BUILDS[k]:
                    g = []
                    for sm in re.finditer(r'<p:(sp|pic)>\s*<p:nv(?:Sp|Pic)Pr>\s*<p:cNvPr id="(\d+)" name="(' + re.escape(pre) + r'[^"]*)"', xml):
                        g.append((sm.group(2), sm.group(1) == "sp"))
                    assert g, f"slide {k}: no shapes named {pre}*"
                    groups.append(g)
                extra += timing(groups)
                print(f"slide {k}: {len(groups)} click builds, shapes per click {[len(g) for g in groups]}")
            pos = xml.rfind("<p:extLst>") if xml.rfind("<p:extLst>") > xml.rfind("</p:clrMapOvr>") else -1
            xml = (xml[:pos] + extra + xml[pos:]) if pos > 0 else xml.replace("</p:sld>", extra + "</p:sld>")
            data = xml.encode("utf-8")
        zout.writestr(item, data)
shutil.move(tmp, DECK)
print("motion added:", DECK)
