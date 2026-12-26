"""v1079 báo giám đốc, quản lý khi nhân viên vào ca, ra ca, trên ERPNext THẬT: lượt chấm nào thì báo, ai nhận, nội dung đọc
từ bản ghi thật, công tắc tắt riêng.

Luật bench #592: người, bộ phận, tài khoản, dòng lịch do ca tự tạo; vai giám đốc thay bằng tài khoản giả; không tin nào ra
ngoài (thong_bao.gui là bản giả, việc nền chỉ được ghi lại rồi ca tự gọi)."""

from unittest.mock import patch

import frappe

from vagabond import bao_cham_cong as b
from vagabond import cham_cong as cc
from vagabond import thong_bao as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung

_that = cc.quan_ly_cua     # bản thật, vì _dung thay hàm này bằng bản giả


def _tk(ten, enabled=1):
	u = frappe.get_doc({"doctype": "User", "email": "km-bao-%s@example.test" % frappe.generate_hash(length=8), "first_name": ten,
		"send_welcome_email": 0, "enabled": enabled})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	return u.name


@ca("v1079 thật: Vào ca, Ra ca báo giám đốc và người phụ trách, đủ tên, bộ phận, ca, điểm; người vừa bấm, tài khoản đã khoá, người đã tắt không nhận; nghỉ giữa ca không báo; vào lại sau Ra ca có báo")
def _bao():
	xep, goi = [], []
	with _dung() as h, patch.object(b, "xep", lambda luot, ds: xep.append((luot, ds))), \
			patch.object(tb, "gui", lambda u, td, than, duong="/bep", tag=None, nut=None, giu_phut=None: goi.append((u, td, than, duong, tag)) or {"gui": 1}):
		gd, ql, khoa = _tk("Giám đốc thử"), _tk("Quản lý thử"), _tk("Đã khoá", 0)
		h.cd["bo_phan"][h.bp]["phu_trach"] = [ql, khoa]
		a, c = h.xep(0), h.xep(1)
		bam = lambda *x, **k: (h.bam(*x, **k), b.gui_tin(*xep[-1]))[1]
		with patch.object(b, "_giam_doc", lambda: {gd}):
			la("hai người nhận", bam(0, "06:12"), 2)
			la("đúng người", sorted(x[0] for x in goi), sorted([gd, ql]))
			_u, td, than, duong, tag = goi[0]
			la("tiêu đề", td, "Vào ca 06:12 · %s" % h.ho[0].ho_ten)
			from vagabond.onboard import _ten_bp
			la("nội dung", than, "%s · Sáng Kiểm Thử (06:00 - 14:30)\nĐiểm chấm công: Điểm Kiểm Thử\nĐi muộn 12 phút" % _ten_bp(h.bp))
			la("mở đúng ca", (duong, tag), ("/bang-cham-cong?ca=%s" % a, "chamcong:%s" % xep[0][0]))
			so = len(xep)
			h.bam(0, "11:00", "nghi")
			h.bam(0, "11:20")
			la("nghỉ giữa ca rồi vào lại: không báo", len(xep), so)
			frappe.defaults.set_user_default(b.KHOA_TAT, "1", user=ql)
			del goi[:]
			la("quản lý tắt thì chỉ còn giám đốc", (bam(0, "14:31"), [x[0] for x in goi]), (1, [gd]))
			dung("ra ca có giờ vào, ra", "Vào 06:12, ra 14:31" in goi[0][2])
			del goi[:]
			la("vào lại sau Ra ca: có báo", (bam(0, "14:40"), goi[0][1][:13]), (1, "Vào lại 14:40"))
			frappe.db.set_value(cc.DT_LUOT, xep[-1][0], "nguoi_dung", gd)
			la("không báo chính người vừa bấm", b.gui_tin(*xep[-1]), 0)
			# hai ca nối tiếp: một lần Ra ca, tin ghi cả hai ca
			d = h.xep(1, 1)
			h.bam(1, "06:00")
			del goi[:]
			bam(1, "21:05")
			la("hai ca nối tiếp", (xep[-1][1], "Sáng Kiểm Thử" in goi[0][2] and "Tối Kiểm Thử" in goi[0][2], "Vào 06:00, ra 21:05" in goi[0][2]), ([c, d], True, True))
			# không có ca trong lịch
			del goi[:]
			bam(2, "10:59")
			dung("Ca phát sinh", "Ca phát sinh" in goi[0][2] and "23:59" not in goi[0][2])
			la("ca đã xoá thì thôi, không lỗi", b.gui_tin("khong-co", ["khong-co"]), 0)


@ca("v1079 thật: hai ca ở hai điểm có phụ trách riêng: Ra ca một lần báo cả hai người, mỗi người đúng ca của mình; đến sớm rồi Vào ca thì phụ trách điểm của Ca phát sinh cũng được báo")
def _hai_diem():
	xep, goi = [], {}
	with _dung() as h, patch.object(b, "xep", lambda luot, ds: xep.append((luot, ds))), patch.object(b, "_giam_doc", lambda: set()), \
			patch.object(tb, "gui", lambda u, td, than, duong="/bep", tag=None, nut=None, giu_phut=None: goi.update({u: (td, duong)}) or {"gui": 1}):
		mot, hai = _tk("Phụ trách điểm một"), _tk("Phụ trách điểm hai")
		h.cd["bo_phan"][h.bp]["phu_trach"] = []
		h.cd["diem"][0]["phu_trach"] = mot
		h.cd["diem"].append(dict(h.cd["diem"][0], ma="d-km2", ten="Điểm Hai Kiểm Thử", phu_trach=hai))
		a, c = h.xep(0), h.xep(0, 1, diem="d-km2")
		ten = h.ho[0].ho_ten
		h.bam(0, "06:00")
		h.bam(0, "21:05")
		la("báo hai người", (xep[-1][1], b.gui_tin(*xep[-1])), ([a, c], 2))
		la("đúng ca của mình", (goi[mot], goi[hai]), (("Ra ca %s · %s" % (str(h.doc(a).ra_luc)[11:16], ten), "/bang-cham-cong?ca=%s" % a),
			("Ra ca 21:05 · %s" % ten, "/bang-cham-cong?ca=%s" % c)))
		d = h.xep(1)
		ps = h.bam(1, "04:30")["lich_ca"]
		frappe.db.set_value(cc.DT_LICH, ps, "diem", "d-km2")
		h.bam(1, "05:50")
		goi.clear()
		la("đến sớm: hai ca", (sorted(xep[-1][1]), b.gui_tin(*xep[-1])), (sorted([ps, d]), 2))
		la("ca nào người đó", (goi[mot], goi[hai]), (("Vào ca 05:50 · %s" % ten, "/bang-cham-cong?ca=%s" % d), ("Ra ca 05:50 · %s" % ten, "/bang-cham-cong?ca=%s" % ps)))


@ca("v1079 thật: người nhận mở được ca từ thông báo; công tắc chỉ cho giám đốc, người phụ trách và chỉ đổi của chính mình")
def _quyen():
	truoc = frappe.session.user
	with _dung() as h:
		ql, nv = _tk("Quản lý thử"), _tk("Nhân viên thử")
		h.cd["bo_phan"][h.bp]["phu_trach"] = [ql]
		a = h.xep(0)
		h.bam(0, "06:00")
		la("một nguồn với Bảng chấm công", b.nguoi_quan_ly(h.cd, h.bp, "d-km"), {ql})
		with patch.object(cc, "_vai", lambda *x: {"Employee"}), patch.object(cc, "quan_ly_cua", _that):
			try:
				frappe.set_user(ql)
				la("mở được ca", cc.chi_tiet_ca(a)["ma"], a)
				la("mặc định bật", (b.cua_toi()["nhan"], b.cua_toi()["giam_doc"], b.cua_toi()["bat"]), (1, 0, 1))
				la("tắt, bật", (b.dat(0)["bat"], b.dat(1)["bat"]), (0, 1))
				frappe.set_user(nv)
				la("nhân viên thường không có công tắc", b.cua_toi()["nhan"], 0)
				try:
					b.dat(0)
					dung("phải chặn", False)
				except frappe.PermissionError:
					frappe.clear_messages()
			finally:
				frappe.set_user(truoc)
