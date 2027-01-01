"""Dựng bộ phông giấy tờ A4 (Vagabond Giay) từ Inter Display 4.0, giấy phép OFL.

Rút về chữ Latin và tiếng Việt, đổi sang TrueType, đổi tên họ, đặt sẵn chữ số đều cột: wkhtmltopdf không đọc
được font-feature-settings và không chọn được nét Black trong cùng một họ.

	python3 vagabond/fonts/dung_phong_giay.py <thư mục chứa InterDisplay-*.otf>
"""
import os
import sys

from fontTools import subset
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

DAY = os.path.dirname(os.path.abspath(__file__))
BO = (("Regular", "Vagabond Giay", "Regular", 400), ("Bold", "Vagabond Giay", "Bold", 700),
	("Italic", "Vagabond Giay", "Italic", 400), ("Black", "Vagabond Giay Dam", "Regular", 400))
MA = [c for a, b in ((0x20, 0x7E), (0xA0, 0x17F), (0x1A0, 0x1B0), (0x300, 0x303), (0x309, 0x309), (0x323, 0x323), (0x1EA0, 0x1EF9)) for c in range(a, b + 1)]
MA += [0x20AB, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0xD7]


def sang_truetype(f):
	thu_tu, gs = f.getGlyphOrder(), f.getGlyphSet()
	glyf = newTable("glyf")
	glyf.glyphOrder, glyf.glyphs = thu_tu, {}
	for t in thu_tu:
		but = TTGlyphPen(None)
		gs[t].draw(Cu2QuPen(but, 1.0, reverse_direction=True))
		glyf.glyphs[t] = but.glyph()
	f["loca"], f["glyf"] = newTable("loca"), glyf
	del f["CFF "]
	if "VORG" in f:
		del f["VORG"]
	glyf.compile(f)
	mx = f["maxp"]
	mx.tableVersion = 0x00010000
	for k, v in dict(maxZones=1, maxTwilightPoints=0, maxStorage=0, maxFunctionDefs=0, maxInstructionDefs=0, maxStackElements=0,
			maxSizeOfInstructions=0, maxComponentElements=0, maxPoints=0, maxContours=0, maxCompositePoints=0, maxCompositeContours=0,
			maxComponentDepth=0).items():
		setattr(mx, k, v)
	f["head"].glyphDataFormat = 0
	hm = f["hmtx"]
	for t in thu_tu:
		hm[t] = (hm[t][0], getattr(glyf.glyphs[t], "xMin", 0) if glyf.glyphs[t].numberOfContours else 0)
	f["post"].formatType, f["post"].extraNames, f["post"].mapping = 2.0, [], {}
	f.sfntVersion = "\000\001\000\000"


def mot(nguon, kieu, ho, ten_kieu, do_dam):
	f = TTFont(os.path.join(nguon, "InterDisplay-%s.otf" % kieu))
	doi = {}
	for r in f["GSUB"].table.FeatureList.FeatureRecord:
		if r.FeatureTag == "tnum" and kieu != "Black":
			for i in r.Feature.LookupListIndex:
				for st in f["GSUB"].table.LookupList.Lookup[i].SubTable:
					doi.update(getattr(getattr(st, "ExtSubTable", st), "mapping", {}) or {})
	for b in f["cmap"].tables:
		for ma in list(b.cmap):
			if 0x30 <= ma <= 0x39 and b.cmap[ma] in doi:
				b.cmap[ma] = doi[b.cmap[ma]]
	o = subset.Options()
	o.layout_features, o.name_IDs, o.hinting = ["kern", "mark", "mkmk", "ccmp"], ["*"], False
	s = subset.Subsetter(o)
	s.populate(unicodes=MA)
	s.subset(f)
	sang_truetype(f)
	day_du = ho if ten_kieu == "Regular" else "%s %s" % (ho, ten_kieu)
	ps = "%s-%s" % (ho.replace(" ", ""), ten_kieu)
	giu = {n.nameID: n.toUnicode() for n in f["name"].names if n.nameID in (0, 13, 14)}
	f["name"].names = []
	for ma, chu in {**giu, 1: ho, 2: ten_kieu, 3: ps + ";4.0", 4: day_du, 5: "Version 4.000", 6: ps}.items():
		f["name"].setName(chu, ma, 3, 1, 0x409)
	os2 = f["OS/2"]
	os2.usWeightClass = do_dam
	os2.fsSelection = (os2.fsSelection & ~0x61) | {"Regular": 0x40, "Bold": 0x20, "Italic": 0x01}[ten_kieu]
	f["head"].macStyle = {"Regular": 0, "Bold": 1, "Italic": 2}[ten_kieu]
	ra = os.path.join(DAY, ps + ".ttf")
	f.save(ra)
	print(ps, os.path.getsize(ra), "chữ số đều cột" if doi else "")


if __name__ == "__main__":
	for bo in BO:
		mot(sys.argv[1], *bo)
