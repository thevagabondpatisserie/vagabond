"""v965 ca TÍCH HỢP: bỏ hẳn Pancake, đơn nằm ở sổ đơn ERP (anh Việt 22/12/2026).

Trên ERPNext thật, công tắc bật trong Cài đặt riêng của ca, "Vẫn đọc đơn cũ" tắt, mọi lượt ra mạng bị cấm:
  1. Lên đơn từ màn, bấm hai lần ra một đơn; đơn sang Vận đơn đúng món, tiền thu hộ; sửa, xác nhận, huỷ;
     bản cũ không ghi đè; không sinh bút toán, dòng kho.
  2. Đơn web, chat, đơn tặng gọi API đơn như cũ thì vào sổ đơn ERP; giá theo ERP.
  3. Tiền chuyển khoản có mã đơn (đứng đầu hay cuối nội dung) lên đơn đúng một lần; dòng mang hai mã bỏ qua.
  4. H10.5: hoá đơn nháp từ đơn ERP bằng đúng tổng đơn, đối chiếu ngược về đơn; chưa ghi sổ, không bút toán.

Dữ liệu giả, cách ly (H8 loại 15): món, tài khoản ngân hàng, ngày giao mười năm sau của ca. Không commit."""

import json
from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import don_erp_thuan as F
from vagabond import van_don as vd
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue, _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi

NGAY = str(add_days(today(), 3653))


def nem(nhan, ham, loai=frappe.ValidationError):
	"""Lời gọi phải bị chặn đúng lớp lỗi."""
	try:
		ham()
	except loai:
		return dung(nhan, True)
	dung(nhan + ": phải bị chặn", False)


def _cam_mang(*a, **k):
	raise AssertionError("Không được gọi ra mạng: %s" % (a[:2],))


@contextmanager
def _canh():
	"""Công tắc bật từ hôm nay, thôi đọc Pancake; không commit, không xếp việc nền, không ra mạng."""
	with nen.singles_rieng(C.CD), ExitStack() as st:
		for o, v in (("bo_pancake", 1), ("bo_pancake_tu", today()), ("pancake_doc_cu", 0)):
			frappe.db.set_single_value(C.CD, o, v, update_modified=False)
		C.quen()
		st.callback(C.quen)
		for p in (patch.object(C, "_giu_ben", lambda: None), patch.object(C, "_keo_ngay", lambda giao: None), patch("requests.get", _cam_mang),
				patch("requests.post", _cam_mang), patch("requests.put", _cam_mang)):
			st.enter_context(p)
		yield


def _banh(gia):
	ma = _mon(None)
	frappe.db.set_value("Item", ma, {"standard_rate": gia, "item_name": "Bánh kiểm 965"}, update_modified=False)
	return ma


def _p(ma, sl=2, **k):
	return dict({"ten": "Khách Kiểm 965", "sdt": "0900000965", "nhan_rieng": 0, "tu_lay": 0, "cua_hang": "", "dia_chi": "1 Đường Giả, Phường Mẫu, TP Thử",
		"ngay": NGAY, "khung_gio": "9h - 11h", "mon": [{"ma": ma, "sl": sl}], "phi_giao": 30000, "giam": 10000, "loi_chuc": "Chúc vui", "ghi_chu": "Ít ngọt",
		"the": [], "hd": 0}, **k)


def _luu(p, ma=None, **k):
	return khong_nem("lưu", lambda: E.luu(ma, json.dumps(p), **k))


def _keo():
	"""Lượt đồng bộ Vận đơn thật cho riêng ngày của ca."""
	with patch.object(vd, "cfg", lambda: frappe._dict(pancake_shop_id="THU")), patch.object(vd, "key", lambda *a: "THU"), \
			patch.object(vd, "cache_get", lambda *a: None), patch.object(vd, "cache_set", lambda *a: None):
		ra = khong_nem("đồng bộ Vận đơn", lambda: vd._dong_bo_pancake_ruot(NGAY))
	la("không đơn nào lỗi", (ra or {}).get("loi"), [])


def _keo_khi_pancake_hong():
	with patch.object(vd, "cfg", lambda: frappe._dict(pancake_shop_id="THU")), patch.object(vd, "key", lambda *a: "THU"), \
			patch.object(vd, "cache_get", lambda *a: None), patch.object(vd, "cache_set", lambda *a: None), patch.object(vd, "_keo_don", _cam_mang):
		ra = khong_nem("đồng bộ khi Pancake hỏng", lambda: vd._dong_bo_pancake_ruot(NGAY))
	la("nói rõ chỉ có đơn ERP", ["chỉ lấy đơn nằm trong ERP" in x["loi"] for x in (ra or {}).get("loi") or []], [True])


def _vd(ma):
	d = frappe.db.get_value("Van Don", {"pancake_id": ma}, "name")
	return frappe.get_doc("Van Don", d) if d else None


def _so_sach(ma):
	return (frappe.db.count("GL Entry", {"remarks": ["like", "%" + ma + "%"]}), frappe.db.count("Sales Invoice", {"custom_pancake_id": ma}),
		frappe.db.count("Payment Entry", {"reference_no": ["like", "%" + ma + "%"]}))


@ca("v965 lên đơn từ màn: bấm hai lần ra một đơn, giá theo ERP; Vận đơn có ngay đúng món, đúng tiền thu; sửa, ghi đã trả, xác nhận chạy theo; bản cũ không ghi đè; huỷ thì Vận đơn huỷ; không chứng từ kế toán")
def _vong_doi():
	ma = _banh(270000)
	with _canh():
		khoa = frappe.generate_hash(length=24)
		d = _luu(_p(ma), khoa_gui=khoa)
		if not d:
			return
		dung("mã đơn", C.la_ma(d["ma"]))
		la("tiền", (d["tien"]["tong"], d["tien"]["con"], d["tt"]), (560000, 560000, 0))
		la("bấm lại cùng khoá", _luu(_p(ma), khoa_gui=khoa)["ma"], d["ma"])
		la("một đơn", frappe.db.count(C.DT, {"khoa_gui": khoa}), 1)
		_keo_khi_pancake_hong()
		v = _vd(d["ma"])
		dung("có Vận đơn dù Pancake hỏng", bool(v))
		if not v:
			return
		la("Vận đơn", (str(v.ngay_giao), v.khach, v.tag_gio, [(m.ma_hang, flt(m.so_luong)) for m in v.mon], flt(v.tien_thu_ho)), (NGAY, "Khách Kiểm 965", "9h - 11h", [(ma, 2.0)], 560000.0))
		m = E.mo(d["ma"])["don"]
		frappe.db.set_value("Item", ma, {"standard_rate": 999000, "disabled": 1}, update_modified=False)
		p = dict(m["p"], dia_chi="2 Đường Mới, Phường Mẫu", mon=[dict(m["p"]["mon"][0], sl=3)])
		s = _luu(p, d["ma"], phien_ban=m["phien_ban"])
		la("đổi số, giữ giá lúc lên dù món đổi giá, ngừng bán", s["tien"]["tong"], 830000)
		nem("màn cũ không ghi đè", lambda: E.luu(d["ma"], json.dumps(p), phien_ban="2020-01-01 00:00:00"))
		dung("lưu vết", "2 thành 3" in " ".join(frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": d["ma"]}, pluck="content")))
		la("ghi đã trả", khong_nem("ghi", lambda: E.ghi_da_tra(d["ma"], "tien_mat", 300000))["tien"]["con"], 530000)
		la("ghi lại cùng cách là thay, không cộng", khong_nem("ghi", lambda: E.ghi_da_tra(d["ma"], "tien_mat", 200000))["tien"]["con"], 630000)
		nem("quá tổng", lambda: E.ghi_da_tra(d["ma"], "the", 700000))
		la("xác nhận", khong_nem("chốt", lambda: E.doi_trang_thai(d["ma"], 1))["tt"], 1)
		_keo()
		v = _vd(d["ma"])
		la("Vận đơn theo bản sửa", (v.dia_chi, flt(v.mon[0].so_luong), flt(v.tien_thu_ho), frappe.db.count("Van Don", {"pancake_id": d["ma"]})), ("2 Đường Mới, Phường Mẫu", 3.0, 630000.0, 1))
		frappe.db.set_value("Van Don", v.name, "trang_thai", "Đang giao", update_modified=False)
		nem("đang giao thì khoá sửa", lambda: E.luu(d["ma"], json.dumps(p), phien_ban=E.mo(d["ma"])["don"]["phien_ban"]))
		nem("đang giao thì khoá huỷ", lambda: E.doi_trang_thai(d["ma"], 6, "Khách đổi ý"))
		frappe.db.set_value("Van Don", v.name, "trang_thai", "Chờ giao", update_modified=False)
		h = khong_nem("huỷ", lambda: E.doi_trang_thai(d["ma"], 6, "Khách đổi ý"))
		la("đã huỷ, nhắc hoàn tiền", (h["tt"], "200.000" in h["loi_nhan"]), (6, True))
		_keo()
		la("Vận đơn huỷ", _vd(d["ma"]).trang_thai, "Huỷ")
		nem("huỷ rồi không sửa", lambda: E.doi_trang_thai(d["ma"], 1))
		la("không bút toán, hoá đơn, phiếu thu", _so_sach(d["ma"]), (0, 0, 0))


@ca("v965 đường API đơn cũ (web, chat, đơn tặng) vào sổ đơn ERP: không ra mạng, giá theo ERP, đọc lại theo mã, theo ngày, theo số điện thoại; ngày công tắc chưa tới thì không")
def _cua_api():
	import requests

	from vagabond.lib import PANCAKE

	ma, ds = _banh(100000), PANCAKE + "/shops/1/orders"
	with _canh():
		q = C.qua(requests)
		r = khong_nem("tạo", lambda: q.post(ds, params={"api_key": "x"}, json={"bill_full_name": "Khách Kiểm 965", "bill_phone_number": "0900000965",
			"estimate_delivery_date": NGAY + "T03:00:00", "items": [{"variation_id": ma, "quantity": 2, "retail_price": 1}],
			"shipping_address": {"full_name": "Khách Kiểm 965", "phone_number": "0900000965", "address": "1 Đường Giả"}}))
		o = r.json()["data"]
		la("tạo", (r.status_code, C.la_ma(o["id"]), o["total_price_after_sub_discount"]), (200, True, 200000))
		la("đọc một đơn", q.get(ds + "/" + o["id"]).json()["data"]["items"][0]["variation_info"]["display_id"], ma)
		dau, cuoi = vd._khoang_unix(NGAY)
		dem = lambda **p: [x["id"] for x in q.get(ds, params=p).json()["data"]]  # noqa: E731
		la("theo ngày giao", dem(updateStatus="estimate_delivery_date", startDateTime=dau, endDateTime=cuoi, page_number=1), [o["id"]])
		la("trang hai rỗng", dem(updateStatus="estimate_delivery_date", startDateTime=dau, endDateTime=cuoi, page_number=2), [])
		dung("theo số điện thoại", o["id"] in dem(search="0900000965", page_number=1))
		la("sửa", q.put(ds + "/" + o["id"], json={"shipping_fee": 20000}).json()["data"]["total_price_after_sub_discount"], 220000)
		sai = q.post(ds, json={"bill_full_name": "x", "items": [{"variation_id": "KHONG-CO-965", "quantity": 1}]})
		la("món lạ: 422, không để lại đơn", (sai.status_code, "KHONG-CO-965" in sai.json()["message"]), (422, True))
		frappe.db.set_single_value(C.CD, "bo_pancake_tu", str(add_days(today(), 1)), update_modified=False)
		C.quen()
		la("chưa tới ngày", bool(C.bat()), False)
		nem("chưa tới ngày thì vẫn ra Pancake", lambda: C.qua(requests).post(ds, json={}), AssertionError)
		la("đơn ERP vẫn đọc được", C.qua(requests).get(ds + "/" + o["id"]).status_code, 200)


@ca("v965 tiền chuyển khoản mang mã đơn: lên đơn đúng một lần dù quét lại, dòng thứ hai cộng thêm, dòng mang hai mã bỏ qua, đơn giao đã lâu thôi dò; đủ tiền thì trang QR báo đã thanh toán; dòng sao kê không bị sửa")
def _tien():
	ct = nen.cong_ty()
	ma, ba = _banh(100000), _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	with _canh(), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		a = _luu(_p(ma, phi_giao=0, giam=0), khoa_gui=frappe.generate_hash(length=24))["ma"]
		b = _luu(_p(ma, phi_giao=0, giam=0), khoa_gui=frappe.generate_hash(length=24))["ma"]
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": a, "ma_bam": frappe.generate_hash(length=16), "so_tien": 200000, "tinh_trang": "Cho thanh toan"})
		yc.insert(ignore_permissions=True)
		g = _sao_ke(ba, 150000, a)
		_sao_ke(ba, 70000, "CK %s %s" % (a, b))
		khong_nem("quét", lambda: C.quet_tien([a, b]))
		khong_nem("quét lại", lambda: C.quet_tien([a, b]))
		la("một lần, dòng hai mã bỏ qua", (C.doc(a)["prepaid"], C.doc(a)["con_thu"], C.doc(b)["prepaid"]), (150000, 50000, 0))
		la("còn thiếu: chưa báo đã trả", frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang"), "Cho thanh toan")
		_sao_ke(ba, 50000, "MBVCB.1.%s.CT tu 0123" % a.lower())
		khong_nem("quét lần ba", lambda: C.quet_tien([a, b]))
		la("đủ", (C.doc(a)["prepaid"], C.doc(a)["con_thu"], frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang")), (200000, 0, "Da thanh toan"))
		for lui, mong in ((C.NGAY_DO_TIEN + 5, 0), (C.NGAY_DO_TIEN - 5, 200000)):
			frappe.db.set_value(C.DT, b, "giao_luc", str(add_days(today(), -lui)) + " 10:00:00", update_modified=False)
			if lui > C.NGAY_DO_TIEN:
				_sao_ke(ba, 200000, b)
			khong_nem("quét đơn đã giao", lambda: C.quet_tien([b]))
			la("đơn giao %s ngày trước" % lui, C.doc(b)["prepaid"], mong)
		# Sales ghi tay trước rồi sao kê báo về: cùng một khoản, đơn chỉ nhận một lần.
		c = _luu(_p(ma, phi_giao=0, giam=0), khoa_gui=frappe.generate_hash(length=24))["ma"]
		khong_nem("ghi tay", lambda: E.ghi_da_tra(c, "chuyen_khoan", 150000))
		_sao_ke(ba, 150000, c)
		khong_nem("quét sau ghi tay", lambda: C.quet_tien([c]))
		m = E.mo(c)["don"]
		la("không cộng hai lần", (C.doc(c)["prepaid"], C.doc(c)["transfer_money"], m["tien"]["con"], m["tu_ngan_hang"]), (150000, 0, 50000, 150000))
		la("màn đơn mang theo tình trạng ERP", (m["erp"]["tt"], m["erp"]["erp_loi"]), ("cho_giao", ""))
		dung("có vết", "không cộng hai lần" in " ".join(frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": c}, pluck="content")))
		nem("ghi nhỏ hơn sao kê", lambda: E.ghi_da_tra(c, "chuyen_khoan", 100000))
		la("khách chuyển thêm", khong_nem("ghi thêm", lambda: E.ghi_da_tra(c, "chuyen_khoan", 200000))["tien"]["con"], 0)
		la("không chứng từ cho đơn ghi tay", _so_sach(c), (0, 0, 0))
		g.reload()
		la("sao kê giữ nguyên", (flt(g.unallocated_amount), len(g.payment_entries)), (150000.0, 0))
		la("không chứng từ", _so_sach(a), (0, 0, 0))


@ca("v965 H10.5 hoá đơn nháp từ đơn ERP: khách trả đúng tổng đơn (món, giảm giá, phí giao), nối ngược về mã đơn, còn nháp chờ kế toán, không bút toán; đồng bộ lại không lập đôi")
def _hoa_don():
	from vagabond import ban_hang

	ma, ct = _banh(108000), nen.cong_ty()
	with _canh():
		d = _luu(_p(ma, phi_giao=0, giam=16000), khoa_gui=frappe.generate_hash(length=24), xac_nhan=1)["ma"]
		o = C.doc(d)
		la("tổng đơn", o["total_price_after_sub_discount"], 200000)
		rows, thieu = ban_hang._dong_hang(o)
		la("dòng món tính như đơn Pancake, không thiếu mã", (ban_hang._lech_pancake(o, rows), thieu), (0, []))
		khach = _khach()
		# Nhịp đồng bộ thật bật cờ vgb_dong_bo quanh mỗi lượt. Ngày hôm nay: ngày mười năm sau chưa có năm tài chính.
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(o, today(), ct, khach))
			khong_nem("đồng bộ lại", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		ds = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": d}, fields=["name", "docstatus", "grand_total", "rounded_total"])
		la("một hoá đơn nháp bằng tổng đơn", [(x.docstatus, flt(x.rounded_total) or flt(x.grand_total)) for x in ds], [(0, 200000.0)])
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": ["in", [x.name for x in ds] or [""]]}), 0)
		dung("đơn ERP khoá theo hoá đơn đã ghi sổ", bool(F.ly_do_khoa(1, "", 1)))
