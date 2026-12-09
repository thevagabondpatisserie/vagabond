"""v752 Công việc của ca trên ERPNext THẬT: dựng việc từ lịch, chặn Ra ca, đánh dấu, chấm điểm.

Tầng khung chốt phép thuần (dựng việc, trạng thái, điểm, chặn). Tầng này hỏi điều bản giả không trả
lời được: doctype Vagabond Viec Ca ghi và đọc lại đúng, ô khoa duy nhất giữ một dòng khi dựng hai lần,
Ra ca thật bị chặn rồi mở đúng lúc (1A: Không làm được vẫn Ra ca), tệp video lưu riêng tư và xoá đúng hạn,
quản lý không tự chấm việc của mình, điểm tháng đọc từ bản ghi thật.

Luật bench #592: dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Cài đặt chấm công và cài đặt công việc
là khối giả truyền qua patch (không đọc, không ghi Cài đặt nhân sự thật); người, lịch, việc do chính ca tạo;
điểm làm giả "d-kt" nên việc chung không trùng nhóm của dữ liệu thật; việc nền nhận đúng danh sách của ca.
"""

import base64
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import cong_viec as cv
from vagabond import ho_so_nhan_su as hs_m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca, _chuyen


def _cv_ca():
	"""Khối công việc giả: ca sáng kiểm thử, hai việc chung, chặn Ra ca; không báo Zalo."""
	q = {"ma": "q-kt", "ten": "Mở cửa kiểm thử", "viec": [{"ma": "v-den", "ten": "Bật đèn kiểm thử", "bang_chung": "anh"},
		{"ma": "v-ban", "ten": "Lau bàn kiểm thử", "bang_chung": ""}], "doi_tuong": "ca", "gia_tri": ["sang-kt"], "cach": "chung",
		"diem": [], "lap": "ngay", "thu": [], "ngay": "", "tu": "", "den": "", "chan_ra": 1, "cho_muon": 1, "phat_muon": 1, "tien_muon": 20000,
		"phat_khong": 1, "tien_khong": 50000, "chi_khi_vao": 0, "nhac_phut": 0, "hoat_dong": 1, "tu_ngay": "", "tu_luc": ""}
	return cv.lay_cai_dat({"cai_dat": {"chan_ra": 1, "bao_khong": 0}, "quy_tac": [q], "mau": []})


def _gui(ngay, bp, ma):
	"""Gửi lịch qua hàm thật nhưng chỉ trên các dòng lịch do ca tạo (Codex #690: gui_lich đọc cả
	tuần của bộ phận, dòng Nháp thật không gán điểm làm cũng bị chuyển Đã gửi)."""
	goc = cc.dong_lich
	with patch.object(cc, "dong_lich", lambda loc, chi_ma=None: goc(loc, list(ma))):
		return cc.gui_lich(ngay, "d-kt", bp)


def _nhap_that(ma):
	"""Số dòng lịch Nháp thật (ngoài các dòng của ca) để chứng minh ca không đổi lịch thật."""
	return frappe.db.count(cc.DT_LICH, {"trang_thai": cc.NHAP, "name": ["not in", list(ma) or [""]]})


def _viec(lich):
	ds = frappe.get_all(cv.DT, filters={"lich_ca": ["in", lich]}, fields=["name", "ma_viec", "trang_thai"], limit_page_length=0)
	for v in ds:
		if (cv.DT, v.name) not in nen._DA_TAO:
			nen._DA_TAO.append((cv.DT, v.name))
	return {v.ma_viec: v for v in ds}


@ca("v752 Công việc trên ERPNext thật: dựng việc một lần dù gọi hai lần; Ra ca bị chặn khi còn việc; Đã xong cần ảnh thì phải có ảnh; Không làm được vẫn Ra ca (1A); bấm lại không ghi đè")
def _chan_ra():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd = _cd_ca(ip)
	cvc = _cv_ca()
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	nay = str(frappe.utils.getdate(frappe.utils.nowdate()))
	tb = "a" * 8 + tag + "b" * 10
	that = frappe.db.count(cv.DT, {"diem": ["!=", "d-kt"]})
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_ip", lambda: ip), patch.object(cc, "toi", lambda: ho), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), patch.object(cv, "cai_dat", lambda: cvc):
		a = cc._xep_them(nay, "sang-kt", nv[0], "d-kt")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, a))
		nhap = _nhap_that([a])
		la("gửi đúng một dòng lịch của ca", _gui(nay, bp, [a])["so"], 1)
		la("lịch Nháp thật giữ nguyên", _nhap_that([a]), nhap)
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 06:05:00" % nay)
		la("vào ca", r["loai"], "Vào ca")
		dong = cc.dong_lich({"name": a})
		la("dựng hai việc", cv.dam_bao(dong, cvc), 2)
		la("gọi lại không dựng thêm", cv.dam_bao(dong, cvc), 0)
		v = _viec([a])
		la("hai việc Chưa làm", sorted((k, x.trang_thai) for k, x in v.items()), [("v-ban", cv.CHUA), ("v-den", cv.CHUA)])
		the = cv.cho_cua_toi(ho, dong[0], "%s 14:00:00" % nay)
		la("thẻ trên màn Chấm công", (the["tong"], the["xong"], the["con_chan"]), (2, 0, 2))
		try:
			cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 14:35:00" % nay)
			dung("Ra ca phải bị chặn khi còn việc", False)
		except frappe.ValidationError as e:
			frappe.clear_messages()
			dung("câu chặn nói số việc: %s" % e, "Còn 2 việc" in str(e))
		la("chưa ghi Ra ca", (frappe.db.get_value(cc.DT_LICH, a, "ra_luc"), frappe.db.count(cc.DT_LUOT, {"nhan_vien": nv[0], "loai": "Ra ca"})), (None, 0))
		r = cv._danh_dau(ho, v["v-ban"].name, "xong", None, None, None, bay_gio="%s 14:20:00" % nay)
		la("Lau bàn xong, đúng hạn, ghi người bấm", (r["viec"]["tt"], r["viec"]["ai_xong"]), (cv.XONG, ho.ho_ten))
		r = cv._danh_dau(ho, v["v-ban"].name, "khong", "bấm lại", None, None, bay_gio="%s 14:21:00" % nay)
		la("bấm lại không ghi đè", (r.get("da_co"), frappe.db.get_value(cv.DT, v["v-ban"].name, "trang_thai")), (1, cv.XONG))
		try:
			cv._danh_dau(ho, v["v-den"].name, "xong", None, None, None, bay_gio="%s 14:22:00" % nay)
			dung("việc cần ảnh mà không có ảnh phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		try:
			cv._danh_dau(ho, v["v-den"].name, "khong", "x", None, None, bay_gio="%s 14:22:00" % nay)
			dung("lý do quá ngắn phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		r = cv._danh_dau(ho, v["v-den"].name, "khong", "Bóng đèn hỏng, đã báo quản lý", None, None, bay_gio="%s 14:23:00" % nay)
		la("Không làm được", r["viec"]["tt"], cv.KHONG)
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 14:35:00" % nay)
		la("hết việc chưa làm thì Ra ca được", (r["loai"], r["lich_ca"]), ("Ra ca", a))
		# Người ngoài ca không đánh dấu được việc của ca này.
		hs2, nv2, _bp2, _t2, _d2 = _chuyen(tag + "x")
		ho2 = frappe._dict(frappe.db.get_value(hs_m.DT, hs2[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))
		try:
			cv._danh_dau(ho2, v["v-den"].name, "khong", "không phải ca của tôi", None, None, bay_gio="%s 14:30:00" % nay)
			dung("người ngoài ca phải bị chặn", False)
		except frappe.PermissionError:
			frappe.clear_messages()
	la("việc thật trên site giữ nguyên", frappe.db.count(cv.DT, {"diem": ["!=", "d-kt"]}), that)


@ca("v752 chấm điểm và điểm tháng trên ERPNext thật: không tự chấm việc của mình; quản lý khác chấm 8; Không làm được chờ xét không tính; video lưu riêng tư và xoá khi quá hạn giữ; việc chưa làm của cấu hình bị bỏ thì thôi giao")
def _diem():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd = _cd_ca(ip)
	cvc = _cv_ca()
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	nay, mai = str(hn), str(frappe.utils.add_days(hn, 1))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: ho), patch.object(cc, "la_quan_ly", lambda *a, **k: True), \
			patch.object(cc, "la_ke_toan_gd", lambda *a, **k: False), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), patch.object(cv, "cai_dat", lambda: cvc):
		a = cc._xep_them(nay, "sang-kt", nv[0], "d-kt")["ma"]
		b = cc._xep_them(mai, "sang-kt", nv[0], "d-kt")["ma"]
		nen._DA_TAO += [(cc.DT_LICH, a), (cc.DT_LICH, b)]
		nhap = _nhap_that([a, b])
		_gui(nay, bp, [a, b])
		_gui(mai, bp, [a, b])
		la("lịch Nháp thật giữ nguyên", _nhap_that([a, b]), nhap)
		cv.dam_bao(cc.dong_lich({"name": ["in", [a, b]]}), cvc)
		v = _viec([a])
		mp4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
		cv._danh_dau(ho, v["v-ban"].name, "xong", None, None, "data:video/mp4;base64," + base64.b64encode(mp4).decode(), bay_gio="%s 13:00:00" % nay)
		x = frappe.db.get_value(cv.DT, v["v-ban"].name, ["tep", "loai_tep"], as_dict=True)
		f = frappe.db.get_value("File", {"file_url": x.tep}, ["is_private", "attached_to_name"], as_dict=True)
		la("video riêng tư, gắn đúng việc", (x.loai_tep, f.is_private, f.attached_to_name), ("video", 1, v["v-ban"].name))
		cv._danh_dau(ho, v["v-den"].name, "khong", "Bóng đèn hỏng", None, None, bay_gio="%s 13:01:00" % nay)
		try:
			cv.cham_diem(v["v-ban"].name, 8, "")
			dung("không tự chấm việc của mình", False)
		except frappe.PermissionError:
			frappe.clear_messages()
		khac = frappe._dict(name="HS-KHAC", nhan_vien="EMP-KHAC-%s" % tag, ho_ten="Quản lý Mẫu")
		with patch.object(cc, "toi", lambda: khac):
			r = cv.cham_diem(v["v-ban"].name, 8, "Còn vết ở góc")
		la("quản lý khác chấm 8", (r["diem_so"], r["nhan_xet"]), (8, "Còn vết ở góc"))
		kq = cv.lam_diem_thang(nay[:7], None, (True, set(), set()), [a], bay_gio="%s 23:00:00" % nay)
		ng = [x for x in kq["nguoi"] if x["nhan_vien"] == nv[0]]
		la("điểm tháng: một việc 8 điểm, Không làm được chờ xét không tính", (ng[0]["so"], ng[0]["tb"], ng[0]["dat"]), (1, 8.0, 1))
		da = cv.xoa_video_cu([v["v-ban"].name], bay_gio="%s 13:00:00" % str(frappe.utils.add_days(hn, 31)))
		la("quá 30 ngày thì xoá video", (da, frappe.db.get_value(cv.DT, v["v-ban"].name, "tep"), frappe.db.exists("File", {"file_url": x.tep})), ([v["v-ban"].name], None, None))
		vb = _viec([b])
		n = cv._thoi_giao({("q-kt", "v-den")}, chi_ma=[x.name for x in vb.values()] + [v["v-den"].name])
		la("thôi giao một việc chưa làm của ngày mai, việc đã báo hôm nay giữ nguyên", (n, sorted(_viec([b])), frappe.db.get_value(cv.DT, v["v-den"].name, "trang_thai")),
			(1, ["v-ban"], cv.KHONG))
		# Codex #690: ca đã huỷ hợp lệ (bỏ người khỏi ca trước giờ vào) thì việc chưa làm không tính điểm.
		kq0 = cv.lam_diem_thang(mai[:7], None, (True, set(), set()), [b], bay_gio="%s 23:00:00" % mai)
		la("ca ngày mai quá hạn chưa làm: 0 điểm", [(x["nhan_vien"], x["tb"]) for x in kq0["nguoi"]], [(nv[0], 0.0)])
		with patch.object(cc, "_kiem_quan_ly", lambda *a, **k: None):
			cc.xep_bo(b)
		la("dòng lịch đã huỷ", frappe.db.get_value(cc.DT_LICH, b, "trang_thai"), cc.HUY)
		kq1 = cv.lam_diem_thang(mai[:7], None, (True, set(), set()), [b], bay_gio="%s 23:00:00" % mai)
		la("ca đã huỷ không tính điểm, không vào danh sách dưới mức", kq1["nguoi"], [])
