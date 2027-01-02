"""v1252 báo số tiếng còn phải làm, trên ERPNext THẬT: đọc đúng cột, cùng số với Bảng chấm công, lượt chấm trả câu báo.

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo; không tin nào ra ngoài (thong_bao.gui là bản giả)."""

from unittest.mock import patch

import frappe

from vagabond import bao_cham_cong as b
from vagabond import cham_cong as cc
from vagabond import gio_thang as g
from vagabond import ho_so_nhan_su as hs_m
from vagabond import nghi_tuan_ns as nt
from vagabond import thong_bao as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung
from vagabond.khung.kiem_that.thu_tang_ca_957 import _loi


@ca("v1252 thật: Ra ca của Ca phát sinh trả câu số tiếng tháng, gửi cho chính người bấm, số khớp Bảng chấm công; ca có lịch thì không; vào làm giữa tháng thì không nói còn thiếu")
def _ra_ca():
	xep, goi = [], []
	with _dung() as h, patch.object(b, "xep", lambda luot, ds: xep.append((luot, ds))), patch.object(b, "_giam_doc", lambda: set()), patch.object(g, "TU_THANG", "2000-01"), \
			patch.object(tb, "gui", lambda u, td, than, duong="/bep", tag=None, nut=None, giu_phut=None: goi.append((u, td, than, duong)) or {"gui": 1}):
		nv = h.nv[0]
		frappe.db.set_value("Employee", nv, "date_of_joining", "2020-01-01")
		v = h.bam(2, "08:00")
		with patch.object(g, "TU_THANG", "2999-01"):
			la("trước tháng bắt đầu báo: ca đầu đang làm không có số nào", cc.ps_thang_cua(nv, h.ngay[2], h.cd, h.bg), None)
		dung("vào ca: có câu, nói chưa tính ca đang làm", "đã làm 0/" in v["gio_thang"] and "Chưa tính ca đang làm" in v["gio_thang"])
		r = h.bam(2, "16:30")
		dung("ra ca: đã làm 8,5 tiếng, còn phải làm", "đã làm 8,5/" in r["gio_thang"] and "còn phải làm" in r["gio_thang"])
		lich = frappe.db.get_value(cc.DT_LICH, r["lich_ca"], ["name", "ngay", "ra_luc"], as_dict=True)
		p = cc.ps_thang_cua(nv, lich.ngay, h.cd, lich.ra_luc)
		kt = cc.lam_bang_cong("thang", thang=str(lich.ngay)[:7], chi_ma=[lich.name], bay_gio=str(lich.ra_luc))["nguoi"][0]["tong"]
		la("cùng số Bảng chấm công", (p["gio"], p["can"], p["thieu"], p["con"]), (kt["gio_ps"], kt["can_ps_gio"], kt["thieu_ps_gio"], kt["thieu_ps_gio"]))
		goi.clear()
		b.gui_tin(*xep[-1])
		la("tin tới đúng người bấm", [(x[0], x[1], x[3]) for x in goi if x[3] == "/cham-cong"],
			[(frappe.db.get_value(cc.DT_LUOT, xep[-1][0], "nguoi_dung"), "Còn %s tiếng" % g.so(p["con"]), "/cham-cong")])
		frappe.db.set_value("Employee", nv, "date_of_joining", lich.ngay if str(lich.ngay)[8:] != "01" else frappe.utils.add_days(lich.ngay, 1))
		x = cc.ps_thang_cua(nv, lich.ngay, h.cd, lich.ra_luc)
		la("vào làm giữa tháng", (x["moi_vao"], "còn phải làm" in x["cau"]), (1, False))
	with _dung() as h, patch.object(b, "xep", lambda luot, ds: None), patch.object(g, "TU_THANG", "2000-01"):
		h.xep(0)
		la("ca có lịch: không câu", (h.bam(0, "05:58")["gio_thang"], h.bam(0, "14:31")["gio_thang"]), ("", ""))


@ca("v1252 thật: khai nghỉ hai ngày một tuần thì chuẩn, số thiếu, số công của Bảng chấm công, màn Chấm công cùng đổi theo; người khác không đổi; tháng đã khoá, không phải Kế toán, giám đốc thì chặn, ô cũ giữ nguyên")
def _nghi_hai_ngay():
	with _dung() as h, patch.object(nt, "TU_THANG", "2000-01"):
		nv = h.nv[0]
		h.bam(2, "08:00")
		lich = h.bam(2, "16:30")["lich_ca"]
		th = str(h.ngay[2])[:7]
		bg = cc.luc("%s 23:00:00" % h.ngay[2])
		doc = lambda: (cc.lam_bang_cong("thang", thang=th, chi_ma=[lich], bay_gio=str(bg))["nguoi"][0], cc.ps_thang_cua(nv, h.ngay[2], h.cd, bg))  # noqa: E731
		mot, hai = [cc.chuan_thang_ps(th, h.cd, n)["gio_thang"] for n in (1, 2)]
		n, p = doc()
		la("chưa khai: một ngày", (n["tong"]["can_ps_gio"], p["can"], n["nghi"]["so"], n["nghi"]["khai"]), (mot, mot, 1, 0))
		with patch.object(cc, "_hom_nay", lambda: h.ngay[2]):
			dung("không phải Kế toán, giám đốc", "Kế toán" in _loi(nt.luu, nv, 2, th))
			with patch.object(cc, "la_ke_toan_gd", lambda *a: True):
				dung("số ngày lạ", "một ngày hoặc hai ngày" in _loi(nt.luu, nv, 3, th))
				la("khai", nt.luu(nv, 2, th), {"ok": 1, "so": 2, "tu": th})
				n, p = doc()
				la("hai nơi cùng chuẩn mới", (n["tong"]["can_ps_gio"], p["can"], p["thieu"], n["nghi"]["so"], n["nghi"]["khai"]), (hai, hai, round(hai - 8.5, 2), 2, 1))
				la("giờ, công của ngày làm không đổi", (n["tong"]["gio_ps"], n["tong"]["cong"]), (8.5, 1.062))
				dung("có nhật ký", "Đổi ngày nghỉ mỗi tuần" in frappe.db.get_value(hs_m.DT, h.ho[0].name, "nhat_ky"))
				ky = frappe.db.get_value(cc.DT_KY, {"thang": th}, "name")
				dung("tháng của ca bench chưa có kỳ công", not ky)
				k = frappe.get_doc({"doctype": cc.DT_KY, "thang": th, "khoa": 1})
				k.flags.vgb_cc_ky = True
				k.insert(ignore_permissions=True)
				nen._DA_TAO.append((cc.DT_KY, k.name))
				dung("đã khoá", "đã khoá" in _loi(nt.luu, nv, 1, th))
				la("ô giữ nguyên", nt.moc(frappe.db.get_value(hs_m.DT, h.ho[0].name, "nghi_tuan")), {th: 2})


@ca("v1252 thật (Codex #1287): ngày nghỉ từ phiếu Onboard: đề xuất lại vì đổi chức danh thì chuẩn giữ hai ngày; duyệt lại có đổi ngày nghỉ thì áp từ tháng đang duyệt, tháng trước giữ; Kế toán khai tay rồi thì duyệt lại không đè")
def _onboard_de_xuat_lai():
	from vagabond import onboard as ob
	from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan, _du, _ung_vien

	with _dung() as h, patch.object(nt, "TU_THANG", "2000-01"), patch.object(cc, "_hom_nay", lambda: h.ngay[2]):
		nv, ho = h.nv[0], h.ho[0].name
		h.bam(2, "08:00")
		h.bam(2, "16:30")
		th, bg = str(h.ngay[2])[:7], cc.luc("%s 23:00:00" % h.ngay[2])
		truoc = str(frappe.utils.add_days(th + "-01", -1))[:7]
		mot, hai = [cc.chuan_thang_ps(th, h.cd, n)["gio_thang"] for n in (1, 2)]
		can = lambda: cc.ps_thang_cua(nv, h.ngay[2], h.cd, bg)["can"]  # noqa: E731
		bp = _bo_phan()
		uv = _ung_vien(bp)
		r = ob.luu(uv, _du(bp, ngay_nghi=nt.HAI_NGAY), 0, 1)
		ma = r["ma"]
		frappe.db.set_value(hs_m.DT, ho, {"onboard": ma, "email": "thu@example.com", "sdt": "0900000111"})
		la("chờ duyệt lần đầu: chưa áp", can(), mot)
		r = ob.duyet(ma, r["ban_luu"])
		la("đã duyệt: hai ngày", (r["trang_thai"], can()), (ob.DA_DUYET, hai))
		# Giống hồ sơ có từ trước bản này: chưa ghi lại giá trị nào.
		frappe.db.set_value(hs_m.DT, ho, "nghi_tuan", "")
		r = ob.luu(uv, _du(bp, ngay_nghi=nt.HAI_NGAY, chuc_danh="Nhân viên thử hai"), r["ban_luu"], 1)
		la("đề xuất lại, đang Chờ duyệt: chuẩn giữ nguyên", (r["trang_thai"], can()), (ob.CHO_DUYET, hai))
		r = ob.duyet(ma, r["ban_luu"])
		la("duyệt lại: vẫn hai ngày", can(), hai)
		r = ob.luu(uv, _du(bp, ngay_nghi="Nghỉ chủ nhật"), r["ban_luu"], 1)
		la("đề xuất đổi ngày nghỉ, chưa duyệt: chưa đổi", can(), hai)
		r = ob.duyet(ma, r["ban_luu"])
		la("duyệt đổi ngày nghỉ: tháng này một ngày, tháng trước vẫn hai", (can(), nt.so_ngay(nt.cua([nv])[nv], truoc)), (mot, 2))
		# Chiều ngược lại, hồ sơ mới chỉ ghi nhớ nghỉ một ngày: duyệt sang hai ngày thì tháng trước vẫn một.
		frappe.db.set_value(hs_m.DT, ho, "nghi_tuan", "")
		r = ob.luu(uv, _du(bp, ngay_nghi=nt.HAI_NGAY), r["ban_luu"], 1)
		r = ob.duyet(ma, r["ban_luu"])
		la("một sang hai ngày: tháng này hai, tháng trước vẫn một", (can(), nt.so_ngay(nt.cua([nv])[nv], truoc)), (hai, 1))
		r = ob.luu(uv, _du(bp, ngay_nghi="Nghỉ chủ nhật"), r["ban_luu"], 1)
		r = ob.duyet(ma, r["ban_luu"])
		with patch.object(cc, "la_ke_toan_gd", lambda *a: True):
			nt.luu(nv, 2, th)
		r = ob.luu(uv, _du(bp, ngay_nghi="Nghỉ chủ nhật", chuc_danh="Nhân viên thử ba"), r["ban_luu"], 1)
		r = ob.duyet(ma, r["ban_luu"])
		la("đã khai tay: duyệt lại ô khác không đè", (r["trang_thai"], can()), (ob.DA_DUYET, hai))
