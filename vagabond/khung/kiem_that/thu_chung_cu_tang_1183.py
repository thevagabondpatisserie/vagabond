"""v1183 ca TÍCH HỢP: đơn hàng tặng đúng giá ngay lần lưu đầu, trả lượt khuyến mãi, và chứng cứ đổi thì phải duyệt lại.

Tầng khung chốt phép thuần. Tầng này hỏi ERPNext thật: hook before_validate chạy TRƯỚC bước cộng tổng; VAT ghi sổ tính
trên đủ giá bán (đối chiếu bảng giá tới số tiền, chiều Nợ/Có, đúng tài khoản); các câu đọc chứng cứ chạy được trên cột
thật; tiền về sau khi duyệt thì không có sổ nào được ghi. Món, khách, chương trình, mã giảm đều của ca (#592)."""

from functools import wraps
from unittest.mock import patch

import frappe

from vagabond import chung_cu_tang as cc
from vagabond import hang_tang as ht
from vagabond import khuyen_mai
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca as _ca, dung, la
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl, _hoa_don
from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon

GIA = 108000
SI = "Sales Invoice"


def _cua_ca():
	return [t for dt, t in nen._DA_TAO if dt == SI] or [""]


def ca(ten):
	"""Mọi câu đọc danh sách Sales Invoice trong ca chỉ thấy đơn do ca dựng (#592, Codex #1183): lịch sử tặng của
	cùng người xin hay cùng khách có sẵn trên site không được đọc, không làm lệch kết quả."""
	def boc(ham):
		@wraps(ham)
		def chay():
			goc = frappe.get_all

			def chi_cua_ca(dt, *a, **k):
				if dt == SI:
					loc = k.get("filters") or {}
					loc = [[o, *v] if isinstance(v, (list, tuple)) else [o, "=", v] for o, v in loc.items()] if isinstance(loc, dict) else list(loc)
					k = dict(k, filters=loc + [["name", "in", _cua_ca()]])
				return goc(dt, *a, **k)
			with patch.object(frappe, "get_all", chi_cua_ca):
				ham()
		return _ca(ten)(chay)
	return boc


def _them(dt, **k):
	d = frappe.get_doc(dict({"doctype": dt}, **k))
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True, ignore_mandatory=True)
	nen._DA_TAO.append((dt, d.name))
	return d


def _don(tang=True, giam=20000):
	"""Đơn nháp của ca: một món giá bảng 108.000 đ gồm VAT 8%, người lập ghi giá 50.000 đ và giảm thêm 20.000 đ."""
	goc = _hoa_don(False)
	ma = "BASS-KIEM-1183-B"
	if not frappe.db.exists("Item", ma):
		_mon(ma, "Bánh Thử 1183", GIA)
	khach = _them("Customer", customer_name="Khách Thử 1183", customer_type="Individual")
	hd = frappe.copy_doc(goc)
	hd.customer, hd.customer_name = khach.name, khach.customer_name
	hd.customer_address = hd.contact_person = hd.address_display = None
	hd.custom_nguon = "Zalo"
	kho = goc.items[0].warehouse
	hd.set("items", [])
	hd.append("items", {"item_code": ma, "qty": 2, "rate": 50000, "warehouse": kho})
	hd.update_stock = 0
	hd.apply_discount_on = "Grand Total"
	hd.discount_amount = giam
	hd.vgb_pt_thanh_toan = "Hàng tặng" if tang else "Tiền mặt"
	if tang:
		hd.vgb_tang_loai, hd.vgb_tang_ma_ly_do = "noi_bo", "N1"
		hd.vgb_tang_ly_do = ht.soan_ly_do("N1")[1]
	hd.flags.ignore_permissions = True
	hd.insert(ignore_permissions=True)
	nen._DA_TAO.append((hd.doctype, hd.name))
	frappe.db.set_value("Sales Invoice", hd.name, "vgb_tang_kho_moi", 0)
	hd.reload()
	hd.flags.ignore_permissions = True
	return hd


def _duyet(hd):
	ht._ghi_duyet(hd, "Ca kiểm trong điểm lưu")
	hd.reload()
	hd.flags.ignore_permissions = True
	return hd


@ca("v1183 bench: đơn tặng đúng tổng theo bảng giá NGAY lần lưu đầu, lưu lại không đổi, VAT ghi sổ tính trên đủ giá bán")
def _gia_va_so():
	hd = _don()
	la("giá từng món theo bảng giá", hd.items[0].rate, GIA)
	la("hết giảm giá", hd.discount_amount, 0)
	la("tổng lần lưu đầu", hd.grand_total, 2 * GIA)
	hd.save()
	la("lưu lại không đổi tổng", hd.grand_total, 2 * GIA)
	_duyet(hd)
	hd.save()
	la("lưu lại sau duyệt vẫn còn duyệt", hd.vgb_tang_duyet, ht.TT_DUYET)
	hd.submit()
	hd.reload()
	thue = 16000  # 216.000 đ gồm VAT 8% thì thuế là 16.000 đ
	la("tiền thuế", hd.vgb_tang_tien_thue, thue)
	dong = _gl(hd)
	la("đúng hai tài khoản", {d.account for d in dong}, {hd.vgb_tang_tk_vat, hd.vgb_tang_tk_thue})
	la("Nợ chi phí VAT", sum(d.debit - d.credit for d in dong if d.account == hd.vgb_tang_tk_vat), thue)
	la("Có thuế đầu ra", sum(d.credit - d.debit for d in dong if d.account == hd.vgb_tang_tk_thue), thue)
	la("khách không nợ", hd.outstanding_amount, 0)


@ca("v1183 bench: đơn bán thường giữ nguyên giá người lập và khoản giảm")
def _ban_thuong():
	hd = _don(tang=False)
	la("giá", hd.items[0].rate, 50000)
	la("tổng", hd.grand_total, 80000)


@ca("v1183 bench: bill đang bán đổi sang tặng thì trả đúng lượt chương trình và mã của bill đó, gọi lại không trả thêm")
def _tra_luot():
	hd = _don(tang=False)
	ct = _them("Vagabond CTKM", ma_ctkm="KIEM1183" + nen.chu_thu(6).upper(), ten="Chương trình kiểm 1183", cach_thuc="Giam tong hoa don", gia_tri=5, bat=0)
	frappe.db.set_value("Vagabond CTKM", ct.name, "da_dung", 3)
	luot = _them("Vagabond CTKM Su Dung", ngay=hd.posting_date, ctkm=ct.name, hoa_don=hd.name, tien_giam=20000)
	khac = _them("Vagabond CTKM Su Dung", ngay=hd.posting_date, ctkm=ct.name, tien_giam=1000)
	ma = _them("Vagabond Voucher", ma="KIEM1183" + nen.chu_thu(6).upper(), ctkm=ct.name)
	frappe.db.set_value("Vagabond Voucher", ma.name, {"trang_thai": "Da dung", "hoa_don": hd.name, "tien_giam": 20000})
	hd.vgb_km = ct.name
	hd.vgb_pt_thanh_toan = "Hàng tặng"
	hd.vgb_tang_loai, hd.vgb_tang_ma_ly_do, hd.vgb_tang_ly_do = "noi_bo", "N1", ht.soan_ly_do("N1")[1]
	hd.save()
	la("tổng về đủ giá", hd.grand_total, 2 * GIA)
	la("lượt của bill đã trả", frappe.db.get_value("Vagabond CTKM Su Dung", luot.name, "da_tra"), 1)
	la("lượt của bill khác giữ nguyên", frappe.db.get_value("Vagabond CTKM Su Dung", khac.name, "da_tra"), 0)
	la("chương trình còn 2 lượt", frappe.db.get_value("Vagabond CTKM", ct.name, "da_dung"), 2)
	v = frappe.db.get_value("Vagabond Voucher", ma.name, ["trang_thai", "hoa_don", "tien_giam"], as_dict=True)
	la("mã dùng lại được", (v.trang_thai, v.hoa_don, v.tien_giam), ("Chua dung", None, 0))
	la("gọi lại không trả thêm", khuyen_mai.tra_luot_hoa_don(hd.name), 0)
	la("vẫn 2 lượt", frappe.db.get_value("Vagabond CTKM", ct.name, "da_dung"), 2)


@ca("v1183 bench: bảy mục chứng cứ đọc được trên cột thật của ERPNext; phiếu thu gắn đơn thì đơn rơi vào Cần xem")
def _doc_that():
	hd = _don()
	kq = cc.doc([hd.name])[hd.name]
	muc = {m["k"]: m for m in kq["muc"]}
	la("đủ bảy mục", set(muc), set(cc.TEN))
	for k, mong in (("ly_do", 1), ("tien", 1), ("loai", 1), ("gia", 1), ("gia_tri", 1)):
		la(k + ": " + muc[k]["cau"], muc[k]["dat"], mong)
	dung("đếm được số lần tặng", muc["tan_suat"]["dat"] is not None)
	dem = lambda: cc._tan_suat_cua(frappe.get_all(SI, filters={"name": hd.name}, fields=cc.O_DON))[hd.name]  # noqa: E731
	la("chỉ đếm đơn của ca", dem(), (0, 0))
	hai = _don()
	la("thêm một đơn cùng người lập, khác khách", dem(), (0, 1))
	# Ca và hàng rào của nen đều ghi sổ chứng từ đã tạo nên một đơn có thể nằm hai lần.
	nen._DA_TAO[:] = [x for x in nen._DA_TAO if x != (SI, hai.name)]
	la("đơn ngoài danh sách của ca thì không đọc", dem(), (0, 0))
	nen._DA_TAO.append((SI, hai.name))
	la("đủ khi và chỉ khi mọi mục đạt", kq["du"], int(all(m["dat"] == 1 for m in kq["muc"])))
	la("số tiền khách trả", cc._tien([frappe._dict(name=hd.name, custom_pancake_id="", custom_pancake_display_id="")]), {hd.name: 0})
	dong = frappe.get_doc({"doctype": "Vagabond Dong Thanh Toan", "parent": hd.name, "parenttype": "Sales Invoice",
		"parentfield": "vgb_thanh_toan_nhieu", "pt": "Tiền mặt", "so_tien": 5000, "idx": 1})
	dong.db_insert()
	muc = {m["k"]: m for m in cc.doc([hd.name])[hd.name]["muc"]}
	la("có dòng khách trả tiền", muc["tien"]["dat"], 0)
	la("đơn rơi vào Cần xem", cc.doc([hd.name])[hd.name]["du"], 0)


@ca("v1183 bench: đổi chứng cứ sau khi duyệt thì về Chờ duyệt; khách trả tiền sau khi duyệt thì KHÔNG ghi sổ nào; đơn duyệt trước bản này giữ nguyên")
def _doi_sau_duyet():
	hd = _duyet(_don())
	dung("có dấu chứng cứ", hd.vgb_tang_dau_cc.startswith("c1:"))
	hd.vgb_tang_ma_ly_do = "N2"
	hd.vgb_tang_ly_do = ht.soan_ly_do("N2", "Tên giả 1183")[1]
	hd.save()
	la("đổi lý do", (hd.vgb_tang_duyet, hd.vgb_tang_dau_cc or ""), (ht.TT_CHO, ""))

	_duyet(hd)
	xep = []
	with patch.object(cc, "ngoai_to", lambda ten: (5000, False)), patch.object(frappe, "enqueue", lambda f, **k: xep.append((f, k.get("name")))):
		try:
			hd.submit()
		except cc.DoiSauDuyet:
			pass
		else:
			dung("phải chặn ghi sổ", False)
		la("không có sổ cái", len(_gl(hd)), 0)
		la("việc đưa về Chờ duyệt", xep, [("vagabond.hang_tang.ve_cho_duyet", hd.name)])
		dung("chạy việc đó", ht.ve_cho_duyet(hd.name))
		dung("chạy lần hai không làm gì", not ht.ve_cho_duyet(hd.name))
	la("về Chờ duyệt", frappe.db.get_value("Sales Invoice", hd.name, "vgb_tang_duyet"), ht.TT_CHO)

	hd = _duyet(_don())
	frappe.db.set_value("Sales Invoice", hd.name, "vgb_tang_dau_cc", "", update_modified=False)
	hd.reload()
	hd.flags.ignore_permissions = True
	with patch.object(cc, "ngoai_to", lambda ten: (5000, True)):
		hd.save()
	la("đơn duyệt trước bản này không bị duyệt lại", hd.vgb_tang_duyet, ht.TT_DUYET)


@ca("v1183 bench: nhịp đồng bộ Pancake chạy lại trên đơn tặng đã duyệt: giá Pancake khác không làm mất duyệt, đổi số lượng thì phải duyệt lại")
def _dong_bo_sau_duyet():
	from vagabond import ban_hang

	hd = _don()
	hd.custom_pancake_id = "KIEM1183-" + nen.chu_thu(8)
	hd.save()
	_duyet(hd)

	def dong_bo(sl):
		dong = [{"item_code": hd.items[0].item_code, "qty": sl, "rate": 50000, "warehouse": hd.items[0].warehouse}]
		with patch.object(ban_hang, "_dong_hang", return_value=(dong, [])), patch.object(ban_hang, "_lech_pancake", return_value=0), \
				patch.object(ban_hang, "_doan_thanh_toan", return_value=("", "")), patch.object(ban_hang, "dong_thanh_toan_pancake", return_value=[]):
			frappe.local.vgb_dong_bo = True
			try:
				ban_hang._upsert_hoa_don({"id": hd.custom_pancake_id, "display_id": "KIEM1183"}, hd.posting_date, hd.company, hd.customer)
			finally:
				frappe.local.vgb_dong_bo = False
		hd.reload()
		hd.flags.ignore_permissions = True

	dong_bo(2)
	la("còn duyệt, giá và tổng như lúc duyệt", (hd.vgb_tang_duyet, hd.items[0].rate, hd.grand_total), (ht.TT_DUYET, GIA, 2 * GIA))
	dong_bo(3)
	la("đổi số lượng thì về Chờ duyệt", hd.vgb_tang_duyet, ht.TT_CHO)
