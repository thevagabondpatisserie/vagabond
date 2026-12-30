"""v1252 báo số tiếng còn phải làm, trên ERPNext THẬT: đọc đúng cột, cùng số với Bảng chấm công, lượt chấm trả câu báo.

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo; không tin nào ra ngoài (thong_bao.gui là bản giả)."""

from unittest.mock import patch

import frappe

from vagabond import bao_cham_cong as b
from vagabond import cham_cong as cc
from vagabond import gio_thang as g
from vagabond import thong_bao as tb
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung


@ca("v1252 thật: Ra ca của Ca phát sinh trả câu số tiếng tháng, gửi cho chính người bấm, số khớp Bảng chấm công; ca có lịch thì không; vào làm giữa tháng thì không nói còn thiếu")
def _ra_ca():
	xep, goi = [], []
	with _dung() as h, patch.object(b, "xep", lambda luot, ds: xep.append((luot, ds))), patch.object(b, "_giam_doc", lambda: set()), patch.object(g, "TU_THANG", "2000-01"), \
			patch.object(tb, "gui", lambda u, td, than, duong="/bep", tag=None, nut=None, giu_phut=None: goi.append((u, td, than, duong)) or {"gui": 1}):
		nv = h.nv[0]
		frappe.db.set_value("Employee", nv, "date_of_joining", "2020-01-01")
		v = h.bam(2, "08:00")
		dung("vào ca: có câu, nói chưa tính ca đang làm", "Chưa tính ca đang làm" in v["gio_thang"])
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
		h.xep(0)
		la("ca có lịch: không câu", (h.bam(0, "06:00")["gio_thang"], h.bam(0, "14:31")["gio_thang"]), ("", ""))
