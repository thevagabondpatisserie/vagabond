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

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import de_xuat_cong_thuc as dx  # noqa: E402
from vagabond import doc_so_cong_thuc as x  # noqa: E402
from vagabond import ky_hieu_bep as kh  # noqa: E402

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


@ca("v916 Ký hiệu viết tắt: cặp chữ viết, mã trong phiếu; phiếu gửi lại không đếm trùng; đầu vào Thêm ký hiệu")
def _ky_hieu_vao():
	def phieu(viet, ma, o_con=True):
		y = {"viet": viet, "ten": "x", "ma": ma, "sl": 10, "dvt": "Gram"}
		if o_con:
			return json.dumps({"sizes": [], "dong": [{"id": "s0", "ten": "Kem", "con": {"me": 0, "dong": [y, dict(y)]}}]})
		return json.dumps({"sizes": [], "dong": [dict(y, id="s0")]})
	la("cặp trong công thức con, mỗi cặp một lần", kh.cap_trong_phieu(phieu("Bông icing", "NVLT91007")), [("bong icing", "Bông icing", "NVLT91007")])
	la("cặp ở dòng thành phần", kh.cap_trong_phieu(phieu("Mas", "NVLT91004", False)), [("mas", "Mas", "NVLT91004")])
	la("phiếu hỏng: không cặp nào", kh.cap_trong_phieu("hỏng{"), [])
	cho = json.dumps({"dong": [{"id": "s0", "con": {"dong": [{"viet": "Gel", "ma": "NVLT91002", "can_chon": 1}]}}]})
	la("dòng còn chờ chọn không ghi nhớ", kh.cap_trong_phieu(cho), [])
	la("phiếu mới thêm vào", kh.them_phieu('["DXCT-1"]', "DXCT-2"), ["DXCT-1", "DXCT-2"])
	la("phiếu trả lại rồi gửi lần nữa không đếm trùng", kh.them_phieu('["DXCT-1"]', "DXCT-1"), ["DXCT-1"])
	la("ô phiếu hỏng thì bắt đầu lại", kh.them_phieu("x", "DXCT-3"), ["DXCT-3"])
	la("cùng cặp cùng tên bản ghi (hai người thêm cùng lúc không ra hai dòng)", kh.ten_ban_ghi("whip", "A"), kh.ten_ban_ghi("whip", "A"))
	dung("khác mã khác tên", kh.ten_ban_ghi("whip", "A") != kh.ten_ban_ghi("whip", "B"))
	la("White-C và white c cùng khoá", kh.khoa("White-C"), kh.khoa("white  C"))
	nem("thiếu chữ viết", lambda: kh.kiem_them("  ", "A"), ValueError)
	nem("vừa mã vừa tên đầy đủ", lambda: kh.kiem_them("Whip", "A", "whipping cream"), ValueError)
	nem("không mã không tên", lambda: kh.kiem_them("Whip"), ValueError)
	nem("chữ viết dài quá", lambda: kh.kiem_them("x" * 41, "A"), ValueError)
	la("đầu vào sạch", kh.kiem_them(" Nors ", None, " mascarpone "), {"viet": "Nors", "khoa": "nors", "ma": "", "ten_day": "mascarpone"})


@ca("v916 Ký hiệu viết tắt: bảng tra cho máy (Bếp thêm khớp luôn, máy nhớ đếm phiếu, tắt thì bỏ) và danh sách trên màn")
def _ky_hieu_tra():
	rows = [
		{"name": "KH-1", "khoa": "bong icing", "viet": "Bông icing", "nguon": kh.NGUON_BEP, "ma": "NVLT91007", "ten_day": "", "so_phieu": 0, "tat": 0},
		{"name": "KH-2", "khoa": "nors", "viet": "Nors", "nguon": kh.NGUON_BEP, "ma": "", "ten_day": "mascarpone", "so_phieu": 0, "tat": 0},
		{"name": "KH-3", "khoa": "dai", "viet": "Dài", "nguon": kh.NGUON_MAY, "ma": "NVLT91008", "ten_day": "", "so_phieu": 1, "tat": 0},
		{"name": "KH-4", "khoa": "whip", "viet": "Whip", "nguon": kh.NGUON_MAY, "ma": "CCDC91101", "ten_day": "", "so_phieu": 3, "tat": 1},
		{"name": "KH-5", "khoa": "cc", "viet": "cc", "nguon": kh.NGUON_CO_SAN, "ma": "", "ten_day": "", "so_phieu": 0, "tat": 1},
	]
	td = kh.tu_dien(rows)
	la("Bếp thêm mã: điểm đủ để khớp luôn", td["ma"]["bong icing"], {"NVLT91007": kh.HOC_CHAC})
	la("máy nhớ 1 phiếu: điểm 1", td["ma"]["dai"], {"NVLT91008": 1})
	dung("dòng máy nhớ đã tắt không tính", "whip" not in td["ma"])
	la("Bếp thêm tên đầy đủ", kh.cach_cua(td, "NORS"), ["mascarpone"])
	la("chữ có sẵn vẫn có", kh.cach_cua(td, "Whip")[0], "whipping cream")
	la("chữ có sẵn đã tắt thì thôi đổi", kh.cach_cua(td, "CC"), ["CC"])
	la("chữ lạ giữ nguyên", kh.cach_cua(td, "Gạo rang"), ["Gạo rang"])
	ds = kh.gop_man(rows, {"NVLT91007": "Đường icing Gia Lập"})
	la("dòng có tên mã", [x["ten_ma"] for x in ds if x["name"] == "KH-1"], ["Đường icing Gia Lập"])
	dung("chữ có sẵn chưa có dòng vẫn hiện để tắt được", any(x["khoa"] == "whip" and x["nguon"] == kh.NGUON_CO_SAN for x in ds))
	dung("chữ có sẵn đã có dòng tắt thì không hiện bản thứ hai", sum(1 for x in ds if x["khoa"] == "cc") == 1)
	kq = kh.loc_man(ds, "", "")
	la("Tất cả không gồm dòng tắt", kq["dem"]["tat_ca"], len(ds) - 2)
	la("đếm Đã tắt", kq["dem"]["tat"], 2)
	la("chip Bếp thêm", [x["name"] for x in kh.loc_man(ds, kh.NGUON_BEP, "")["ds"]], ["KH-1", "KH-2"])
	la("tìm theo tên mã, không dấu", [x["name"] for x in kh.loc_man(ds, "", "duong icing")["ds"]], ["KH-1"])
	la("chip Đã tắt", sorted(x["khoa"] for x in kh.loc_man(ds, "tat", "")["ds"]), ["cc", "whip"])

	dg = {"ma": "NVLT91007", "ten": "Đường icing Gia Lập", "dvt": "Gram"}
	k = x.khop_ma("Bông icing", [dict(dg, hoc=td["ma"]["bong icing"]["NVLT91007"])] + tim("Bông icing"))
	la("Bếp thêm mã: tự khớp", k, {"ma": "NVLT91007", "chon": []})
	k = x.khop_ma("Bông icing", [dict(dg, hoc=2)], chac=False)
	la("AI đọc không rõ: không tự khớp, mã đã học đứng đầu", (k["ma"], [u["ma"] for u in k["chon"]]), ("", ["NVLT91007"]))
	k = x.khop_ma("Gel", [dict(NL[4], hoc=1)] + tim("Gel"))
	la("máy nhớ 1 phiếu: chưa tự khớp, mã đã học đứng đầu", (k["ma"], [u["ma"] for u in k["chon"]][:2]), ("", ["BTPB91005", "BTPB91009"]))
	k = x.khop_ma("Dài", [dict(NL[0], hoc=3), dict(NL[1], hoc=3)])
	la("chữ có hai mã: để chọn", (k["ma"], len(k["chon"])), ("", 2))
	k = x.khop_ma("Nors", dx.xep_nhieu_cach(kh.cach_cua(td, "Nors"), NL), cach=kh.cach_cua(td, "Nors"))
	la("Bếp thêm Nors = mascarpone: khớp mã mascarpone", k["ma"], "NVLT91004")


@ca("v916: dựng phiếu từ sổ: mã trong bảng ký hiệu tự điền dòng vàng thành xanh")
def _dung_nhap():
	kq = {"ten_banh": "", "cong_thuc": [{"ten": "Kem Gạo Rang", "me": 1052, "cot": [], "dong": [
		{"viet": "Whip", "sl": 400.0, "dvt": "", "sl_cot": [], "chac": True},
		{"viet": "Gel", "sl": 76.0, "dvt": "", "sl_cot": [], "chac": True},
		{"viet": "Bông icing", "sl": 30.0, "dvt": "", "sl_cot": [], "chac": True}]}]}
	dg = {"ma": "NVLT91007", "ten": "Đường icing Gia Lập", "dvt": "Gram", "hoc": 2}
	d = x.dung_nhap(kq, lambda viet: ([dg] if viet == "Bông icing" else []) + tim(viet), None, lambda v: kh.cach_cua(kh.tu_dien([]), v))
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


@ca("v916 Codex #877: chữ tắt khớp đủ HAI mã qua hai cách gọi thì để Bếp chọn, không tự lấy mã đầu")
def _nhap_nhang_cach():
	uv = [{"ma": "NVLT92001", "ten": "Whipping cream Gia Lập A", "dvt": "Gram"},
		{"ma": "NVLT92002", "ten": "Kem whipping Gia Lập B", "dvt": "Gram"}]
	k = x.khop_ma("Whip", uv)
	la("hai mã khớp đủ hai cách gọi: chưa chắc", k["ma"], "")
	dung("cả hai mã nằm trong gợi ý", {"NVLT92001", "NVLT92002"} <= {c["ma"] for c in k["chon"]})
	k = x.khop_ma("Whip", uv[:1])
	la("chỉ một mã khớp: vẫn tự điền", k["ma"], "NVLT92001")
	# Codex #877 vòng 2: số nằm trong tên đầy đủ Bếp khai cho chữ tắt.
	bo = [{"ma": "NVLT92060", "ten": "Bơ Gia Lập 60", "dvt": "Gram"}]
	la("B82 là Bơ 82: không tự lấy Bơ 60", x.khop_ma("B82", bo, cach=["Bơ 82"])["ma"], "")
	la("B82 là Bơ 82, có mã Bơ 82: tự điền", x.khop_ma("B82", bo + [{"ma": "NVLT92082", "ten": "Bơ Gia Lập 82", "dvt": "Gram"}], cach=["Bơ 82"])["ma"], "NVLT92082")


@ca("v916 Codex #877: mã trong phiếu chia theo chỗ đứng (công thức con, thành phần bánh, điều chỉnh) và câu báo mã ngoài nhóm")
def _ma_cua_phieu():
	d = {"sizes": [], "dong": [
		{"id": "a", "ma": "HOP1", "ten": "Hộp"},
		{"id": "b", "ten": "Kem", "con": {"me": 0, "dong": [{"ma": "NL1", "sl": 1}, {"ma": "", "dong_id": "a"}, "rac"]}}]}
	m = dx.ma_cua_phieu(dx.LOAI_MOI, json.dumps(d))
	la("công thức con", sorted(m["con"]), ["NL1"])
	la("thành phần bánh", sorted(m["tp"]), ["HOP1"])
	# Codex #877 vòng 3: dòng vào ruột, khuôn là công thức bán thành phẩm, không được bao bì.
	for dich, cho in ((dx.CAP1, "con"), (dx.CAP2, "con"), (dx.THANH_PHAM, "tp"), (None, "tp")):
		m = dx.ma_cua_phieu(dx.LOAI_MOI, {"sizes": [], "dong": [{"id": "a", "ma": "HOP1", "dich": dich}]})
		la("dòng đích %s xét ở nhóm %s" % (dich, cho), sorted(m[cho]), ["HOP1"])
	m = dx.ma_cua_phieu(dx.LOAI_DIEU_CHINH, {"sizes": [], "dong": [{"ma": "NL2"}, {"ma": ""}]})
	la("phiếu điều chỉnh", (sorted(m["dc"]), sorted(m["con"]), sorted(m["tp"])), (["NL2"], [], []))
	c = dx.cau_ngoai_nhom([("CCDC1", "Cây đánh trứng")], False)
	dung("câu báo nói tên và không cho bao bì", len(c) == 1 and "Cây đánh trứng" in c[0] and "bao bì" not in c[0])
	dung("dòng thành phẩm: câu nhắc được bao bì", "bao bì" in dx.cau_ngoai_nhom([("X", "")], True)[0])
	la("không có mã ngoài nhóm: không câu nào", dx.cau_ngoai_nhom([], True), [])


def _chay_quet(nhom_cua_ma, groups):
	"""Nạp mfgPickItem thật từ 05-san-xuat.js vào node, bấm nút quét mã. Trả {chon, bao}."""
	import subprocess
	with open(os.path.join(BEP, "05-san-xuat.js"), encoding="utf-8") as f:
		s = f.read()
	a = s.index("function mfgPickItem(")
	b = s.index("\n}\n", a) + 3
	js = r"""
const vm = require('vm');
const el = {};
function nut(id) { return el[id] || (el[id] = { id: id, style: {}, focus() {}, querySelector: q, appendChild() {}, remove() {} }); }
function q(sel) { return nut(sel); }
const ghi = { chon: null, bao: [] };
const ctx = {
  document: { createElement: function () { return nut('el' + Object.keys(el).length); }, body: { appendChild() {} } },
  h: function (s) { return String(s); }, busy: function () {}, setTimeout: function () {}, clearTimeout: function () {},
  scanBarcode: async function () { return '893000'; }, itemByBarcode: async function () { return 'MA1'; },
  api: async function (m, a) { return { item_group: NHOM }; },
  toast: function (s) { ghi.bao.push(s); }, timList: async function () { return []; },
};
vm.createContext(ctx);
vm.runInContext(SRC, ctx);
(async function () {
  ctx.mfgPickItem('Chọn', GROUPS, function (c) { ghi.chon = c; });
  await el['#mpsc'].onclick();
  process.stdout.write(JSON.stringify(ghi));
})();
""".replace("SRC", json.dumps(s[a:b])).replace("NHOM", json.dumps(nhom_cua_ma)).replace("GROUPS", json.dumps(groups))
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


@ca("v916 Codex #877: quét mã vạch ở ô chọn nguyên liệu cũng chặn mã ngoài nhóm (công cụ dụng cụ)")
def _quet_ma_vach():
	g = ["Nguyên vật liệu Thô", "Bán thành phẩm Bánh"]
	r = _chay_quet("Công cụ Dụng cụ", g)
	la("quét mã công cụ: không chọn", r["chon"], None)
	dung("quét mã công cụ: báo vì sao", any("không thuộc nhóm" in b for b in r["bao"]))
	r = _chay_quet("Nguyên vật liệu Thô", g)
	la("quét mã nguyên liệu: chọn được", r["chon"], "MA1")
	r = _chay_quet("Công cụ Dụng cụ", None)
	la("ô chọn không giới hạn nhóm (màn khác): quét vẫn chọn như cũ", r["chon"], "MA1")
