# -*- coding: utf-8 -*-
"""v1079 (anh Việt 26/12/2026): nhân viên Vào ca, Ra ca thì báo giám đốc và quản lý bộ phận, có tên, bộ phận, ca, điểm
chấm công. Dữ liệu trong ca là dữ liệu giả."""
import os
import re
import subprocess
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import bao_cham_cong as b  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
CD = {"bo_phan": {"BEP": {"phu_trach": ["bep@x.test"]}, "QUAY": {"phu_trach": []}},
	"diem": [{"ma": "d1", "ten": "Điểm Một", "phu_trach": "d1@x.test"}, {"ma": "d2", "ten": "Điểm Hai", "phu_trach": ""}],
	"quyen": {"gan@x.test": {"bang_cong": 1, "bo_phan": ["QUAY"]}, "ca-tiem@x.test": {"bang_cong": 1, "bo_phan": []},
		"xep@x.test": {"xep_lich": 1, "bo_phan": ["BEP"]}}}
CA = {"ten_ca": "Ca Sáng", "gio_vao": "08:00", "gio_ra": "17:00", "vao_luc": "2026-12-26 08:12:00", "phat_sinh": 0}


@ca("v1079 quản lý nào nhận: phụ trách bộ phận, phụ trách điểm của ca, người được gán Bảng chấm công đúng bộ phận; bộ phận khác, người chỉ xếp lịch, người gán toàn tiệm thì không")
def _ai():
	la("bếp ở điểm hai", b.nguoi_quan_ly(CD, "BEP", "d2"), {"bep@x.test"})
	la("bếp ở điểm một", b.nguoi_quan_ly(CD, "BEP", "d1"), {"bep@x.test", "d1@x.test"})
	la("quầy ở điểm hai", b.nguoi_quan_ly(CD, "QUAY", "d2"), {"gan@x.test"})
	la("chưa có bộ phận, chưa rõ điểm thì không ai", (b.nguoi_quan_ly(CD, None, None), b.nguoi_quan_ly({}, "BEP", "d1")), (set(), set()))
	la("ai thấy công tắc", [u for u in ("bep@x.test", "d1@x.test", "gan@x.test", "ca-tiem@x.test", "xep@x.test", "nv@x.test") if b.la_nguoi_quan_ly(CD, u)],
		["bep@x.test", "d1@x.test", "gan@x.test"])


@ca("v1079 nội dung: đủ tên, bộ phận, ca, điểm chấm công, giờ; đi muộn, về sớm, chờ duyệt ghi thêm; Ca phát sinh không lộ giờ 23:59; hai ca nối tiếp ghi đủ hai ca")
def _chu():
	vao = {"loai": "Vào ca", "luc": "2026-12-26 08:12:00", "ho_ten": "Trần Mẫu An"}
	la("vào", b.soan(vao, [CA], "Bếp Mẫu", "Điểm Một", [{"muon": 12, "som": 0}]),
		("Vào ca 08:12 · Trần Mẫu An", "Bếp Mẫu · Ca Sáng (08:00 - 17:00)\nĐiểm chấm công: Điểm Một\nĐi muộn 12 phút"))
	la("vào đúng giờ thì gọn", b.soan(vao, [CA], "Bếp Mẫu", "Điểm Một", [{"muon": 0, "som": 0}])[1].count("\n"), 1)
	ra = {"loai": "Ra ca", "luc": "2026-12-26 16:50:00", "ho_ten": "Trần Mẫu An", "cho_xac_nhan": 1, "ly_do_xac_nhan": "ngoài Wifi"}
	la("ra", b.soan(ra, [CA], "Bếp Mẫu", "", [{"muon": 0, "som": 10}])[1],
		"Bếp Mẫu · Ca Sáng (08:00 - 17:00)\nĐiểm chấm công: chưa rõ\nVào 08:12, ra 16:50 · Về sớm 10 phút\nLượt chờ duyệt: ngoài Wifi")
	ps = {"ten_ca": "Ca phát sinh", "gio_vao": "10:59", "gio_ra": "23:59", "vao_luc": "2026-12-26 10:59:00", "phat_sinh": 1}
	la("phát sinh", b.soan(dict(ra, cho_xac_nhan=0), [ps], "Quầy Mẫu", "Điểm Hai", [{}])[1], "Quầy Mẫu · Ca phát sinh\nĐiểm chấm công: Điểm Hai\nVào 10:59, ra 16:50")
	hai = b.soan(dict(ra, cho_xac_nhan=0), [CA, dict(CA, ten_ca="Ca Tối", gio_vao="17:00", gio_ra="21:00", vao_luc="2026-12-26 17:00:00")], "Bếp Mẫu", "Điểm Một", [{"muon": 12}, {"som": 3}])[1]
	la("hai ca", hai, "Bếp Mẫu · Ca Sáng (08:00 - 17:00) · Ca Tối (17:00 - 21:00)\nĐiểm chấm công: Điểm Một\nVào 08:12, ra 16:50 · Đi muộn 12 phút · Về sớm 3 phút")


@ca("v1079 xếp hàng: chỉ gửi sau khi lượt chấm đã lưu; hàng đợi hỏng cũng không ném lỗi vào lượt chấm")
def _xep():
	cho, goi, loi = [], [], []

	class Sau:
		def add(self, f):
			cho.append(f)

	class Db:
		after_commit = Sau()

	def hong(*a, **k):
		raise RuntimeError("Redis giả hỏng")
	with patch.object(frappe, "db", Db(), create=True), patch.object(frappe, "log_error", lambda *a, **k: loi.append(a[-1]), create=True), \
			patch.object(frappe, "get_traceback", lambda *a: "", create=True), \
			patch.object(frappe, "enqueue", lambda *a, **k: goi.append((a, k)), create=True):
		b.xep("LC1", ["L1"])
		la("chưa lưu thì chưa xếp", (goi, len(cho)), ([], 1))
		cho[0]()
		la("đã xếp", goi, [(("vagabond.bao_cham_cong.gui_tin",), {"queue": "short", "luot": "LC1", "ca": ["L1"]})])
		with patch.object(frappe, "enqueue", hong, create=True):
			cho[0]()
		la("ghi lỗi, không ném", loi, ["bao_cham_cong: xep hang doi"])


@ca("v1079 màn: công tắc riêng, bấm thông báo mở đúng Chi tiết ca, đang sửa dở thì hỏi trước, lời đáp cũ không đè")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "bao_cham_cong_1079.js")], capture_output=True, text=True, timeout=90)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	m = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", m and int(m.group(1)) >= 6)
