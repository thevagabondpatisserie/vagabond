"""v950 Đổi một ca đã xếp trên ERPNext THẬT.

Tầng khung chốt thứ tự gọi. Tầng này hỏi điều bản giả không trả lời được: bỏ ca cũ rồi thêm ca mới có thật
sự lùi trọn khi thêm không được (trùng giờ, sai bộ phận) hay không, dòng Nháp bị xoá có sống lại không.

Luật bench #592: người, bộ phận, dòng lịch đều do ca tự tạo, cài đặt là khối giả qua patch, điểm lưu của nen.py.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi


@ca("v950 đổi ca đã xếp trên ERPNext thật: đổi ca Nháp, đổi người ca Đã gửi thì dòng cũ Đã huỷ và dòng mới Nháp đúng người; người mới trùng giờ thì cả ca Nháp lẫn ca Đã gửi còn nguyên; bảng tuần trả ca ở điểm khác riêng")
def _doi_ca():
	hs, nv, bp, _ = _nguoi(uuid.uuid4().hex[:6], 2)
	cd = _cd()
	cd["diem"].append(dict(cd["diem"][0], ma="d-km2", ten="Điểm Kiểm Thử Hai"))
	cd["diem"][0]["can_10"] = 2
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)

	def con():
		return sorted((r.nhan_vien, r.ca, r.trang_thai) for r in cc.dong_lich({"nhan_vien": ["in", nv], "ngay": str(t), "trang_thai": ["!=", cc.HUY]}))

	def nho(ma):
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma

	goc_bp = cc._bo_phan_dang_lam
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {bp}, set())), patch.object(cc, "_mau_tho", lambda: []), \
		patch.object(cc, "_bo_phan_dang_lam", lambda chi_nv=None: goc_bp(nv)):
		a = nho(cc.xep_them(str(t), "sang-km", nv[0], "d-km")["ma"])
		b = nho(cc.xep_doi(a, ca="toi-km")["ma"])
		la("đổi ca Nháp: một dòng, ca mới", con(), [(nv[0], "toi-km", cc.NHAP)])
		la("giữ điểm", frappe.db.get_value(cc.DT_LICH, b, "diem"), "d-km")

		c = nho(cc.xep_them(str(t), "toi-km", nv[1], "d-km")["ma"])
		truoc = con()
		for trang_thai in (cc.NHAP, cc.DA_GUI):
			frappe.db.set_value(cc.DT_LICH, b, "trang_thai", trang_thai)
			truoc = con()
			try:
				cc.xep_doi(b, nhan_vien=nv[1])
				dung("người mới trùng giờ phải bị chặn", False)
			except frappe.ValidationError as e:
				frappe.clear_messages()
				dung("báo trùng giờ", "cùng giờ" in str(e))
			la("ca cũ %s còn nguyên" % trang_thai, con(), truoc)
			dung("đúng dòng cũ", frappe.db.exists(cc.DT_LICH, b))

		cc.xep_bo(c)
		d = nho(cc.xep_doi(b, nhan_vien=nv[1])["ma"])
		la("ca Đã gửi cho người khác: dòng mới Nháp", con(), [(nv[1], "toi-km", cc.NHAP)])
		la("dòng cũ Đã huỷ để báo lại khi gửi lịch", frappe.db.get_value(cc.DT_LICH, b, "trang_thai"), cc.HUY)

		e = nho(cc.xep_them(str(t), "sang-km", nv[0], "d-km2")["ma"])
		kq = cc.xep_lich_xem(str(t), "d-km", bp)
		la("lịch điểm đang xem", [r["ma"] for r in kq["dong"]], [d])
		la("ca ở điểm khác", [(r["nhan_vien"], r["ten_diem"]) for r in kq["dong_khac"]], [(nv[0], "Điểm Kiểm Thử Hai")])
		la("số cần của cả điểm không trả cho người chỉ thấy một bộ phận", kq["can_gio"], {"10": None, "15": None, "19": None})
		dung("dòng điểm khác không đổi", frappe.db.get_value(cc.DT_LICH, e, "trang_thai") == cc.NHAP)
	dung("hồ sơ của ca còn", all(frappe.db.exists("Vagabond Ho So Nhan Su", x) for x in hs))
