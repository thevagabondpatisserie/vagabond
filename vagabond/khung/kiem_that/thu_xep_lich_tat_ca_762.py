"""#762 Xếp lịch chip Tất cả trên ERPNext THẬT.

Tầng khung chốt phép thuần và màn. Tầng này hỏi điều bản giả không trả lời được: bộ lọc
["in", [các bộ phận]] trên bảng Lịch ca thật chỉ trả dòng của các bộ phận được xem; người đọc từ hồ sơ
và Employee thật đủ, không lặp; xep_them thật chặn người bộ phận khác vào ca riêng và vẫn ghi đúng
bộ phận của người ở ca chung; Gửi lịch không chạy khi chưa chọn bộ phận.

Luật bench #592: dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Ca tự tạo HAI bộ phận riêng và phạm vi
người xếp giả chỉ gồm hai bộ phận đó, nên mọi phép đọc theo bộ phận chỉ thấy người và dòng lịch của ca.
Cài đặt chấm công là khối giả truyền qua patch (không đọc, không ghi Cài đặt nhân sự thật). Danh sách bộ phận
(Employee Active) chỉ đọc trong người của ca qua cc._bo_phan_dang_lam(nv) (Codex #769).
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _lich_cua, _nguoi


@ca("#762 Xếp lịch Tất cả trên ERPNext thật: gộp đúng người và dòng lịch của hai bộ phận được xếp, không lặp; ca riêng của bộ phận B không nhận người bộ phận A; ca chung nhận và ghi đúng bộ phận của người; chọn lại một bộ phận chỉ thấy dòng bộ phận đó; Gửi lịch khi chưa chọn bộ phận bị chặn, dòng vẫn Nháp")
def _tat_ca():
	hs_a, nv_a, bp_a, _ = _nguoi(uuid.uuid4().hex[:6], 2)
	hs_b, nv_b, bp_b, _ = _nguoi(uuid.uuid4().hex[:6], 1)
	cd = _cd()
	cd["ca"].append({"ma": "rieng-km", "ten": "Riêng Kiểm Thử", "vao": "15:00", "ra": "20:00", "nghi_giua": 0, "cho_muon": 0, "cho_som": 0,
		"can_ra": 1, "he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [bp_b], "hoat_dong": 1})
	pv = (False, {bp_a, bp_b}, set())
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	t = cc.dau_tuan(hn) + datetime.timedelta(days=35)
	nv = nv_a + nv_b
	# Codex #769: danh sách bộ phận đọc Employee thật chỉ trong người của ca (vẫn qua ORM thật), không đọc cả công ty.
	goc_bp = cc._bo_phan_dang_lam
	la("đọc bộ phận chỉ trong người của ca", goc_bp(nv), sorted([bp_a, bp_b]))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: pv), patch.object(cc, "_mau_tho", lambda: []), \
		patch.object(cc, "_bo_phan_dang_lam", lambda chi_nv=None: goc_bp(nv)):
		kq = cc.xep_lich_xem(str(t), "d-km", "", "1")
		la("cờ Tất cả, bộ phận rỗng, hai bộ phận được xem", (kq["tat_ca"], kq["bo_phan"], sorted(kq["ds_xem"])), (1, "", sorted([bp_a, bp_b])))
		la("đủ ba người, không lặp", sorted(n["nhan_vien"] for n in kq["nhan_vien"]), sorted(nv))
		la("người mang đúng bộ phận", {n["nhan_vien"]: n["bo_phan"] for n in kq["nhan_vien"]}, dict([(x, bp_a) for x in nv_a] + [(x, bp_b) for x in nv_b]))
		dung("có ca riêng của B và ca chung", {"rieng-km", "sang-km"} <= {c["ma"] for c in kq["ca"]})

		try:
			cc.xep_them(str(t), "rieng-km", nv_a[0], "d-km")
			dung("người bộ phận A vào ca riêng của B phải bị chặn", False)
		except frappe.ValidationError as e:
			frappe.clear_messages()
			dung("báo ca của bộ phận khác", "bộ phận khác" in str(e))
		la("chưa ghi dòng nào", _lich_cua(nv, t, t + datetime.timedelta(days=6)), [])

		m1 = cc.xep_them(str(t), "rieng-km", nv_b[0], "d-km")["ma"]
		m2 = cc.xep_them(str(t), "sang-km", nv_a[0], "d-km")["ma"]
		nen._DA_TAO.extend([(cc.DT_LICH, m1), (cc.DT_LICH, m2)])
		la("ghi đúng bộ phận của người, đều Nháp", [(r.bo_phan, r.trang_thai) for r in cc.dong_lich({}, chi_ma=[m2, m1])],
			[(bp_a, cc.NHAP), (bp_b, cc.NHAP)])
		try:
			cc.xep_them(str(t), "sang-km", nv_a[0], "d-km")
			dung("gắn lại cùng người cùng ca phải bị chặn vì trùng giờ", False)
		except frappe.ValidationError:
			frappe.clear_messages()

		kq = cc.xep_lich_xem(str(t), "d-km", "", 1)
		la("Tất cả thấy hai dòng", sorted(r["ma"] for r in kq["dong"]), sorted([m1, m2]))
		kq = cc.xep_lich_xem(str(t), "d-km", bp_a)
		la("chọn A chỉ thấy dòng A", ([r["ma"] for r in kq["dong"]], kq["tat_ca"], kq["bo_phan"]), ([m2], 0, bp_a))
		dung("chọn A không có ca riêng của B", "rieng-km" not in {c["ma"] for c in kq["ca"]})

		try:
			cc.gui_lich(str(t), "d-km", "")
			dung("Gửi lịch khi chưa chọn bộ phận phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		la("dòng vẫn Nháp", sorted(r.trang_thai for r in cc.dong_lich({}, chi_ma=[m1, m2])), [cc.NHAP, cc.NHAP])
	la("chỉ hai dòng lịch của ca", len(_lich_cua(nv, t, t + datetime.timedelta(days=6))), 2)
	dung("hồ sơ của ca còn", all(frappe.db.exists("Vagabond Ho So Nhan Su", x) for x in hs_a + hs_b))
