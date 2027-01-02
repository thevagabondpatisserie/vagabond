# -*- coding: utf-8 -*-
"""v1329 chạy THẬT: chữ ký từng người (tệp riêng tư, chỉ chính mình, giữ bản cũ), đơn đặt hàng theo khuôn chung, đổi mẫu in cũ.

Tài khoản, tệp, đơn mua, mẫu in đều do ca tự tạo; Cài đặt chạy trên bản riêng của ca. Không ghi sổ."""
import base64
import io
import re

import frappe
from frappe.utils import add_days, flt, now_datetime, today

from vagabond import chu_ky_nguoi as ck
from vagabond import don_dat_hang as ddh
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_gom_theo_kho_1142 import _dung
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def _net(dich=0):
	from PIL import Image, ImageDraw

	anh = Image.new("RGBA", (500, 200), (0, 0, 0, 0))
	ImageDraw.Draw(anh).line([(60, 150), (150, 40 + dich), (240, 160), (330, 60 + dich), (440, 140)], fill=(0, 0, 0, 255), width=8)
	b = io.BytesIO()
	anh.save(b, "PNG")
	return ck.data_url(b.getvalue())


def _tai_khoan(vai):
	return _luu(frappe.get_doc({"doctype": "User", "email": "kt1315-%s@example.com" % frappe.generate_hash(length=8), "first_name": "KT1315",
		"send_welcome_email": 0, "roles": [{"role": v} for v in vai]})).name


def _tep(u):
	return [frappe.get_doc("File", t) for t in frappe.get_all("File", filters={"attached_to_doctype": "User", "attached_to_name": u}, order_by="creation", pluck="name")]


def _nem(viec):
	try:
		viec()
	except Exception as e:
		return str(e) or type(e).__name__
	return ""


def _don_tep(*nguoi):
	for u in nguoi:
		for t in _tep(u):
			nen.xoa_tep_thu(t)


@ca("v1329 thật: mỗi người chỉ lưu chữ ký của chính mình, tệp riêng tư, người khác không đọc được; ký lại thì giấy cũ giữ chữ ký cũ; ảnh sai dạng bị từ chối")
def _chu_ky():
	a, b = _tai_khoan(["Accounts Manager"]), _tai_khoan(["Accounts User"])
	try:
		viec_truoc = ck.viec(a)
		la("người duyệt chi chưa ký thì có việc", [d["tieu_de"] for d in viec_truoc], ["Tạo chữ ký"])
		la("người ngoài danh sách thì không", ck.viec(b), [])
		frappe.set_user(a)
		try:
			ck.luu(_net())
			dung("đọc lại được của mình", ck.cua_toi()["anh"].startswith("data:image/png;base64,"))
			loi = _nem(lambda: ck.luu("data:image/svg+xml;base64,AAAA"))
			frappe.set_user(b)
			la("người khác không thấy ở màn của họ", ck.cua_toi()["anh"], "")
			f = _tep(a)[0]
			la("người khác không mở được tệp", bool(frappe.has_permission("File", "read", doc=f, user=b)), False)
		finally:
			frappe.set_user("Administrator")
		dung("ảnh sai dạng: " + loi, "không đúng dạng" in loi)
		la("một tệp, riêng tư, đúng người", [(t.is_private, t.file_url.startswith("/private/files/"), t.attached_to_name) for t in _tep(a)], [(1, True, a)])
		la("ô trên tài khoản trỏ đúng tệp", frappe.db.get_value("User", a, ck.O), _tep(a)[0].file_url)
		la("người kia vẫn trống", frappe.db.get_value("User", b, ck.O) or "", "")
		la("ký rồi thì hết việc", ck.viec(a), [])
		cu = ck.vgb_chu_ky(a)
		frappe.db.set_value("File", _tep(a)[0].name, "creation", add_days(now_datetime(), -10), update_modified=False)
		ck.luu_cho(a, _net(30))
		moi = ck.vgb_chu_ky(a)
		dung("ký lại ra ảnh khác", moi and moi != cu)
		la("giấy ký tuần trước vẫn chữ ký cũ", ck.vgb_chu_ky(a, add_days(now_datetime(), -5)) == cu, True)
		la("chưa có chữ ký thì trống", (ck.vgb_chu_ky(b), ck.vgb_chu_ky(""), ck.vgb_chu_ky("Administrator")), ("", "", ""))
	finally:
		frappe.set_user("Administrator")
		_don_tep(a, b)


@ca("v1329 thật: tệp chữ ký gắn tay đang công khai được chuyển riêng tư, ô trên tài khoản đổi theo, giấy vẫn ra chữ ký; chạy lại không đổi gì")
def _rieng_tu():
	a = _tai_khoan(["Accounts User"])
	try:
		f = frappe.get_doc({"doctype": "File", "file_name": "kt1315-%s.png" % frappe.generate_hash(length=8), "is_private": 0,
			"content": base64.b64decode(_net().split(",", 1)[1]), "attached_to_doctype": "User", "attached_to_name": a, "attached_to_field": ck.O}).insert(ignore_permissions=True)
		frappe.db.set_value("User", a, ck.O, f.file_url, update_modified=False)
		la("đang công khai", f.file_url.startswith("/files/"), True)
		la("chuyển một tệp", ck.dua_ve_rieng_tu(a), 1)
		t = _tep(a)[0]
		la("riêng tư, ô theo tệp mới", (t.is_private, frappe.db.get_value("User", a, ck.O)), (1, t.file_url))
		dung("đường dẫn riêng tư", t.file_url.startswith("/private/files/"))
		dung("giấy vẫn đọc được", ck.vgb_chu_ky(a).startswith("data:image/png;base64,"))
		la("chạy lại", ck.dua_ve_rieng_tu(a), 0)
		b = io.BytesIO()
		from PIL import Image

		Image.new("RGB", (300, 120), (255, 255, 255)).save(b, "JPEG")
		j = frappe.get_doc({"doctype": "File", "file_name": "kt1315-%s.jpg" % frappe.generate_hash(length=8), "is_private": 1,
			"content": b.getvalue(), "attached_to_doctype": "User", "attached_to_name": a, "attached_to_field": ck.O}).insert(ignore_permissions=True)
		frappe.db.set_value("File", j.name, "creation", add_days(now_datetime(), 1), update_modified=False)
		frappe.db.set_value("User", a, ck.O, j.file_url, update_modified=False)
		frappe.local.vgb_chu_ky = None
		la("chữ ký JPG gắn tay vẫn ra giấy", ck.vgb_chu_ky(a), ck.nhung(b.getvalue()))
	finally:
		_don_tep(a)


@ca("v1329 thật: đơn đặt hàng in theo khuôn chung đúng số tiền, thuế, địa chỉ kho theo ô cài đặt, chữ ký người lập; nháp không có chữ ký; in không đổi đơn")
def _don():
	w = _dung()
	with nen.singles_rieng("Vagabond Settings"):
		frappe.db.set_single_value("Vagabond Settings", ddh.O_GIAO, "%s: 9 Đường Giả\n%s: Người Giả · 0900 000 000" % (w.k1, ddh.NHAN_NGUOI), update_modified=False)
		han = add_days(today(), 1)
		po = _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(), "schedule_date": han,
			"items": [{"item_code": m, "qty": s, "rate": 12500, "warehouse": w.k1, "schedule_date": han} for m, s in ((w.a, 2), (w.b, 3))]}))
		u = _tai_khoan(["Purchase User"])
		try:
			ck.luu_cho(u, _net())
			po.db_set("owner", u, update_modified=False)
			nhap = str(ddh.vgb_giay_don_mua(po))
			dung("nháp ghi rõ, không chữ ký", "Bản nháp, chưa gửi" in nhap and ck.vgb_chu_ky(u) not in nhap)
			po.submit()
			truoc = frappe.db.get_value("Purchase Order", po.name, ["modified", "docstatus", "grand_total"])
			s = frappe.render_template("{{ %s }}" % ddh.GOI, {"doc": po})
			chu = re.sub(r"\s+", " ", re.sub(r"<style>.*?</style>|<[^>]+>", " ", s, flags=re.S))
			for x in (po.name, "9 Đường Giả", "0900 000 000", "25.000", "12.500", ddh.mg.tien(po.grand_total)):
				dung("trên giấy có " + str(x), str(x) in chu)
			tong = sum(flt(str(c).replace(".", "").replace("-", "")) * (-1 if str(c).startswith("-") else 1) for a, b, c in ddh.dong_tien(po) if a not in ("Tiền hàng", "Giảm giá"))
			dung("các dòng cộng bằng tổng đơn: %s, %s" % (tong, po.grand_total), abs(tong - flt(po.grand_total)) <= 1)
			la("chữ ký người lập đúng một ô", s.count(ck.vgb_chu_ky(u)), 1)
			la("in không đổi đơn", frappe.db.get_value("Purchase Order", po.name, ["modified", "docstatus", "grand_total"]), truoc)
		finally:
			_don_tep(u)


@ca("v1329 thật: đổi mẫu đơn đặt hàng cũ chép địa chỉ sang cài đặt, cất mẫu cũ ở trạng thái tắt; chạy lại không đè cài đặt; mẫu không đọc được địa chỉ thì giữ nguyên")
def _doi_mau():
	cu = '{% if "KA" in wh %}{% set wh_dc = "1 Đường Giả" %}{% endif %}<td>Người nhận: Người Giả · 0900 000 000<br></td>'

	def mau(html):
		ten = "KT1315 mẫu " + frappe.generate_hash(length=8)
		p = frappe.get_doc({"doctype": "Print Format", "doc_type": "Purchase Order", "standard": "No", "custom_format": 1, "print_format_type": "Jinja", "html": html})
		p.name = ten
		p.insert(ignore_permissions=True, set_name=ten)
		nen._DA_TAO.append(("Print Format", ten))
		return ten
	with nen.singles_rieng("Vagabond Settings"):
		la_mau = mau("<p>Mẫu lạ</p>")
		la("mẫu lạ thì không đè", (ddh.chuyen_tu_mau_cu(la_mau), ddh.cai_dat_giao()), (False, ""))
		m = mau(cu)
		la("đè được", ddh.chuyen_tu_mau_cu(m), True)
		la("đã chép cài đặt", ddh.doc_giao(ddh.cai_dat_giao(), "Kho KA"), ("1 Đường Giả", "Người Giả · 0900 000 000"))
		cat = m + " (mẫu cũ 2026)"
		nen._DA_TAO.append(("Print Format", cat))
		la("bản cất: tắt, nguyên văn", frappe.db.get_value("Print Format", cat, ["disabled", "html"]), (1, cu))
		frappe.db.set_single_value("Vagabond Settings", ddh.O_GIAO, "KA: Địa chỉ đã sửa", update_modified=False)
		la("chạy lại", (ddh.chuyen_tu_mau_cu(m), ddh.cai_dat_giao()), (True, "KA: Địa chỉ đã sửa"))


@ca("v1329 thật: mẫu phiếu giao nội bộ chỉ có trên site được cất nguyên văn ở trạng thái tắt trước khi đổi; đồng bộ lần hai không đè bản đã cất")
def _cat_mau():
	from unittest.mock import patch

	from vagabond import mau_in

	ten, cu = "KT1315 mẫu " + frappe.generate_hash(length=8), "<p>Mẫu nội bộ cũ</p>"
	p = frappe.get_doc({"doctype": "Print Format", "doc_type": "Stock Entry", "standard": "No", "custom_format": 1, "print_format_type": "Jinja", "html": cu})
	p.name = ten
	p.insert(ignore_permissions=True, set_name=ten)
	cat = ten + " (mẫu cũ 2026)"
	nen._DA_TAO += [("Print Format", ten), ("Print Format", cat)]
	doc = lambda n: frappe.db.get_value("Print Format", n, ["disabled", "html"])
	with patch.object(mau_in, "MAU_IN", {ten: ("phieu_giao_noi_bo.html", "Stock Entry")}), patch("vagabond.mau_in.le_in.duoc_ap_le_chung", lambda *a: False):
		mau_in.dong_bo()
		la("đã đổi", "vgb_giay_noi_bo" in doc(ten)[1], True)
		la("bản cất", doc(cat), (1, cu))
		frappe.db.set_value("Print Format", ten, "html", "<p>Sửa tay lần hai</p>", update_modified=False)
		mau_in.dong_bo()
		la("bản cất giữ nguyên", doc(cat), (1, cu))


@ca("v1329 thật: phiếu giao nội bộ và kế hoạch sản xuất dựng được qua đúng mẫu in khai trong repo")
def _mau_moi():
	from vagabond.mau_in import doc_mau

	st = frappe.get_doc({"doctype": "Stock Entry", "name": "ST-GIA", "posting_date": today(), "owner": "Administrator",
		"items": [{"item_code": "MA-GIA", "item_name": "Bơ Giả", "uom": "Kg", "qty": 0.5, "s_warehouse": "Kho A - TV", "t_warehouse": "Kho B - TV"}]})
	h = frappe.render_template(doc_mau("phieu_giao_noi_bo.html"), {"doc": st})
	dung("phiếu giao nội bộ", "Bơ Giả" in h and "0,5" in h and h.count("ST-GIA") == 4)
	kh = frappe.get_doc({"doctype": "Production Plan", "name": "KH-GIA", "posting_date": today(), "owner": "Administrator",
		"po_items": [{"item_code": "MA-GIA", "planned_qty": 12, "stock_uom": "Nos", "warehouse": "Kho A - TV"}]})
	h = frappe.render_template(doc_mau("ke_hoach_san_xuat.html"), {"doc": kh})
	dung("kế hoạch", "MA-GIA" in h and "12 Nos" in h and "CHƯA CHỐT" in h)


@ca("v1329 thật: chữ ký gắn tay không ghi thuộc ô nào, ký lại trên app thì giấy cũ vẫn ra chữ ký cũ, giấy mới ra chữ ký mới; tệp khác của tài khoản không lọt vào")
def _gan_tay():
	from PIL import Image

	a = _tai_khoan(["Accounts User"])

	def gan(mau, ngay):
		b = io.BytesIO()
		Image.new("RGB", (300, 120), mau).save(b, "JPEG")
		f = frappe.get_doc({"doctype": "File", "file_name": "kt1315-%s.jpg" % frappe.generate_hash(length=8), "is_private": 1,
			"content": b.getvalue(), "attached_to_doctype": "User", "attached_to_name": a}).insert(ignore_permissions=True)
		frappe.db.set_value("File", f.name, "creation", add_days(now_datetime(), ngay), update_modified=False)
		return f, ck.nhung(b.getvalue())
	try:
		cu, anh_cu = gan((255, 255, 255), -10)
		khac, anh_khac = gan((200, 30, 30), -6)
		frappe.db.set_value("User", a, ck.O, cu.file_url, update_modified=False)
		luc = add_days(now_datetime(), -5)
		la("trước khi ký lại", ck.vgb_chu_ky(a, luc), anh_cu)
		moi = ck.luu_cho(a, _net())["anh"]
		la("giấy cũ in lại", ck.vgb_chu_ky(a, luc), anh_cu)
		la("giấy mới", ck.vgb_chu_ky(a, add_days(now_datetime(), 1)), moi)
		dung("tệp khác không bị ghi nhận là chữ ký", not frappe.db.get_value("File", khac.name, "attached_to_field") and anh_khac != anh_cu)
	finally:
		_don_tep(a)


@ca("v1329 thật: máy tự đo đúng cỡ của bộ dựng PDF, tờ một dòng ra đúng một trang")
def _mot_trang():
	from frappe.utils.pdf import get_pdf
	from pypdf import PdfReader

	from vagabond import mau_giay as mg

	than = mg.bang((("#", "", 8, ""), ("Tên hàng", "Item", None, "")), [["01", "Món thử"]])
	for gon in (False, True):
		s = mg.to_giay(("đơn", "thử"), (60, 40), "", than + '<div style="height:%dmm"></div>' % (150 if not gon else 180), mg.chan("THU"), True, mg.logo_uri(), gon=gon)
		pdf = PdfReader(io.BytesIO(get_pdf(s, options={"page-size": "A4", "orientation": "Portrait"})))
		chu = "".join(t.extract_text() or "" for t in pdf.pages)
		la("số trang, đủ chữ chân giấy", (len(pdf.pages), "THU" in chu), (1, True))
	dung("đã nhớ cỡ", frappe.cache().get_value("vgb_phong_to_giay") in ("1", "1.25"))


@ca("v1329 thật: báo giá nháp xem và tải đều không có chữ ký; bản đính thư gửi khách và bản sau khi gửi có đúng chữ ký người lập")
def _bao_gia():
	from vagabond import bao_gia as bg
	from vagabond.khung.kiem_that import thu_thue_bao_gia_1055 as tb

	a = _tai_khoan(["Accounts User"])
	try:
		anh = ck.luu_cho(a, _net())["anh"]
		with tb._han(), tb._ngay("2026-12-25"):
			ten = tb._luu(tb._khach())["name"]
			frappe.db.set_value(bg.DT, ten, {"nguoi_lap": a, "ten_nguoi_lap_in": frappe.db.get_value("User", a, "full_name"), "trang_thai": "Nháp"}, update_modified=False)
			la("nháp", bg._html(ten).count(anh), 0)
			goi, cu = [], bg._pdf
			bg._pdf = lambda n, **k: goi.append((bg._html(n, **k).count(anh), k)) or frappe.throw("dừng ở đây")
			try:
				_nem(lambda: bg.gui_email(ten, "khach@gia.test"))
			finally:
				bg._pdf = cu
			la("bản đính thư có một chữ ký", goi, [(1, {"dang_gui": True})])
			frappe.db.set_value(bg.DT, ten, "trang_thai", "Đã gửi khách", update_modified=False)
			la("đã gửi", bg._html(ten).count(anh), 1)
	finally:
		_don_tep(a)
