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
		("Trần Mẫu An", "Vào ca 08:12 · Bếp Mẫu\nCa Sáng (08:00 - 17:00)\nĐiểm chấm công: Điểm Một\nĐi muộn 12 phút"))
	la("vào đúng giờ thì gọn", b.soan(vao, [CA], "Bếp Mẫu", "Điểm Một", [{"muon": 0, "som": 0}])[1].count("\n"), 2)
	ra = {"loai": "Ra ca", "luc": "2026-12-26 16:50:00", "ho_ten": "Trần Mẫu An", "cho_xac_nhan": 1, "ly_do_xac_nhan": "ngoài Wifi"}
	la("ra", b.soan(ra, [CA], "Bếp Mẫu", "", [{"muon": 0, "som": 10}])[1],
		"Ra ca 16:50, chờ duyệt · Bếp Mẫu\nCa Sáng (08:00 - 17:00)\nĐiểm chấm công: chưa rõ\nVào 08:12, ra 16:50 · Về sớm 10 phút\nLý do chờ duyệt: ngoài Wifi")
	ps = {"ten_ca": "Ca phát sinh", "gio_vao": "10:59", "gio_ra": "23:59", "vao_luc": "2026-12-26 10:59:00", "phat_sinh": 1}
	la("phát sinh", b.soan(dict(ra, cho_xac_nhan=0), [ps], "Quầy Mẫu", "Điểm Hai", [{}])[1], "Ra ca 16:50 · Quầy Mẫu\nCa phát sinh\nĐiểm chấm công: Điểm Hai\nVào 10:59, ra 16:50")
	hai = b.soan(dict(ra, cho_xac_nhan=0), [CA, dict(CA, ten_ca="Ca Tối", gio_vao="17:00", gio_ra="21:00", vao_luc="2026-12-26 17:00:00")], "Bếp Mẫu", "Điểm Một", [{"muon": 12}, {"som": 3}])[1]
	la("hai ca", hai, "Ra ca 16:50 · Bếp Mẫu\nCa Sáng (08:00 - 17:00) · Ca Tối (17:00 - 21:00)\nĐiểm chấm công: Điểm Một\nVào 08:12, ra 16:50 · Đi muộn 12 phút · Về sớm 3 phút")


@ca("v1088 anh Việt 27/12/2026: tên nhân viên đứng một mình ở đầu tin, tên dài bỏ bớt họ để không bị cắt; giờ trong tên ca không hiện lần hai")
def _ten_dau():
	luot = {"loai": "Vào ca", "luc": "2026-12-27 06:58:00", "ho_ten": "Trần Mẫu An"}
	c = dict(CA, ten_ca="Full-Time Ca Sáng (7:00-15:30)", gio_vao="07:00", gio_ra="15:30")
	la("đúng mẫu anh gửi", b.soan(luot, [c], "Pha Mẫu", "Điểm Một", [{}]), ("Trần Mẫu An", "Vào ca 06:58 · Pha Mẫu\nFull-Time Ca Sáng (07:00 - 15:30)\nĐiểm chấm công: Điểm Một"))
	td, than = b.soan(dict(luot, ho_ten="Nguyễn Hoàng Mẫu Phương Thảo"), [c], "Pha Mẫu", "Điểm Một", [{}])
	la("tên dài", (td, than.split("\n")[-1]), ("Mẫu Phương Thảo", "Họ tên: Nguyễn Hoàng Mẫu Phương Thảo"))
	la("vừa khít, một từ, trống", [b.ten_gon(x) for x in ("Nguyễn Hoàng Mẫu Ann", "A" * 30, "", None)], ["Nguyễn Hoàng Mẫu Ann", "A" * 30, "Nhân viên", "Nhân viên"])
	la("không tên thì không có dòng họ tên thừa", "Họ tên" in b.soan(dict(luot, ho_ten=""), [c], "", "", [{}])[1], False)
	la("tên ca chỉ có giờ", b.soan(luot, [dict(c, ten_ca="7h00-15h30")], "Pha Mẫu", "Điểm Một", [{}])[1].split("\n")[1], "Ca làm (07:00 - 15:30)")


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


@ca("v1079 một lượt đóng hai ca ở hai điểm: quản lý từng điểm đều được báo, ai chỉ thấy ca mình phụ trách và mở đúng ca đó; giám đốc và người phụ trách cả hai nhận một tin đủ hai ca")
def _hai_diem():
	from vagabond import cham_cong as cc
	from vagabond import onboard, thong_bao

	cd = {"bo_phan": {"BEP": {"phu_trach": ["bep@x.test"]}}, "quyen": {},
		"diem": [{"ma": "d1", "ten": "Điểm Một", "phu_trach": "d1@x.test"}, {"ma": "d2", "ten": "Điểm Hai", "phu_trach": "d2@x.test"}]}
	D = frappe._dict
	mot = D(name="L1", bo_phan="BEP", diem="d1", ten_ca="Ca Sáng", gio_vao="06:00", gio_ra="14:00", vao_luc="2026-12-26 06:00:00", ra_luc="2026-12-26 14:00:00", phat_sinh=0)
	hai = D(name="L2", bo_phan="BEP", diem="d2", ten_ca="Ca Tối", gio_vao="14:00", gio_ra="21:00", vao_luc="2026-12-26 14:00:00", ra_luc="2026-12-26 20:55:00", phat_sinh=0)
	luot = D(name="LC1", loai="Ra ca", luc="2026-12-26 20:55:00", ho_ten="Trần Mẫu An", nguoi_dung="nv@x.test", lich_ca="L2", diem="d2", cho_xac_nhan=1, ly_do_xac_nhan="ngoài Wifi")
	goi = {}

	class Db:
		def get_value(self, dt, *a, **k):
			return 1 if dt == "User" else luot

	def gui(u, td, than, duong, tag, giu_phut=None):
		dung("mỗi người một tin", u not in goi)
		goi[u] = (td, than, duong)
		return {"gui": 1}

	def bam(ds, ma):
		goi.clear()
		with patch.object(frappe, "db", Db(), create=True), patch.object(cc, "_cd", lambda: cd), patch.object(cc, "dong_lich", lambda loc: ds), \
				patch.object(cc, "tinh_nhieu", lambda x, *a: [(r, {"som": 5 if r.name == "L2" else 0}) for r in x]), patch.object(b, "_da_tat", lambda u: 0), \
				patch.object(b, "_giam_doc", lambda: {"gd@x.test"}), patch.object(onboard, "_ten_bp", lambda x: "Bếp Mẫu"), patch.object(thong_bao, "gui", gui):
			return b.gui_tin("LC1", ma)
	la("đủ bốn người", (bam([mot, hai], ["L1", "L2"]), sorted(goi)), (4, ["bep@x.test", "d1@x.test", "d2@x.test", "gd@x.test"]))
	la("quản lý ca đầu", goi["d1@x.test"], ("Trần Mẫu An",
		"Ra ca 14:00 · Bếp Mẫu\nCa Sáng (06:00 - 14:00)\nĐiểm chấm công: Điểm Hai\nVào 06:00, ra 14:00\nLàm tiếp ca khác, bấm lúc 20:55", "/bang-cham-cong?ca=L1"))
	la("quản lý ca sau", goi["d2@x.test"], ("Trần Mẫu An",
		"Ra ca 20:55, chờ duyệt · Bếp Mẫu\nCa Tối (14:00 - 21:00)\nĐiểm chấm công: Điểm Hai\nVào 14:00, ra 20:55 · Về sớm 5 phút\nLý do chờ duyệt: ngoài Wifi", "/bang-cham-cong?ca=L2"))
	dung("phụ trách bộ phận, giám đốc: đủ hai ca, một nội dung", goi["bep@x.test"] == goi["gd@x.test"] and "Ca Sáng" in goi["gd@x.test"][1] and "Ca Tối" in goi["gd@x.test"][1] and goi["gd@x.test"][2].endswith("L2"))
	# đến sớm: Vào ca đóng luôn Ca phát sinh đang mở ở điểm khác
	ps = D(mot, ten_ca="Ca phát sinh", gio_ra="23:59", phat_sinh=1, vao_luc="2026-12-26 12:00:00", ra_luc="2026-12-26 13:40:00")
	luot.update({"loai": "Vào ca", "luc": "2026-12-26 13:40:00", "cho_xac_nhan": 0})
	bam([ps, hai], ["L1", "L2"])
	la("quản lý Ca phát sinh biết ca đã đóng", (goi["d1@x.test"][1][:12], goi["d1@x.test"][2]), ("Ra ca 13:40 ", "/bang-cham-cong?ca=L1"))
	dung("người khác chỉ thấy ca vừa vào", all(goi[u][1].startswith("Vào ca 13:40") and "phát sinh" not in goi[u][1] for u in ("d2@x.test", "bep@x.test", "gd@x.test")))


@ca("v1079 màn: công tắc riêng, bấm thông báo mở đúng Chi tiết ca, đang sửa dở thì hỏi trước, lời đáp cũ không đè")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "bao_cham_cong_1079.js")], capture_output=True, text=True, timeout=90)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	m = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", m and int(m.group(1)) >= 6)
