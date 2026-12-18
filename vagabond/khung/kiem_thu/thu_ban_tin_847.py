# -*- coding: utf-8 -*-
"""v854 bản tin Có gì mới trong app (anh Việt 16/12/2026, phương án A).

Nguồn duy nhất là mục `## vNNN` của vagabond/so_tay/_phien-ban.md: app đọc
qua vagabond.phien_ban_app.ban_tin, tin Zalo/Telegram phát hành in bằng
cong_cu/tin_phat_hanh.py. Ca kiểm dùng chuỗi giả, và chặn bản thật từ v854
viết quá dài hay trỏ mục sổ tay không có.
"""

import importlib
import io
import os
import re
import sys

from vagabond import phien_ban_app as p
from vagabond.khung.kiem_thu.nen import ca, dung, la

_GIA = """# Sổ đổi

## v12
- Mục Một
- Mục Hai
Mới: Màn A cho ca thử. | Mục Một
Mới: Nút B gọn hơn.
Việc Sales / Quầy: Việc quầy một. | Mục Một
Việc Bếp / Kho: Việc bếp một. | Mục Hai
Việc Bếp / Kho: Việc bếp hai | dấu | trong câu. | Mục Hai
Việc Nhóm Lạ: không nhận. | Mục Một

## v11
- Không đổi thao tác: sửa ngầm.

## v10
- Mục Cũ

## Ghi chú khác
- Không phải bản
"""


def _goc():
	return os.path.dirname(os.path.dirname(os.path.abspath(p.__file__)))


@ca("v854 bản tin: đọc dòng Mới, Việc theo nhóm, bản sửa ngầm, bản cũ chỉ có tên mục")
def _doc():
	b = p.doc_ban_tin(_GIA)
	la("các bản", sorted(b), [10, 11, 12])
	la("Mới", b[12]["moi"], [{"chu": "Màn A cho ca thử.", "muc": "Mục Một"}, {"chu": "Nút B gọn hơn.", "muc": ""}])
	la("việc quầy", b[12]["viec"]["Sales / Quầy"], [{"chu": "Việc quầy một.", "muc": "Mục Một"}])
	la("dấu | trong câu: mục là phần sau dấu | cuối", b[12]["viec"]["Bếp / Kho"][1],
		{"chu": "Việc bếp hai | dấu | trong câu.", "muc": "Mục Hai"})
	dung("nhóm lạ không nhận", "Nhóm Lạ" not in b[12]["viec"])
	la("bản sửa ngầm", [b[11]["ngam"], b[11]["muc"]], [True, []])
	dung("tiêu đề ## khác không thành bản, không lẫn dòng", "Không phải bản" not in str(b))
	m = p.mot_ban(10, b[10])
	la("bản cũ: Có gì mới lấy tên mục", m["moi"], [{"chu": "Mục Cũ", "muc": "Mục Cũ"}])
	la("đủ bốn nhóm, nhóm trống là danh sách rỗng", sorted(m["viec"]), sorted(p.NHOM))
	la("sửa ngầm không có gì mới", p.mot_ban(11, b[11])["ngam"], True)


@ca("v854 bản tin: gộp khoảng bản (đợt deploy gộp), mới nhất trước, có trần")
def _gop():
	b = p.doc_ban_tin(_GIA)
	la("tu < số <= den", [x["so"] for x in p.gop_khoang(b, 10, 12)], [12, 11])
	la("một bản", [x["so"] for x in p.gop_khoang(b, 11, 12)], [12])
	la("chuỗi số vẫn đọc", [x["so"] for x in p.gop_khoang(b, "9", "12")], [12, 11, 10])
	nhieu = {s: {"muc": [], "moi": [], "viec": {}, "ngam": True} for s in range(1, 200)}
	la("không trả quá TRAN_KHOANG bản", len(p.gop_khoang(nhieu, 0, 199)), p.TRAN_KHOANG)


@ca("v854 bản tin: bộ phận trên tài khoản ra nhóm nhận việc, không rõ thì thấy mọi nhóm")
def _nhom():
	la("Bếp Baker - TV", p.nhom_cua("Bếp Baker - TV"), "Bếp / Kho")
	la("Thu ngân", p.nhom_cua("Thu ngân"), "Sales / Quầy")
	la("Kế toán", p.nhom_cua(" Kế toán "), "Kế toán / Thu mua")
	la("Giám đốc thấy mọi nhóm", p.nhom_cua("Giám đốc"), "")
	la("rỗng", [p.nhom_cua(""), p.nhom_cua(None)], ["", ""])
	dung("mọi nhóm đích có trong NHOM", set(p.NHOM_BO_PHAN.values()) <= set(p.NHOM))


@ca("v854 bản tin: giờ lên site của từng bản đọc từ Patch Log, lấy lần sớm nhất")
def _ngay():
	la("ngày", p.ngay_len([
		("vagabond.patches.dong_bo_cau_truc #v12", "2026-11-19 22:10:05.1"),
		("vagabond.patches.dong_bo_cau_truc #v12", "2026-11-20 08:00:00"),
		("vagabond.patches.dong_bo_cau_truc #v11", None),
		("vagabond.patches.khac", "2026-11-01 00:00:00"),
		(None, "2026-11-01 00:00:00")]), {12: "2026-11-19 22:10"})


@ca("v854 bản tin: luật độ dài, việc phải trỏ mục sổ tay")
def _loi():
	b = p.doc_ban_tin(_GIA)
	la("bản giả: một việc không thiếu mục", p.loi_ban_tin(b[12]), [])
	dai = {"moi": [{"chu": "x" * 181, "muc": ""}] * 6, "viec": {"Bếp / Kho": [{"chu": "v", "muc": ""}] * 4}, "muc": [], "ngam": False}
	loi = p.loi_ban_tin(dai)
	dung("quá 5 Mới", any("quá 5 dòng Mới" in x for x in loi))
	dung("Mới dài", any("dòng Mới dài" in x for x in loi))
	dung("quá 3 việc", any("Bếp / Kho quá 3 việc" in x for x in loi))
	dung("việc thiếu mục", any("thiếu tên mục" in x for x in loi))


def _ten_muc():
	ten = set()
	thu = os.path.join(_goc(), "vagabond", "so_tay")
	for f in os.listdir(thu):
		if f.endswith(".md") and not f.startswith("_"):
			for d in io.open(os.path.join(thu, f), encoding="utf-8").read().split("\n"):
				m = re.match(r"^## (.+?)\s*$", d)
				if m:
					ten.add(m.group(1))
	return ten


@ca("v854 bản tin thật: mọi bản từ v865 viết gọn và mọi mục được trỏ có trong sổ tay")
def _that():
	ban = p.doc_tat_ca()
	dung("có bản v865 (bản đầu có bản tin, số trong đợt gộp 874)", 865 in ban)
	ten = _ten_muc()
	for so in sorted(s for s in ban if s >= 865):
		b = ban[so]
		la("v%d gọn" % so, p.loi_ban_tin(b), [])
		muc = [x["muc"] for x in b["moi"] if x["muc"]] + [x["muc"] for ds in b["viec"].values() for x in ds]
		la("v%d trỏ mục có thật" % so, sorted(set(m for m in muc if m not in ten)), [])
	la("v865 có Mới và việc cho đủ bốn nhóm", [bool(ban[865]["moi"]), sorted(ban[865]["viec"])], [True, sorted(p.NHOM)])


@ca("v854 bản tin: cửa ban_tin, cac_ban trả đúng dạng cho app")
def _cua():
	cu = (p.doc_tat_ca, p.doc_so, p._ngay_len)
	try:
		p.doc_tat_ca = lambda duong=None: p.doc_ban_tin(_GIA)
		p.doc_so = lambda duong=None: 12
		p._ngay_len = lambda: {12: "2026-11-19 22:10"}
		r = p.ban_tin(bo_phan="Kho")
		la("mặc định bản đang cài", [r["den"], [b["so"] for b in r["ban"]], r["nhom"]], [12, [12], "Bếp / Kho"])
		la("các nhóm", r["cac_nhom"], list(p.NHOM))
		la("ngày gắn vào bản", r["ban"][0]["ngay"], "2026-11-19 22:10")
		r = p.ban_tin(tu="10", den="12")
		la("khoảng", [b["so"] for b in r["ban"]], [12, 11])
		r = p.ban_tin(tu="x", den="y")
		la("tham số hỏng thì về bản đang cài", [b["so"] for b in r["ban"]], [12])
		c = p.cac_ban(n=5)
		la("Các bản đã lên bỏ bản sửa ngầm", [b["so"] for b in c["ban"]], [12, 10])
		la("n ngoài khoảng vẫn trả", [len(p.cac_ban(n=0)["ban"]), len(p.cac_ban(n="x")["ban"])], [1, 2])
	finally:
		p.doc_tat_ca, p.doc_so, p._ngay_len = cu


@ca("v854 tin phát hành: features và tin việc theo bộ phận cùng nguồn với app")
def _tin():
	sys.path.insert(0, _goc())
	t = importlib.import_module("cong_cu.tin_phat_hanh")
	f, tin = t.soan(10, 12, _GIA)
	la("features: các dòng Mới của bản mới nhất trước", f[:2], ["Màn A cho ca thử.", "Nút B gọn hơn."])
	dung("có Mục Cũ của v10", "Mục Cũ" in f)
	dung("tin việc: tiêu đề khoảng", tin.startswith("Việc cần làm cho các bộ phận, bản v10 tới v12"))
	dung("việc quầy kèm mục sổ tay", "- Việc quầy một. (Sổ tay: Mục Một)" in tin)
	dung("nhóm không có việc ghi rõ", "[Marketing]\n- Không có việc." in tin)


@ca("v903 bản tin: máy chưa đọc bản nào thì lấy cả đợt deploy chứa bản đang cài")
def _dot():
	# Giờ lên giả: đợt 16/12 gồm v10, v11, v12 lên cùng lượt cập nhật; v9 lên đợt trước.
	ngay = {9: "2026-12-15 22:29", 10: "2026-12-16 23:40", 11: "2026-12-16 23:41", 12: "2026-12-16 23:41"}
	la("đợt chứa v12 bắt đầu từ v10", p.tu_cua_dot(ngay, 12), 9)
	la("bản đứng riêng một đợt", p.tu_cua_dot(ngay, 9), 8)
	la("không biết giờ lên của bản đang cài: chỉ bản đó", p.tu_cua_dot({9: "2026-12-15 22:29"}, 12), 11)
	la("không có Patch Log", [p.tu_cua_dot({}, 12), p.tu_cua_dot(None, 12)], [11, 11])
	la("bản sau den không tính vào đợt", p.tu_cua_dot({**ngay, 13: "2026-12-16 23:42"}, 12), 9)
	la("qua nửa đêm vẫn một đợt", p.tu_cua_dot({7: "2026-12-31 23:50", 8: "2027-01-01 00:20"}, 8), 6)
	la("giờ hỏng bị bỏ qua", p.tu_cua_dot({10: "x", 11: "2026-12-16 23:41", 12: "2026-12-16 23:41"}, 12), 10)
	cu = (p.doc_tat_ca, p.doc_so, p._ngay_len)
	try:
		p.doc_tat_ca = lambda duong=None: p.doc_ban_tin(_GIA)
		p.doc_so = lambda duong=None: 12
		p._ngay_len = lambda: ngay
		la("dot=1: trả cả đợt, bản sửa ngầm v11 vẫn trong đợt", [b["so"] for b in p.ban_tin(tu="", den="12", dot="1")["ban"]], [12, 11, 10])
		la("không dot: như cũ chỉ bản đang cài", [b["so"] for b in p.ban_tin(tu="", den="12")["ban"]], [12])
		la("có tu thì dot không đổi khoảng", [b["so"] for b in p.ban_tin(tu="11", den="12", dot="1")["ban"]], [12])
	finally:
		p.doc_tat_ca, p.doc_so, p._ngay_len = cu


@ca("Codex #841: Các bản trước tính khoảng từ mốc dưới, máy đọc lần cuối từ lâu vẫn thấy bản cũ hơn")
def _duoi():
	# 120 bản giả có Có gì mới, bản đang cài v200; máy đọc lần cuối tới v99 nên đợt xem từ v100.
	gia = {s: {"muc": ["Mục %d" % s], "moi": [], "viec": {}, "ngam": False} for s in range(81, 201)}
	cu = (p.doc_tat_ca, p.doc_so, p._ngay_len)
	try:
		p.doc_tat_ca = lambda duong=None: gia
		p.doc_so = lambda duong=None: 200
		p._ngay_len = lambda: {}
		la("mã cũ (không mốc) chỉ thấy 40 bản gần v200, không có bản dưới v100",
			[b["so"] for b in p.cac_ban(n=40)["ban"] if b["so"] < 100], [])
		la("có mốc duoi=100: 8 bản ngay dưới v100", [b["so"] for b in p.cac_ban(n=8, duoi=100)["ban"]], list(range(99, 91, -1)))
		la("mốc trên bản đang cài thì về bản đang cài", p.cac_ban(n=1, duoi=999)["ban"][0]["so"], 200)
		la("mốc hỏng thì như không mốc", p.cac_ban(n=1, duoi="x")["ban"][0]["so"], 200)
		la("mốc dưới mọi bản: rỗng, không lỗi", p.cac_ban(n=8, duoi=50)["ban"], [])
	finally:
		p.doc_tat_ca, p.doc_so, p._ngay_len = cu
