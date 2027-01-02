# -*- coding: utf-8 -*-
"""v1258: mỗi người nghỉ một hay hai ngày một tuần, để tính chuẩn giờ tháng của Ca phát sinh.

Anh Việt 30/12/2026: chuẩn (số ngày của tháng trừ 4) x 8 chỉ hợp người nghỉ một ngày. "Có những người nghỉ 2 ngày nhưng có
những người nghỉ 1 ngày/tuần nhé. Tuỳ theo". Cách đếm ngày công theo cột Công chuẩn của bảng lương Adecco.

Số ngày nghỉ lấy theo thứ tự: Kế toán, giám đốc khai ở Bảng chấm công (lưu ở Hồ sơ nhân sự, ghi theo tháng bắt đầu để không
đổi tháng cũ); Ngày nghỉ trong tuần trên phiếu Onboard đã duyệt; không có gì thì một ngày như cũ.

Phiếu Onboard đề xuất lại hay bị trả lại thì rời trạng thái đã duyệt, nên giá trị đã duyệt được ghi lại vào cùng ô đó (khoá "ob",
nho_onboard, rà #1287). Duyệt lại mà ngày nghỉ đổi thì áp từ tháng đang duyệt; đổi ô khác thì số khai tay giữ nguyên.
"""

import datetime
import json

import frappe


TU_THANG = "2027-01"        # tháng cũ giữ nguyên cách tính
HAI_NGAY = "Nghỉ thứ 7 và CN"   # onboard.NGAY_NGHI
GOI_Y_TU = 8                # đủ từng này ngày công mới dám gợi ý


# ------------------------------------------------------------------ THUẦN

def ngay_cong(d0, so_ngay_thang, nghi):
	"""THUẦN: ngày công chuẩn của tháng bắt đầu từ d0, đếm như cột Công chuẩn của bảng lương Adecco: nghỉ một ngày thì trừ các
	Chủ Nhật, nghỉ hai ngày thì trừ thêm các Thứ Bảy."""
	giu = 5 if int(nghi or 1) == 2 else 6
	return sum(1 for i in range(so_ngay_thang) if (d0 + datetime.timedelta(days=i)).weekday() < giu)


def _doc(tho):
	try:
		d = json.loads(tho or "{}")
	except (TypeError, ValueError):
		return {}
	return d if isinstance(d, dict) else {}


def moc(tho):
	"""THUẦN: {"2027-01": 2} đọc từ ô nghi_tuan; dữ liệu lạ thì coi như chưa khai."""
	return {str(k): int(v) for k, v in _doc(tho).items() if v in (1, 2)}


def da_nho(tho):
	"""THUẦN: Ngày nghỉ trong tuần của phiếu Onboard lần duyệt gần nhất đã ghi lại, chưa có thì rỗng."""
	return str(_doc(tho).get("ob") or "")


def ghi_ob(tho, ngay_nghi, tu):
	"""THUẦN: ô nghi_tuan sau khi phiếu Onboard có ngay_nghi được duyệt, None khi không đổi gì. tu: tháng áp nếu ngày nghỉ đổi.
	Lần ghi đầu chỉ giữ lại giá trị đang áp, không đè số đã khai tay."""
	cu, m, n = da_nho(tho), moc(tho), 2 if ngay_nghi == HAI_NGAY else 1
	if not ngay_nghi or cu == ngay_nghi:
		return None
	if cu:
		# Ghim số cũ từ tháng đầu trước khi thay ob: tháng chưa có mốc nào thì so_ngay đọc theo ob (Codex #1287).
		m = dict({TU_THANG: 2 if cu == HAI_NGAY else 1}, **{k: v for k, v in m.items() if k < tu})
		m[tu] = n
	elif not m and n == 2:
		m = {TU_THANG: 2}
	return json.dumps(dict(m, ob=ngay_nghi), sort_keys=True, ensure_ascii=False)


def so_ngay(x, thang):
	"""THUẦN: 1 hay 2 ngày nghỉ mỗi tuần áp cho tháng. x: {"moc": {...}, "onboard": "Nghỉ thứ 7 và CN"}."""
	x = x or {}
	co = [k for k in (x.get("moc") or {}) if k <= thang]
	return x["moc"][max(co)] if co else 2 if x.get("onboard") == HAI_NGAY else 1


def goi_y(dong):
	"""THUẦN: 2 khi đã chấm từ GOI_Y_TU ngày mà không ngày nào là Thứ Bảy, Chủ Nhật. dong: các ca của bảng công tháng."""
	from vagabond.cham_cong import ngay

	co = {str(d["ngay"]) for d in dong if d.get("vao")}
	return 2 if len(co) >= GOI_Y_TU and all(ngay(d).weekday() < 5 for d in co) else 0


def cho_man(x, thang, dong, cd):
	"""THUẦN: phần cho màn: số ngày đang áp, đã khai chưa, tháng bắt đầu nếu đổi bây giờ, số tiếng cần của từng lựa chọn."""
	from vagabond.cham_cong import chuan_thang_ps

	tu = max(thang, TU_THANG)
	khai = 1 if any(k <= tu for k in ((x or {}).get("moc") or {})) else 0
	so = so_ngay(x, tu)
	return {"so": so, "khai": khai, "tu": tu, "goi_y": goi_y(dong) if not khai and so == 1 else 0,
		"can": {str(n): chuan_thang_ps(tu, cd, n)["gio_thang"] for n in (1, 2)}}


# ------------------------------------------------------------- phần chạm Frappe

def _ho_so(nv):
	from vagabond.ho_so_nhan_su import DT
	return frappe.get_all(DT, filters={"nhan_vien": ["in", list(nv)]}, fields=["name", "nhan_vien", "nghi_tuan", "onboard"],
		order_by="creation asc", limit_page_length=0) if nv else []


def cua(nv):
	"""{mã nhân viên: {"moc", "onboard"}}. Một người có hai hồ sơ thì lấy hồ sơ tạo sau."""
	from vagabond import onboard

	ds = {r.nhan_vien: r for r in _ho_so(nv)}
	phieu = [r.onboard for r in ds.values() if r.onboard]
	ob = {r.name: r.ngay_nghi for r in frappe.get_all(onboard.DT, filters={"name": ["in", phieu], "trang_thai": ["in", list(onboard.TT_LAM_MAU_LICH)]},
		fields=["name", "ngay_nghi"], limit_page_length=0)} if phieu else {}
	return {k: {"moc": moc(r.nghi_tuan), "onboard": da_nho(r.nghi_tuan) or ob.get(r.onboard) or ""} for k, r in ds.items()}


def nho_onboard(phieu, ngay_nghi):
	"""Gọi từ onboard._luu với giá trị ĐÃ DUYỆT của phiếu. Ngày nghỉ đổi thì áp từ tháng này, kỳ đã khoá thì từ tháng sau kỳ đó."""
	from vagabond import cham_cong as cc
	from vagabond import ho_so_nhan_su as hs_m

	ma = frappe.db.get_value(hs_m.DT, {"onboard": phieu}, "name") if ngay_nghi else None
	if not ma:
		return
	doc = hs_m._doc_khoa(ma)
	if da_nho(doc.get("nghi_tuan")) == ngay_nghi:
		return
	tu = max(str(cc._hom_nay())[:7], TU_THANG)
	khoa = frappe.db.sql("select thang from `tab%s` where thang >= %%s and khoa = 1 order by thang desc limit 1 for update" % cc.DT_KY, (tu,))
	if khoa:
		tu = str(cc.cuoi_thang(cc.ngay(khoa[0][0] + "-01")) + datetime.timedelta(days=1))[:7]
	o = ghi_ob(doc.get("nghi_tuan"), ngay_nghi, tu)
	if moc(o) != moc(doc.get("nghi_tuan")) and da_nho(doc.get("nghi_tuan")):
		hs_m._ghi_nk(doc, "Đổi ngày nghỉ mỗi tuần", "Theo phiếu Onboard duyệt lại: %s, từ tháng %s/%s" % (ngay_nghi, tu[5:], tu[:4]))
	frappe.db.set_value(hs_m.DT, ma, {"nghi_tuan": o, "nhat_ky": doc.nhat_ky})


@frappe.whitelist(methods=["POST"])
def luu(nhan_vien=None, so=None, thang=None):
	"""Kế toán, giám đốc khai số ngày nghỉ mỗi tuần của một người, áp từ tháng đang xem (sớm nhất TU_THANG).
	Tháng nào từ đó trở đi đã khoá kỳ thì chặn: số công đã gửi đi không được đổi ngầm."""
	from vagabond import cham_cong as cc
	from vagabond import ho_so_nhan_su as hs_m

	if not cc.la_ke_toan_gd():
		frappe.throw("Chỉ Kế toán và giám đốc đổi ngày nghỉ mỗi tuần.", frappe.PermissionError)
	if str(so) not in ("1", "2"):
		frappe.throw("Chọn nghỉ một ngày hoặc hai ngày một tuần.")
	d0 = cc.thang_xem(thang, cc._hom_nay())
	if not thang or not d0:
		frappe.throw("Tháng phải dạng 2027-01 và không sau tháng này.")
	tu = max(str(d0)[:7], TU_THANG)
	ds = _ho_so([nhan_vien]) if nhan_vien else []
	if not ds:
		frappe.throw("Người này chưa có hồ sơ nhân sự.")
	doc = hs_m._doc_khoa(ds[-1].name)
	khoa = frappe.db.sql("select thang from `tab%s` where thang >= %%s and khoa = 1 order by thang limit 1 for update" % cc.DT_KY, (tu,))
	if khoa:
		frappe.throw("Kỳ công tháng %s đã khoá. Mở khoá kỳ rồi đổi, hoặc đổi từ tháng sau." % khoa[0][0])
	m = moc(doc.get("nghi_tuan"))
	# Đổi từ tháng này trở đi: mốc đặt cho tháng sau đó (nếu có) không còn đúng ý người vừa chọn.
	m = dict({k: v for k, v in m.items() if k < tu}, **{tu: int(so)})
	nho = da_nho(doc.get("nghi_tuan"))
	if nho:
		m["ob"] = nho
	hs_m._ghi_nk(doc, "Đổi ngày nghỉ mỗi tuần", "%s ngày, từ tháng %s/%s" % (so, tu[5:], tu[:4]))
	# Ghi thẳng hai ô: lưu cả hồ sơ sẽ kiểm lại các ô cũ không liên quan (ngân hàng, giấy tờ) và có thể chặn nhầm.
	frappe.db.set_value(hs_m.DT, doc.name, {"nghi_tuan": json.dumps(m, sort_keys=True, ensure_ascii=False), "nhat_ky": doc.nhat_ky})
	return {"ok": 1, "so": int(so), "tu": tu}
