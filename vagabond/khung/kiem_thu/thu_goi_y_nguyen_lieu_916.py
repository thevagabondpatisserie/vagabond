# -*- coding: utf-8 -*-
"""v916 Gợi ý nguyên liệu cho phiếu Đề xuất công thức (anh Việt 19/12/2026).

Bếp chụp sổ "Kem Gạo Rang": dòng "Whip" máy gợi ý Cây đánh trứng, "Gel" gợi ý Túi đá gel,
Túi gel giữ nhiệt. Anh Việt chốt LUẬT LÕI: công thức chỉ gồm nguyên liệu và bán thành phẩm,
không bao giờ công cụ dụng cụ; Bếp ghi "Gel" là gelatin. Ba việc:
1. Một nguồn nhóm được vào công thức (máy chủ và màn khớp nhau), bao bì chỉ ở thành phần của
   bánh thành phẩm.
2. Chữ tắt của Bếp (Whip, Gel, White-C, Mas) tìm theo tên đầy đủ.
3. Máy nhớ mã Bếp đã chọn cho đúng chữ viết từ các phiếu đã gửi.

Lọc theo nhóm chạy bằng SQL nên chốt ở ca bench (kiem_that/thu_goi_y_nguyen_lieu_916).
Dữ liệu dưới đây là GIẢ cùng dạng.
"""

import json
import os
import re

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import de_xuat_cong_thuc as dx  # noqa: E402
from vagabond import doc_so_cong_thuc as x  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BEP = os.path.join(GOC, "public", "js", "bep")

# Ứng viên SAU khi máy chủ đã lọc nhóm (nguyên liệu, bán thành phẩm).
NL = [
	{"ma": "NVLT91001", "ten": "Whipping cream Gia Lập 35%", "dvt": "Ml"},
	{"ma": "NVLT91002", "ten": "Gelatin lá Gia Lập", "dvt": "Gram"},
	{"ma": "NVLT91003", "ten": "Chocolate trắng, White Chocolate 30%, Gia Lập", "dvt": "Gram"},
	{"ma": "NVLT91004", "ten": "Mascarpone Gia Lập", "dvt": "Gram"},
	{"ma": "BTPB91005", "ten": "BTP Raspberry gel", "dvt": "Gram"},
	{"ma": "NVLT91006", "ten": "Gạo rang Gia Lập", "dvt": "Gram"},
	{"ma": "BTPB91009", "ten": "BTP Gel mass Gia Lập", "dvt": "Gram"},
]
# Công cụ dụng cụ: nếu lọc nhóm hỏng mà lọt vào, phép xếp chữ cũng không được đưa lên.
CCDC = [
	{"ma": "CCDC91101", "ten": "Cây đánh trứng 45cm, Whip Light", "dvt": "Cái"},
	{"ma": "CCDC91102", "ten": "Túi đá gel", "dvt": "Cái"},
	{"ma": "CCDC91103", "ten": "Túi gel giữ nhiệt", "dvt": "Cái"},
]


def tim(viet):
	return dx.xep_nhieu_cach(dx.mo_rong(viet), NL, toi_da=8)


@ca("v916: chữ tắt của Bếp đổi sang tên đầy đủ, chỉ khi cả tên viết là chữ tắt")
def _mo_rong():
	la("Whip là whipping cream", dx.mo_rong("Whip")[0], "whipping cream")
	la("Gel là gel mass (Bếp xác nhận 19/12: gelatin 1 : 5 nước)", dx.mo_rong("Gel")[0], "gel mass")
	la("White C, WhiteC cũng là white chocolate", (dx.mo_rong("White C")[0], dx.mo_rong("WhiteC")[0]), ("white chocolate", "white chocolate"))
	la("White-C là white chocolate", dx.mo_rong("White-C")[0], "white chocolate")
	la("Mas là mascarpone", dx.mo_rong("Mas"), ["mascarpone"])
	la("Raspberry gel giữ nguyên (gel là món, không phải gelatin)", dx.mo_rong("Raspberry gel"), ["Raspberry gel"])
	la("tên thường giữ nguyên", dx.mo_rong("Gạo rang"), ["Gạo rang"])


@ca("v916: sổ Kem Gạo Rang: Whip, Gel, White-C, Mas khớp nguyên liệu, không ra cây đánh trứng hay túi đá gel")
def _so_kem_gao_rang():
	for viet, ma in (("Whip", "NVLT91001"), ("Gel", "BTPB91009"), ("White-C", "NVLT91003"), ("Mas", "NVLT91004"), ("Gạo rang", "NVLT91006")):
		la("%s tự khớp" % viet, x.khop_ma(viet, tim(viet))["ma"], ma)
	# Lọc nhóm ở máy chủ hỏng mà công cụ lọt vào: chữ tắt vẫn không kéo công cụ lên.
	k = x.khop_ma("Gel", dx.xep_nhieu_cach(dx.mo_rong("Gel"), NL + CCDC))
	la("Gel không gợi ý túi đá gel", [u["ma"] for u in k["chon"] if u["ma"].startswith("CCDC")], [])
	la("Gel vẫn khớp gel mass", k["ma"], "BTPB91009")
	k = x.khop_ma("Whip", dx.xep_nhieu_cach(dx.mo_rong("Whip"), NL + CCDC))
	la("Whip không ra cây đánh trứng", (k["ma"], [u["ma"] for u in k["chon"]]), ("NVLT91001", []))


@ca("v916: máy nhớ mã Bếp đã chọn: 2 phiếu cùng mã thì tự khớp, 1 phiếu hay lệch thì đứng đầu gợi ý")
def _hoc():
	def phieu(viet, ma, o_con=True):
		y = {"viet": viet, "ten": "x", "ma": ma, "sl": 10, "dvt": "Gram"}
		if o_con:
			return json.dumps({"sizes": [], "dong": [{"id": "s0", "ten": "Kem", "con": {"me": 0, "dong": [y]}}]})
		return json.dumps({"sizes": [], "dong": [dict(y, id="s0")]})
	hoc = x.hoc_lua_chon([phieu("Bông icing", "NVLT91007"), phieu("bông  icing", "NVLT91007", False), "hỏng{",
		phieu("Nors", "NVLT91004"), phieu("Dài", "NVLT91008"), phieu("Dài", "NVLT91009")])
	la("đếm theo chữ bỏ dấu, mỗi phiếu một lần", hoc["bong icing"], {"NVLT91007": 2})
	la("phiếu hỏng bị bỏ qua, chữ lệch giữ cả hai", hoc["dai"], {"NVLT91008": 1, "NVLT91009": 1})
	cho = json.dumps({"dong": [{"id": "s0", "con": {"dong": [{"viet": "Gel", "ma": "NVLT91002", "can_chon": 1}]}}]})
	la("dòng còn chờ chọn không học", x.hoc_lua_chon([cho]), {})

	dg = {"ma": "NVLT91007", "ten": "Đường icing Gia Lập", "dvt": "Gram"}
	k = x.khop_ma("Bông icing", [dict(dg, hoc=2)] + tim("Bông icing"))
	la("2 phiếu cùng mã: tự khớp", k, {"ma": "NVLT91007", "chon": []})
	k = x.khop_ma("Bông icing", [dict(dg, hoc=2)], chac=False)
	la("AI đọc không rõ: không tự khớp, mã đã học đứng đầu", (k["ma"], [u["ma"] for u in k["chon"]]), ("", ["NVLT91007"]))
	k = x.khop_ma("Gel", [dict(NL[4], hoc=1)] + tim("Gel"))
	la("1 phiếu: chưa tự khớp, mã đã học đứng đầu", (k["ma"], [u["ma"] for u in k["chon"]][:2]), ("", ["BTPB91005", "BTPB91009"]))
	k = x.khop_ma("Dài", [dict(NL[0], hoc=3), dict(NL[1], hoc=3)])
	la("Bếp từng chọn hai mã khác nhau: để chọn", (k["ma"], len(k["chon"])), ("", 2))


@ca("v916: dựng phiếu từ sổ: mã đã học tự điền dòng vàng thành xanh")
def _dung_nhap():
	kq = {"ten_banh": "", "cong_thuc": [{"ten": "Kem Gạo Rang", "me": 1052, "cot": [], "dong": [
		{"viet": "Whip", "sl": 400.0, "dvt": "", "sl_cot": [], "chac": True},
		{"viet": "Gel", "sl": 76.0, "dvt": "", "sl_cot": [], "chac": True},
		{"viet": "Bông icing", "sl": 30.0, "dvt": "", "sl_cot": [], "chac": True}]}]}
	dg = {"ma": "NVLT91007", "ten": "Đường icing Gia Lập", "dvt": "Gram", "hoc": 2}
	d = x.dung_nhap(kq, lambda viet: ([dg] if viet == "Bông icing" else []) + tim(viet))
	con = d["dong"][0]["con"]["dong"]
	la("mã từng dòng", [y.get("ma") for y in con], ["NVLT91001", "BTPB91009", "NVLT91007"])
	la("không dòng nào chờ chọn", [y.get("can_chon") for y in con], [None, None, None])


@ca("v916 luật lõi: màn và máy chủ cùng một danh sách nhóm; không màn công thức nào còn chọn từ cả nhánh Mua vào")
def _mot_nguon():
	with open(os.path.join(BEP, "72-de-xuat-cong-thuc.js"), encoding="utf-8") as f:
		js = f.read()

	def ds(ten):
		m = re.search(r"var %s = \[([^\]]*)\];" % ten, js)
		return re.findall(r"'([^']*)'", m.group(1)) if m else None
	la("nhóm nguyên liệu khớp", ds("DX_NHOM_NL"), list(dx.NHOM_NL_CONG_THUC))
	la("nhóm bao bì khớp", ds("DX_NHOM_BAO_BI"), list(dx.NHOM_BAO_BI))
	for n in ("Công cụ Dụng cụ", "Công cụ dụng cụ Sonneto", "Tài sản Cố định", "Văn phòng phẩm", "Dịch vụ", "CCDC dùng ngay"):
		dung("%s không vào công thức" % n, n not in dx.NHOM_NL_CONG_THUC + dx.NHOM_BAO_BI)
	for ten in ("26-cong-thuc.js", "72-de-xuat-cong-thuc.js"):
		with open(os.path.join(BEP, ten), encoding="utf-8") as f:
			s = f.read()
		la("%s: số chỗ chọn mã từ cả nhánh Mua vào" % ten, len(re.findall(r"leavesUnder\(\[\s*'Mua vào'", s)), 0)


@ca("v916 anh Việt: chỉ gợi ý nguyên liệu còn mua (180 ngày); bán thành phẩm luôn giữ; cùng điểm thì mua gần đứng trước")
def _mua_gan():
	import datetime
	nay = datetime.date(2026, 12, 19)
	xep = [{"ma": "CHOC-A", "ten": "Chocolate trắng A", "diem": 2, "nvl": True},
		{"ma": "CHOC-B", "ten": "Chocolate trắng Bé", "diem": 2, "nvl": True},
		{"ma": "CHOC-C", "ten": "Chocolate trắng C", "diem": 2, "nvl": True},
		{"ma": "BTP-G", "ten": "BTP White chocolate ganache", "diem": 2, "nvl": False}]
	mua = {"CHOC-A": datetime.date(2026, 3, 1), "CHOC-B": datetime.date(2026, 12, 1), "CHOC-C": datetime.date(2026, 6, 22)}
	r = dx.uu_tien_mua(xep, mua, nay)
	la("bỏ mã mua lần cuối quá 180 ngày; mua gần đứng trước; BTP giữ", [u["ma"] for u in r], ["CHOC-B", "CHOC-C", "BTP-G"])
	la("đúng 180 ngày vẫn tính là gần", [u["ma"] for u in dx.uu_tien_mua(xep[2:3], {"CHOC-C": datetime.date(2026, 6, 22)}, nay)], ["CHOC-C"])
	r = dx.uu_tien_mua(xep[:1], mua, nay)
	la("không mã nào còn mua: vẫn gợi ý (không để Bếp trắng tay)", [u["ma"] for u in r], ["CHOC-A"])
	r = dx.uu_tien_mua([dict(xep[0], diem=3)] + xep[1:2], mua, nay)
	la("mã khớp nhiều chữ hơn mà lâu không mua vẫn bị bỏ", [u["ma"] for u in r], ["CHOC-B"])
	k = x.khop_ma("White-C", dx.xep_nhieu_cach(dx.mo_rong("White-C"), dx.uu_tien_mua(
		[dict(u, diem=1, nvl=True) for u in ({"ma": "W1", "ten": "White chocolate 30% Hãng Một"}, {"ma": "W2", "ten": "White chocolate 28% Hãng Hai"})],
		{"W2": datetime.date(2026, 12, 10)}, nay)))
	la("chocolate hãng cũ đứt hàng: chỉ còn hãng đang mua, tự khớp", k["ma"], "W2")
