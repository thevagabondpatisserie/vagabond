"""v965 ca TÍCH HỢP: bỏ hẳn Pancake, đơn nằm ở sổ đơn ERP (anh Việt 22/12/2026).

Trên ERPNext thật, công tắc bật trong Cài đặt riêng của ca, "Vẫn đọc đơn cũ" tắt, mọi lượt ra mạng bị cấm:
  1. Lên đơn bằng thẻ Tạo đơn không có hội thoại, bấm hai lần ra một đơn; đơn sang Vận đơn đúng món, tiền thu hộ; sửa, xác nhận, huỷ;
     bản cũ không ghi đè; không sinh bút toán, dòng kho.
  2. Đơn web, chat, đơn tặng gọi API đơn như cũ thì vào sổ đơn ERP; giá theo ERP; sửa bằng thẻ Tạo đơn.
  3. Tiền chuyển khoản có mã đơn (đứng đầu hay cuối nội dung) lên đơn đúng một lần; dòng mang hai mã bỏ qua.
  4. H10.5: hoá đơn nháp từ đơn ERP bằng đúng tổng đơn, đối chiếu ngược về đơn; chưa ghi sổ, không bút toán.

Dữ liệu giả, cách ly (H8 loại 15): món, tài khoản ngân hàng, ngày giao mười năm sau của ca. Không commit."""

import json
from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, get_datetime, today

from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import don_erp_thuan as F
from vagabond import hop_thu_don as D
from vagabond import sua_don as SD
from vagabond import van_don as vd
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue, _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi

NGAY = str(add_days(today(), 3653))
CUA_HANG = {"ma": "KT965", "ten": "Tiệm Kiểm 965", "ngan": "KT965", "nhan": "Nhận tại Tiệm Kiểm 965", "dia_chi": "9 Đường Giả"}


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
		cfg = lambda: frappe._dict(pancake_shop_id="965")  # noqa: E731
		for p in (patch.object(frappe.db, "commit", lambda *a, **k: None), patch("vagabond.lib.cfg", cfg), patch("vagabond.lib.key", lambda *a: "THU"),
				patch("vagabond.pickup.ds", lambda *a, **k: [CUA_HANG]), patch.object(D, "_sales_hop_le", lambda: {frappe.session.user}),
				patch.object(C, "_giu_ben", lambda: None), patch.object(C, "_keo_ngay", lambda giao: None), patch("requests.get", _cam_mang),
				patch("requests.post", _cam_mang), patch("requests.put", _cam_mang)):
			st.enter_context(p)
		yield


def _banh(gia):
	ma = _mon(None)
	frappe.db.set_value("Item", ma, {"standard_rate": gia, "item_name": "Bánh kiểm 965"}, update_modified=False)
	return ma


def _p(ma, sl=2, **k):
	"""Nội dung thẻ Tạo đơn Sales gõ."""
	return dict({"ten": "Khách Kiểm 965", "sdt": "0900000965", "nguoi_nhan_la_nguoi_dat": 1, "tai_quay": 0, "cua_hang": "KT965", "dia_chi": "1 Đường Giả, Phường Mẫu, TP Thử",
		"ngay": NGAY, "khung_gio": "9h - 11h", "mon": [{"ma": ma, "sl": sl}], "phi_giao": 30000, "mien_phi": 0, "giam": 10000, "ly_do_giam": "Khách quen",
		"loi_chuc": "Chúc vui", "ghi_chu": "Ít ngọt", "the": [], "thanh_toan": "chuyen_khoan", "sales": frappe.session.user, "vat": 0}, **k)


@ca("v1112 nút Mã QR ở Quản lý đơn hàng đặt trước: đơn VGB chuyển khoản ra ảnh mã QR đúng tài khoản, đúng số còn thiếu, đúng mã đơn; không bút toán")
def _ma_qr_don():
	ma, tk = _banh(200000), {"bank": "MB", "stk": "0000965965", "ten": "TIEM KIEM 965"}
	# thanh_toan nạp cfg, key từ đầu tệp nên _canh (thay ở lib) không tới; site của CI không có khoá Pancake.
	with _canh(), patch("vagabond.tai_khoan.tk_cho", lambda *a, **k: tk), patch("vagabond.thanh_toan.cfg", lambda: frappe._dict(pancake_shop_id="965")), \
			patch("vagabond.thanh_toan.key", lambda *a: "THU"):
		d = _len(_p(ma))
		if not d:
			return
		x = khong_nem("lấy mã QR", lambda: E.lay_qr(d["ma"])) or {}
		la("đúng số còn thiếu, nội dung là mã đơn", (x.get("so_tien"), x.get("noi_dung"), x.get("the")), (d["tien"]["con"], d["ma"], None))
		dung("có ảnh mã QR", str(x.get("anh")).startswith("data:image/svg+xml;base64,"))
		dung("link trang của đơn", "/don-hang/%s-" % d["ma"] in str(x.get("link")))
		from vagabond import qr_chuyen_khoan as Q

		yc = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": d["ma"]}, fields=["qr_text"])
		la("mã QR chở đúng tài khoản, số tiền, mã đơn", [y.qr_text for y in yc], [Q.ma_qr(tk, d["tien"]["con"], d["ma"])])
		la("không bút toán", frappe.db.count("GL Entry", {"against_voucher": d["ma"]}), 0)


def _sales_moi():
	return frappe.get_doc({"doctype": "User", "email": "sales965-%s@vidu.test" % frappe.generate_hash(length=6), "first_name": "Sales Kiểm 965",
		"send_welcome_email": 0}).insert(ignore_permissions=True).name


def _nhap(p):
	return khong_nem("lưu nháp ngoài chat", lambda: D.luu_nhap(None, None, json.dumps(p)))["ma"]


def _len(p):
	"""Lên đơn bằng thẻ Tạo đơn không có hội thoại -> đơn trong sổ đơn ERP."""
	r = khong_nem("lên đơn", lambda: D.len_don(_nhap(p)))
	return E.mo(r["ma_don"])["don"] if r else None


def _sua(ma, p, pb):
	return khong_nem("cập nhật đơn", lambda: SD.cap_nhat_don(ma, json.dumps(p), pb))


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


@ca("v965 lên đơn bằng thẻ Tạo đơn không có chat: bấm hai lần ra một đơn, giá theo ERP; Vận đơn có ngay đúng món, đúng tiền thu; sửa, ghi đã trả, xác nhận chạy theo; bản cũ không ghi đè; huỷ thì Vận đơn huỷ; không chứng từ kế toán")
def _vong_doi():
	ma = _banh(270000)
	with _canh():
		n = _nhap(_p(ma))
		la("nháp của Sales mở lại còn đủ", [(k["ma"], k["p"]["ten"], k["p"]["giam"]) for k in [D.mo_tao_don()]], [(n, "Khách Kiểm 965", 10000)])
		r = khong_nem("lên đơn", lambda: D.len_don(n))
		if not r:
			return
		d = E.mo(r["ma_don"])["don"]
		dung("mã đơn", C.la_ma(d["ma"]))
		la("tiền", (d["tien"]["tong"], d["tien"]["con"], d["tt"]), (560000, 560000, 0))
		la("bấm lại", D.len_don(n)["ma_don"], d["ma"])
		la("một đơn, nguồn Sales", [(x.name, x.nguon) for x in frappe.get_all(C.DT, filters={"sdt": "0900000965", "giao_luc": [">=", NGAY]}, fields=["name", "nguon"])], [(d["ma"], "Sales lên đơn")])
		la("lên xong thẻ trống, nhắc đơn vừa lên", [(k["ma"], [x["ma_don"] for x in k["da_len"]][:1]) for k in [D.mo_tao_don()]], [("", [d["ma"]])])
		_keo_khi_pancake_hong()
		v = _vd(d["ma"])
		dung("có Vận đơn dù Pancake hỏng", bool(v))
		if not v:
			return
		la("Vận đơn", (str(v.ngay_giao), v.khach, v.tag_gio, [(m.ma_hang, flt(m.so_luong)) for m in v.mon], flt(v.tien_thu_ho)), (NGAY, "Khách Kiểm 965", "9h - 11h", [(ma, 2.0)], 560000.0))
		m = khong_nem("mở thẻ Sửa đơn dù đã có Vận đơn", lambda: SD.mo_sua_don(d["ma"]))
		frappe.db.set_value("Item", ma, "standard_rate", 999000, update_modified=False)
		p = dict(m["p"], dia_chi="2 Đường Mới, Phường Mẫu", mon=[dict(m["p"]["mon"][0], sl=3)])
		x = khong_nem("xem trước", lambda: SD.xem_sua(d["ma"], json.dumps(p)))
		la("xem trước chưa ghi", (x["tong_cu"], x["tong_moi"], x["loi"], E.mo(d["ma"])["don"]["tien"]["tong"]), (560000, 830000, [], 560000))
		pb = m["sua"]["phien_ban"]
		_sua(d["ma"], p, pb)
		la("đổi số, giữ giá lúc lên dù món đổi giá", E.mo(d["ma"])["don"]["tien"]["tong"], 830000)
		nem("màn cũ không ghi đè", lambda: SD.cap_nhat_don(d["ma"], json.dumps(p), "2020-01-01 00:00:00"))
		dung("lưu vết", "2 thành 3" in " ".join(frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": d["ma"]}, pluck="content")))
		la("ghi đã trả", khong_nem("ghi", lambda: E.ghi_da_tra(d["ma"], "tien_mat", 300000))["tien"]["con"], 530000)
		la("ghi lại cùng cách là thay, không cộng", khong_nem("ghi", lambda: E.ghi_da_tra(d["ma"], "tien_mat", 200000))["tien"]["con"], 630000)
		nem("quá tổng", lambda: E.ghi_da_tra(d["ma"], "the", 700000))
		la("xác nhận", khong_nem("chốt", lambda: E.doi_trang_thai(d["ma"], 1))["tt"], 1)
		_keo()
		v = _vd(d["ma"])
		# Giảm 10.000 chia 3 bánh không chẵn nên đơn tách dòng 2 + 1 (don_hang._gan_giam_pancake): đếm tổng số bánh.
		la("Vận đơn theo bản sửa", (v.dia_chi, sum(flt(m.so_luong) for m in v.mon), flt(v.tien_thu_ho), frappe.db.count("Van Don", {"pancake_id": d["ma"]})), ("2 Đường Mới, Phường Mẫu", 3.0, 630000.0, 1))
		frappe.db.set_value("Van Don", v.name, "trang_thai", "Đang giao", update_modified=False)
		nem("đang giao thì khoá sửa", lambda: SD.cap_nhat_don(d["ma"], json.dumps(p), None))
		nem("đang giao thì khoá huỷ", lambda: E.doi_trang_thai(d["ma"], 6, "Khách đổi ý"))
		frappe.db.set_value("Van Don", v.name, "trang_thai", "Chờ giao", update_modified=False)
		h = khong_nem("huỷ", lambda: E.doi_trang_thai(d["ma"], 6, "Khách đổi ý"))
		la("đã huỷ, nhắc hoàn tiền", (h["tt"], "200.000" in h["loi_nhan"]), (6, True))
		_keo()
		la("Vận đơn huỷ", _vd(d["ma"]).trang_thai, "Huỷ")
		nem("huỷ rồi không sửa", lambda: E.doi_trang_thai(d["ma"], 1))
		la("không bút toán, hoá đơn, phiếu thu", _so_sach(d["ma"]), (0, 0, 0))


@ca("v1018 đồ kèm 0 đ trên thẻ Tạo đơn: đơn nhận đủ dòng, tổng tiền không đổi, Vận đơn thấy đúng số để bếp chuẩn bị; ô Vẫn đọc đơn cũ chưa lưu lần nào thì tính là bật")
def _do_kem():
	from vagabond import hop_thu_khach

	ma, kem = _banh(200000), _banh(0)
	with _canh():
		d = _len(_p(ma, mon=[{"ma": ma, "sl": 1}, {"ma": kem, "sl": 10}], phi_giao=0, giam=0))
		if not d:
			return
		la("tổng", (d["tien"]["tong"], d["tien"]["con"]), (200000, 200000))
		_keo()
		la("Vận đơn đủ món", sorted((m.ma_hang, flt(m.so_luong), flt(m.gia)) for m in _vd(d["ma"]).mon), sorted([(ma, 1.0, 200000.0), (kem, 10.0, 0.0)]))
		la("đã tắt đọc đơn cũ", hop_thu_khach._ket_noi(frappe.get_doc(C.CD))["pancake_doc_cu"], 0)
		frappe.db.sql("delete from tabSingles where doctype=%s and field='pancake_doc_cu'", (C.CD,))
		frappe.clear_document_cache(C.CD, C.CD)
		C.quen()
		la("chưa lưu lần nào là bật, màn và máy cùng một câu", (hop_thu_khach._ket_noi(frappe.get_doc(C.CD))["pancake_doc_cu"], C.doc_pancake()), (1, True))


@ca("v975 nhắc trước khi tạo đơn: đơn trùng số cùng ngày đọc từ sổ đơn ERP, Vận đơn, thẻ chat, mỗi đơn kể một lần, bỏ đơn huỷ; thiếu bánh theo Kiểm bánh hôm nay; chưa bấm Vẫn tạo thì chưa có đơn")
def _nhac_truoc():
	ma = _banh(100000)
	with _canh():
		n = _nhap(_p(ma))
		la("chưa có đơn nào thì không nhắc", D._nhac(n), [])
		a = khong_nem("đơn đầu", lambda: D.len_don(n, 1))["ma_don"]
		_keo()
		dung("đã có Vận đơn", bool(_vd(a)))
		n2 = _nhap(_p(ma))
		r = khong_nem("đơn hai", lambda: D.len_don(n2, 1))
		la("nhắc đúng một đơn", (r.get("ok"), len(r.get("nhac") or []), (r.get("nhac") or [""])[0].count("VGB")), (0, 1, 1))
		la("chưa tạo", frappe.db.get_value(D.DT, n2, "trang_thai"), "Nháp")
		la("ngày khác thì không trùng", D._don_trung(n2, "0900000965", str(add_days(NGAY, 1))), [])
		la("số khác thì không trùng", D._don_trung(n2, "0900000966", NGAY), [])
		khong_nem("huỷ đơn đầu", lambda: E.doi_trang_thai(a, 6, "Khách đổi ý"))
		_keo()
		la("đơn huỷ không tính", D._nhac(n2), [])
		chat = frappe.get_doc({"doctype": D.DT, "trang_thai": "Đã lên đơn", "ma_don": "KT-965", "don_pancake": "965965", "tong": 50000,
			"du_lieu": json.dumps(_p(ma), ensure_ascii=False)}).insert(ignore_permissions=True)
		la("đơn chat bên Pancake chưa sang Vận đơn", D._don_trung(n2, "0900000965", NGAY), [{"ma": "KT-965", "tien": 50000}])
		frappe.db.set_value(D.DT, chat.name, "huy_luc", today(), update_modified=False)
		la("đơn chat đã huỷ", D._don_trung(n2, "0900000965", NGAY), [])
		with patch.object(D, "nowdate", lambda: NGAY), patch.object(D, "now_datetime", lambda: get_datetime(NGAY + " 05:00:00")):
			frappe.get_doc({"doctype": "Kiem Banh Ngay", "ngay": NGAY, "dong": [{"ma_hang": ma, "ten_banh": "Bánh kiểm 965", "sx": 1}]}).insert(ignore_permissions=True)
			la("thiếu bánh", ["đơn cần 2" in x for x in D._nhac(n2)], [True])
		with patch.object(D, "now_datetime", lambda: get_datetime(NGAY + " 11:00:00")):
			nem("khung giờ đã qua thì không tạo", lambda: D.len_don(n2))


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


@ca("v975 sửa đơn web bằng thẻ Tạo đơn: mở đủ ô, giữ quà tặng và giá lúc đặt dù món đã ngừng bán; xem trước không ghi; bản cũ không ghi đè; Vận đơn theo; không chứng từ kế toán")
def _sua_don_web():
	import requests

	from vagabond.lib import PANCAKE

	ma, moi = _banh(100000), _banh(40000)
	with _canh():
		r = khong_nem("đơn web vào", lambda: C.qua(requests).post(PANCAKE + "/shops/1/orders", json={"bill_full_name": "Khách Kiểm 965", "bill_phone_number": "0900000965",
			"estimate_delivery_date": NGAY + "T03:00:00", "shipping_fee": 20000, "note": "Dòng một\nDòng hai", "items": [{"variation_id": ma, "quantity": 2},
			{"variation_id": ma, "quantity": 1, "is_bonus_product": True, "discount_each_product": 100000}], "shipping_address": {"full_name": "Khách Kiểm 965", "phone_number": "0900000965", "address": "1 Đường Giả, Phường Mẫu"}}))
		d = r.json()["data"]["id"]
		k = khong_nem("mở thẻ", lambda: SD.mo_sua_don(d))
		la("ô của thẻ", (k["sua"]["don_goc"], k["sua"]["tong_cu"], k["p"]["ghi_chu"], [(m["sl"], m["qua"]) for m in k["p"]["mon"]]), (1, 220000, "Dòng một\nDòng hai", [(2, 0), (1, 1)]))
		frappe.db.set_value("Item", ma, {"standard_rate": 999000, "disabled": 1}, update_modified=False)
		p = dict(k["p"], cua_hang="", dia_chi="2 Đường Mới, Phường Mẫu", mon=[dict(k["p"]["mon"][0], sl=3), k["p"]["mon"][1], {"ma": moi, "sl": 1}])
		la("tổng trên thẻ", khong_nem("tính", lambda: D.xem_tong(json.dumps(p), d))["tong"]["tong"], 360000)
		x = khong_nem("xem trước", lambda: SD.xem_sua(d, json.dumps(p)))
		la("xem trước chưa ghi", (x["tong_moi"], x["loi"], C.doc(d)["total_price_after_sub_discount"]), (360000, [], 220000))
		nem("bản cũ", lambda: SD.cap_nhat_don(d, json.dumps(p), "2020-01-01 00:00:00"))
		la("đã lưu", _sua(d, p, k["sua"]["phien_ban"])["tong"], 360000)
		la("dòng món", [(m["variation_id"], m["quantity"], bool(m.get("is_bonus_product"))) for m in C.doc(d)["items"]], [(ma, 3, False), (ma, 1, True), (moi, 1, False)])
		la("lưu lại y nguyên thì không đổi gì", (_sua(d, SD.mo_sua_don(d)["p"], SD.mo_sua_don(d)["sua"]["phien_ban"]) or {}).get("khong_doi"), 1)
		_keo()
		v = _vd(d)
		la("Vận đơn", (v.dia_chi, flt(v.tien_thu_ho)), ("2 Đường Mới, Phường Mẫu", 360000.0))
		la("không chứng từ", _so_sach(d), (0, 0, 0))


@ca("v965 tiền chuyển khoản mang mã đơn: lên đơn đúng một lần dù quét lại, dòng thứ hai cộng thêm, dòng mang hai mã bỏ qua, đơn giao đã lâu thôi dò; đủ tiền thì trang QR báo đã thanh toán; dòng sao kê không bị sửa")
def _tien():
	ct = nen.cong_ty()
	ma, ba = _banh(100000), _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	with _canh(), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		a = _len(_p(ma, phi_giao=0, giam=0))["ma"]
		b = _len(_p(ma, phi_giao=0, giam=0))["ma"]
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
		c = _len(_p(ma, phi_giao=0, giam=0))["ma"]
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

	ma, ct, sales = _banh(108000), nen.cong_ty(), _sales_moi()
	with _canh(), patch.object(D, "_sales_hop_le", lambda: {sales}):
		d = _len(_p(ma, phi_giao=0, giam=16000, sales=sales))["ma"]
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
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
		ds = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": d}, fields=["name", "docstatus", "grand_total", "rounded_total", "vgb_nguoi_ban"])
		la("Sales chốt đơn sang Người bán dù máy lập tờ", [x.vgb_nguoi_ban for x in ds], [sales])
		la("một hoá đơn nháp bằng tổng đơn", [(x.docstatus, flt(x.rounded_total) or flt(x.grand_total)) for x in ds], [(0, 200000.0)])
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": ["in", [x.name for x in ds] or [""]]}), 0)
		dung("đơn ERP khoá theo hoá đơn đã ghi sổ", bool(F.ly_do_khoa(1, "", 1)))


@ca("v1297 H10.5 Hàng tặng chọn ngay ở thẻ Tạo đơn: đơn giữ nguyên giá, Vận đơn thu 0 đ trước khi có hoá đơn; hoá đơn nháp vào Hàng tặng đúng loại, lý do, nguyên giá, Chờ duyệt; đồng bộ lại không đổi; chưa duyệt thì không ghi sổ được, không bút toán")
def _hang_tang():
	from vagabond import ban_hang, hang_tang

	ma, ct = _banh(108000), nen.cong_ty()
	with _canh():
		thieu = frappe.get_doc(D.DT, _nhap(_p(ma, thanh_toan="hang_tang", tang_ma="V1", tang_them="")))
		nem("thiếu tên người được tặng thì chưa lên được đơn", lambda: D.len_don(thieu.name))
		tam = khong_nem("đơn Tạm thiếu lý do vẫn giữ được bánh", lambda: D.len_don(thieu.name, tam=1))
		if tam:
			la("chưa thành hàng tặng", C.doc(tam["ma_don"]).get("hang_tang"), None)
			nem("chưa điền lý do thì chưa xác nhận được", lambda: D.xac_nhan_don(thieu.name))
			mo = khong_nem("mở Sửa đơn", lambda: SD.mo_sua_don(thieu.name))
			dien = json.dumps(dict(mo["p"], tang_them="Người Kiểm 965"), default=str)
			la("màn biết đơn Tạm, xem trước không lỗi, thấy thay đổi", (mo["sua"]["tam"], (lambda x: (x["loi"], len(x["thay_doi"])))(SD.xem_sua(thieu.name, dien))), (1, ([], 1)))
			khong_nem("điền lý do", lambda: SD.cap_nhat_don(thieu.name, dien, mo["sua"]["phien_ban"]))
			la("thành hàng tặng, không thu", (lambda o: (o["hang_tang"], o["con_thu"]))(C.doc(tam["ma_don"])), ({"ma": "V1", "them": "Người Kiểm 965"}, 0))
			khong_nem("đơn Tạm bỏ lý do để chọn lại", lambda: SD.cap_nhat_don(thieu.name, json.dumps(dict(mo["p"], tang_ma="", tang_them=""), default=str)))
			la("sổ đơn không giữ lý do đã bỏ", C.doc(tam["ma_don"]).get("hang_tang"), None)
			khong_nem("điền lại", lambda: SD.cap_nhat_don(thieu.name, dien))
			# van_don nạp cfg, key ở đầu tệp nên phải thay ngay tại đó, như _keo.
			with patch.object(vd, "cfg", lambda: frappe._dict(pancake_shop_id="965")), patch.object(vd, "key", lambda *a: "THU"):
				khong_nem("đủ lý do thì xác nhận được", lambda: D.xac_nhan_don(thieu.name))
			la("đơn sang Đã xác nhận", C.doc(tam["ma_don"])["status"], 1)
		x = _len(_p(ma, phi_giao=0, thanh_toan="hang_tang", tang_ma="V1", tang_them="Người Kiểm 965"))
		if not x:
			return
		d = x["ma"]
		khong_nem("chốt", lambda: E.doi_trang_thai(d, 1))
		o = C.doc(d)
		la("tổng nguyên giá, không trừ giảm giá, không thu", (o["total_price_after_sub_discount"], o["con_thu"], o["hang_tang"]["ma"]), (216000, 0, "V1"))
		_keo()
		v = _vd(d)
		la("vận đơn không thu tiền dù chưa có hoá đơn", flt(v.tien_thu_ho) if v else None, 0.0)
		khach = _khach()
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(o, today(), ct, khach))
			khong_nem("đồng bộ lại", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		ds = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": d}, pluck="name")
		la("một hoá đơn", len(ds), 1)
		si = frappe.get_doc("Sales Invoice", ds[0])
		la("đúng luồng, đúng lý do", (si.vgb_pt_thanh_toan, si.vgb_tang_loai, si.vgb_tang_ma_ly_do, si.vgb_tang_ly_do.endswith(": Người Kiểm 965")), (hang_tang.PT_TANG, "vip", "V1", True))
		la("nguyên giá, còn nháp, chờ duyệt", (flt(si.rounded_total) or flt(si.grand_total), si.docstatus, si.vgb_tang_duyet), (216000.0, 0, hang_tang.TT_CHO))
		frappe.db.savepoint("tang_1296")
		nem("chưa duyệt thì không ghi sổ", si.submit)
		frappe.db.rollback(save_point="tang_1296")
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": si.name}), 0)
		# Codex #1347: chọn nhầm, đổi hoá đơn sang Tiền mặt ở Doanh số thì link và Vận đơn cùng đòi đủ; đổi lại thì cùng 0 đ.
		from vagabond import the_so_don

		cach = lambda: json.loads(frappe.db.get_value(D.DT, {"don_pancake": d}, "du_lieu"))["thanh_toan"]  # noqa: E731
		thu = lambda: (C.doc(d)["con_thu"], the_so_don.con_phai_tra(d), vd._thu_khi_giao(C.doc(d), frappe.get_doc("Sales Invoice", ds[0]), {}), cach())  # noqa: E731
		khong_nem("bấm Lưu ở Doanh số với Tiền mặt", lambda: ban_hang.luu_thanh_toan(ds[0], pt="Tiền mặt", doi_pt=1))
		la("link, Vận đơn, thẻ đơn cùng thu đủ", thu(), (216000, 216000, 216000, "tien_mat"))
		khong_nem("bấm Lưu ở Doanh số với Hàng tặng", lambda: ban_hang.luu_thanh_toan(ds[0], pt="Hàng tặng", doi_pt=1))
		la("cùng thôi thu", thu(), (0, 0, 0, "hang_tang"))
		si = frappe.get_doc("Sales Invoice", ds[0])
		si.vgb_pt_thanh_toan = "Tiền mặt"
		khong_nem("sửa thẳng trên hoá đơn", lambda: si.save(ignore_permissions=True))
		la("cũng thu đủ", thu(), (216000, 216000, 216000, "tien_mat"))


@ca("v1121 H10.5 cơ quan không có mã số thuế: thẻ Tạo đơn gõ 0 vẫn lên đơn; hoá đơn nháp mang đúng tên, địa chỉ, email, ô mã số thuế trống, tiền và thuế y như đơn không xin hoá đơn; không bút toán; khách được nhớ công ty")
def _khong_mst():
	from vagabond import ban_hang, cong_ty_khach
	from vagabond.minvoice_an_toan import nguoi_mua

	ma, ct, sales, khach = _banh(108000), nen.cong_ty(), _sales_moi(), _khach()
	ten, dc = "Uỷ ban nhân dân Phường Mẫu 1121", "1 Đường Giả, Phường Mẫu"
	hd = {"vat": 1, "mst": "0", "ten_cty": ten, "dia_chi_cty": dc, "email_hd": "vp1121@vidu.test"}

	def nhap(**k):
		d = _len(_p(ma, phi_giao=0, giam=16000, sales=sales, **k))["ma"]
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
			khong_nem("đồng bộ lại", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		return frappe.get_doc("Sales Invoice", frappe.db.get_value("Sales Invoice", {"custom_pancake_id": d}))
	with _canh(), patch.object(D, "_sales_hop_le", lambda: {sales}):
		thuong, co_quan = nhap(sdt="0900001121"), nhap(**hd)
		la("bốn ô người mua", [co_quan.get(k) or "" for k in ban_hang.TRUONG_XHD], [ten, "", dc, "vp1121@vidu.test"])
		la("đơn không xin hoá đơn vẫn là người tiêu dùng", thuong.vgb_xhd_ten, ban_hang.XHD_MAC_DINH)
		la("tiền, thuế, tài khoản không đổi vì khác người mua", [(flt(x.grand_total), flt(x.total_taxes_and_charges), x.docstatus,
			[t.account_head for t in x.taxes], [i.income_account for i in x.items]) for x in (co_quan,)],
			[(flt(thuong.grand_total), flt(thuong.total_taxes_and_charges), 0, [t.account_head for t in thuong.taxes], [i.income_account for i in thuong.items])])
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": ["in", [thuong.name, co_quan.name]]}), 0)
		dung("gói gửi m-invoice mang tên cơ quan", ten in json.dumps(nguoi_mua(co_quan), ensure_ascii=False, default=str))
		dung("sửa ở Doanh số cũng nhận", khong_nem("lưu", lambda: ban_hang.luu_xhd(co_quan.name, ten=ten, mst="", dia_chi=dc))["ok"])
		cong_ty_khach.ghi_tu_don(khach, hd)
		cong_ty_khach.ghi_tu_don(khach, hd)
		la("nhớ đúng một dòng", [(x["mst"], x["ten_cty"]) for x in cong_ty_khach.cua(khach) if x["ma"]], [("", ten)])
		cong_ty_khach.bo(khach, "", ten)
		la("bỏ được", [x for x in cong_ty_khach.cua(khach) if x["ten_cty"] == ten], [])


@ca("v1121 yêu cầu hoá đơn của đơn web: đơn vị không có mã số thuế lưu được khi có tên; trống cả hai hay mã gõ dở thì không")
def _yeu_cau_khong_mst():
	def tao(**k):
		return frappe.get_doc(dict({"doctype": "Vagabond Hoa Don", "ma_don": "KT1121" + frappe.generate_hash(length=8), "tinh_trang": "Chua xuat"}, **k)).insert(ignore_permissions=True)
	d = khong_nem("có tên, không mã", lambda: tao(ten_cong_ty="Trường Mẫu 1121", dia_chi="1 Đường Giả"))
	nem("trống cả hai", lambda: tao())
	nem("mã gõ dở", lambda: tao(ten_cong_ty="Trường Mẫu 1121", ma_so_thue="0100"))
	from vagabond import ban_hang

	la("sang hoá đơn", ban_hang._thong_tin_xhd({"note": ""}, d.ma_don), {"vgb_xhd_ten": "Trường Mẫu 1121", "vgb_xhd_mst": "", "vgb_xhd_dia_chi": "1 Đường Giả", "vgb_xhd_email": ""})
