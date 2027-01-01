"""v1146 trên ERPNext THẬT: chưa chốt phiếu Đếm hôm nay thì Ra ca bị chặn, chốt xong thì Ra ca được.

Người, lịch, kho, món, phiếu đều do ca tạo; kho thử đóng vai kho bếp của bộ phận thử. Không đọc,
không ghi Cài đặt nhân sự thật, không chạm lịch hay phiếu thật.
"""
import time
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import cong_viec as cv
from vagabond import ho_so_nhan_su as hs_m
from vagabond import kiem_ke, viec_tu_dong
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.tat_lo_545 import _phieu, _ton
from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca, _chuyen
from vagabond.khung.kiem_that.thu_cong_viec_752 import _gui
from vagabond.khung.kiem_that.thu_kho_dich_512 import _mon


@ca("v1146 thật: chưa đếm thì không Ra ca, mở phiếu mà chưa chốt vẫn chặn, chốt xong tồn đổi và Ra ca được")
def _chan_ra():
	cty = cong_ty()
	kho = _kho_rieng(cty, "1146P")[0]
	mon = [_mon("NVLT-KT1146" + x) for x in "AB"]
	for m in mon:
		if not khong_nem("nhập " + m, lambda m=m: _phieu(cty, kho, m, 100, "Material Receipt", 300)):
			return
	time.sleep(1.2)
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd, cvc = _cd_ca(ip), cv.lay_cai_dat({"cai_dat": {"chan_ra": 0, "bao_khong": 0}})
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	nay = str(frappe.utils.getdate(frappe.utils.nowdate()))
	tb = "a" * 8 + tag + "b" * 10

	def cham(gio):
		return cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s %s:00" % (nay, gio))

	def bi_chan(ten):
		try:
			cham("14:35")
			dung(ten + ": phải bị chặn", False)
		except frappe.ValidationError as e:
			frappe.clear_messages()
			dung("%s: %s" % (ten, e), "chưa đếm xong 2 món" in str(e))
		la(ten + ": chưa ghi Ra ca", frappe.db.get_value(cc.DT_LICH, a, "ra_luc"), None)
	tk = frappe.db.get_value("Company", cty, "stock_adjustment_account")
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_ip", lambda: ip), patch.object(cc, "toi", lambda: ho), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), patch.object(cv, "cai_dat", lambda: cvc), \
			patch.object(viec_tu_dong, "bat", lambda ma: True), patch.object(kiem_ke, "kho_dem_ngay", lambda: [kho]), \
			patch.object(kiem_ke, "la_kho_bep_dem", lambda t: t == kho), patch("vagabond.hach_toan_kiem_ke.tai_khoan", lambda cty: (tk, tk)), \
			patch.object(kiem_ke, "kho_dem_cua_phong", lambda p, ds: ds[0] if p == bp else None):
		a = cc._xep_them(nay, "sang-kt", nv[0], "d-kt")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, a))
		_gui(nay, bp, [a])
		la("vào ca không bị chặn", cham("06:05")["loai"], "Vào ca")
		bi_chan("chưa mở phiếu")
		# Codex #1402: lịch xếp trước khi chuyển bộ phận còn ghi bộ phận cũ; hồ sơ hiện tại quyết.
		frappe.db.set_value(cc.DT_LICH, a, "bo_phan", None, update_modified=False)
		bi_chan("lịch không còn đúng bộ phận")
		frappe.db.set_value(cc.DT_LICH, a, "bo_phan", bp, update_modified=False)
		# v1332: các lối vòng. Nghỉ giữa ca sát giờ hết ca, rồi xin bổ sung giờ ra.
		from vagabond import yeu_cau_ns as yc
		for ten, ham in (("nghỉ sát giờ", lambda: cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 13:40:00" % nay, y="nghi")),
				("bổ sung giờ ra", lambda: yc._gui(ho, "bo_sung", {"lich_ca": a, "gio_ra": "14:00", "ly_do": "Quên bấm"}, bay_gio="%s 23:30:00" % nay))):
			try:
				ham()
				dung(ten + ": phải bị chặn", False)
			except frappe.ValidationError as e:
				frappe.clear_messages()
				dung("%s: %s" % (ten, e), "chưa đếm xong 2 món" in str(e))
		la("lịch chưa đổi", tuple(frappe.db.get_value(cc.DT_LICH, a, ["nghi_tu", "ra_luc", "sua_ra"])), (None, None, None))
		# Codex #1143: phiếu lập tay chép đúng ghi chú của máy, gửi thẳng Chờ duyệt, không mở khoá Ra ca.
		gia = frappe.get_doc({"doctype": "Phieu Kiem Ke", "kho": kho, "ngay_kiem": nay, "pham_vi": "Tất cả", "trang_thai": "Chờ duyệt",
			"ghi_chu": kiem_ke.GHI_CHU_LICH % nay, "vgb_may_chia": 1, "items": [{"item_code": mon[0], "item_name": mon[0], "dvt": "Gram", "so_luong": 0, "da_dem": 0}]})
		gia.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Phieu Kiem Ke", gia.name))
		bi_chan("phiếu lập tay giả làm phiếu máy chia")
		r = kiem_ke.mo_phieu_hom_nay(kho)
		nen._DA_TAO.append(("Phieu Kiem Ke", r["name"]))
		bi_chan("mở phiếu mà chưa đếm")
		p = frappe.get_doc("Phieu Kiem Ke", r["name"])
		p.trang_thai = "Đã huỷ"
		p.save(ignore_permissions=True)
		p.trang_thai = "Chờ duyệt"
		try:
			p.save(ignore_permissions=True)
			dung("huỷ rồi khôi phục sang Chờ duyệt khi chưa đếm phải bị chặn", False)
		except frappe.ValidationError as e:
			frappe.clear_messages()
			dung("câu báo: %s" % e, "Còn 2 món chưa nhập số" in str(e))
		bi_chan("huỷ rồi khôi phục")
		p.reload()
		p.trang_thai = "Đang kiểm"
		p.save(ignore_permissions=True)
		dung("mở phiếu máy chia, không mở phiếu lập tay", r["name"] != gia.name)
		la("phiếu có đủ món", sorted(x.item_code for x in p.items), sorted(mon))
		for x in p.items:
			x.so_luong, x.da_dem = 90, 1
		p.save(ignore_permissions=True)
		bi_chan("đếm rồi mà chưa chốt")
		kq = kiem_ke.chot_dem_hang_ngay(r["name"])
		if kq.get("name"):
			nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
		la("chốt là vào sổ", (kq.get("da_ghi"), [_ton(m, kho) for m in mon]), (1, [90, 90]))
		the = cv.cho_cua_toi(ho, cc.dong_lich({"name": a}), "%s 14:35:00" % nay)
		la("thẻ báo đã đếm, không còn chặn", (the["con_chan"], the["ds"][0]["tt"]), (0, cv.XONG))
		la("Ra ca được", (cham("14:35")["loai"], bool(frappe.db.get_value(cc.DT_LICH, a, "ra_luc"))), ("Ra ca", True))
