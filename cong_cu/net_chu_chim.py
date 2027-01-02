# -*- coding: utf-8 -*-
"""Xuất nét chữ Be Vietnam Pro đậm cho chữ chìm trên giấy bếp ra vagabond/chu_nen_net.py.

Chữ chìm nằm trong thẻ ảnh SVG nên không nạp được phông của trang: máy nào thiếu chữ Ư, Ẻ đậm thì mượn phông khác và chữ lệch nét.
Thêm nhãn mới ở chu_nen.py có chữ chưa xuất thì chạy lại: python3 cong_cu/net_chu_chim.py (cần fonttools, brotli)."""
import re
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
from vagabond import chu_nen as C  # noqa: E402


def main():
	phong = [TTFont(str(GOC / ("vagabond/public/fonts/ui/be-vietnam-pro-%s-700-normal.woff2" % w))) for w in ("latin", "vietnamese")]
	ra = []
	for chu in sorted(set("".join(C.NHAN.values()) + C.TP)):
		f = next(f for f in phong if ord(chu) in f.getBestCmap())
		ten, bo = f.getBestCmap()[ord(chu)], f.getGlyphSet()
		but = SVGPathPen(bo, ntos=lambda x: str(round(x)))
		bo[ten].draw(but)
		ra.append('\t"%s": (%d, "%s"),' % (chu, round(bo[ten].width), re.sub(r"\s+", " ", but.getCommands())))
	(GOC / "vagabond/chu_nen_net.py").write_text('# -*- coding: utf-8 -*-\n"""Tệp máy xuất bằng cong_cu/net_chu_chim.py, không sửa tay. Nét chữ Be Vietnam Pro đậm (giấy phép OFL 1.1,\n'
		'xem public/fonts/ui/GIAY-PHEP.md): chữ -> (bề ngang, nét vẽ), ô vuông 1000, trục y hướng lên."""\n\nCAO_HOA = %d\nNET = {\n%s\n}\n' % (phong[0]["OS/2"].sCapHeight, "\n".join(ra)))


if __name__ == "__main__":
	main()
