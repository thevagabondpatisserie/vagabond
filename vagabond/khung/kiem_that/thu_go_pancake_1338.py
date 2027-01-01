"""v1350 ca TÍCH HỢP: chép đơn cũ từ Pancake về sổ đơn ERP rồi bàn giao (anh Việt 01/01/2027).

Trên ERPNext thật, Pancake là bản giả trong ca, mọi lượt ra mạng bị cấm:
  1. Bản vá: công tắc bỏ Pancake bật, hết ngày bắt đầu; ô đọc đơn cũ giữ nguyên để việc chép tự tắt.
  2. Đang chép thì đơn mã số vẫn là của Pancake; bàn giao xong thì đọc, tìm, sửa ở ERP, đúng số, đúng tiền.
  3. Vận đơn lập từ đơn đã chép: đúng món, đúng số phải thu. Không bút toán, không dòng kho.
  4. Sau bàn giao: đơn mới lên bên Pancake thì chép về và báo; đơn ERP đã sửa thì không bị đè.

Dữ liệu giả, cách ly (H8 loại 15): mã đơn chín chữ số, ngày giao mười năm sau, mốc chép ghi ở khoá riêng của ca. Không commit."""

import datetime
import json
from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import flt, get_datetime

from vagabond import chuyen_pancake as P
from vagabond import cua_don as C
from vagabond import so_don_erp_thuan as S
from vagabond import van_don as vd
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke as _sao_ke_747
from vagabond.khung.kiem_that.thu_so_don_erp_965 import NGAY, _cam_mang, _tai_khoan_cong_ty_moi, _tk_ngan_hang, nem

A, B, M, N, X = "913380001", "913380002", "913380003", "913380004", "913380005"


def _luc(phut=0):
	return (datetime.datetime.utcnow() + datetime.timedelta(minutes=phut)).strftime("%Y-%m-%dT%H:%M:%S")


def _don(ma, mon, **k):
	return dict({"id": int(ma), "status": 1, "bill_full_name": "Khách Kiểm 1338", "bill_phone_number": "0900001338", "shipping_fee": 30000, "customer_pay_fee": True,
		"total_price": 330000, "total_price_after_sub_discount": 330000, "total_discount": 0, "surcharge": 0, "cash": 0, "transfer_money": 100000, "inserted_at": _luc(-600), "updated_at": _luc(-300),
		"estimate_delivery_date": S.utc_iso(get_datetime(NGAY + " 09:00:00")), "note_print": "", "note": "", "tags": [], "warehouse_info": {"name": "Kho giả"},
		"shipping_address": {"full_name": "Khách Kiểm 1338", "phone_number": "0900001338", "full_address": "1 Đường Giả, TP Thử", "address": "1 Đường Giả"},
		"items": [{"id": 1, "quantity": 2, "discount_each_product": 0, "is_discount_percent": False, "is_bonus_product": False, "note_product": "",
			"variation_id": "uuid-gia", "variation_info": {"display_id": mon, "name": "Bánh kiểm 1338", "retail_price": 150000}}]}, **k)


def _sao_ke(ba, tien, noi_dung, gio=True):
	"""Khách chuyển lúc này. gio=False: sao kê chỉ có ngày, như nhịp kéo SePay đôi khi trả."""
	g = _sao_ke_747(ba, tien, noi_dung)
	if gio:
		frappe.db.set_value("Bank Transaction", g.name, "vgb_gio_gd", str(frappe.utils.now_datetime())[:19], update_modified=False)
	return g


@contextmanager
def _canh(kho):
	"""kho: {mã: đơn} bên Pancake giả. Công tắc ở trạng thái site thật trước v1350: đã bỏ Pancake nhưng còn đọc đơn cũ."""
	def keo(c, k, kieu, tu, den):
		if kieu != "updated_at":
			return []
		return [json.loads(json.dumps(o)) for o in kho.values() if str(tu)[:19] <= str(P._gio_vn(o["updated_at"])) <= str(den)[:19]]
	tt, chuong = {}, []
	with nen.singles_rieng(C.CD), ExitStack() as st:
		for o, v in (("bo_pancake", 1), ("bo_pancake_tu", "2026-12-27"), ("pancake_doc_cu", 1)):
			frappe.db.set_single_value(C.CD, o, v, update_modified=False)
		C.quen()
		st.callback(C.quen)
		cfg = lambda: frappe._dict(pancake_shop_id="1338")  # noqa: E731

		def ghi(**k):
			tt.update(k)
			return dict(tt)
		for p in (patch.object(frappe.db, "commit", lambda *a, **k: None), patch("vagabond.lib.cfg", cfg), patch("vagabond.lib.key", lambda *a: "THU"), patch.object(vd, "cfg", cfg), patch.object(vd, "key", lambda *a: "THU"), patch.object(P, "_khoa_mang", lambda: (cfg(), "THU")),
				patch.object(P, "_keo", keo), patch.object(P, "_tt", lambda: dict(tt)), patch.object(P, "_ghi_tt", ghi), patch.object(P, "_anh_bang", lambda *a: None),
				patch.object(P, "_anh_mon", lambda *a: None), patch.object(C, "_keo_ngay", lambda giao: None), patch.object(C, "_giu_ben", lambda: None),
				patch("vagabond.chuong_chat.bao_ca", lambda *a, **k: chuong.append(a[0])), patch("requests.get", _cam_mang), patch("requests.post", _cam_mang), patch("requests.put", _cam_mang)):
			st.enter_context(p)
		yield tt, chuong


@ca("v1350 bản vá: bỏ Pancake luôn bật, hết ngày bắt đầu, không đụng ô đọc đơn cũ; chạy hai lần như một")
def _ban_va():
	from vagabond.patches import v1338_bo_han_pancake as V

	with nen.singles_rieng(C.CD):
		frappe.db.set_single_value(C.CD, "bo_pancake", 0, update_modified=False)
		frappe.db.set_single_value(C.CD, "bo_pancake_tu", "2099-01-01", update_modified=False)
		C.quen()
		la("trước", bool(C.bat()), False)
		for _ in range(2):
			khong_nem("chạy bản vá", V.execute)
			la("sau", (bool(C.bat()), C.con_doc_cu()), (True, True))
		frappe.db.set_single_value(C.CD, "pancake_doc_cu", 0, update_modified=False)
		V.execute()
		la("đã bàn giao rồi thì giữ", C.con_doc_cu(), False)
	C.quen()


@ca("v1350 chép đơn cũ: bàn giao xong thì đơn mã số đọc, tìm, sửa ở ERP; Vận đơn đúng món đúng tiền; không chứng từ kế toán")
def _chep():
	import requests

	from vagabond.lib import PANCAKE

	mon = _mon(None)
	frappe.db.set_value("Item", mon, {"standard_rate": 200000, "item_name": "Bánh kiểm 1338"}, update_modified=False)
	kho = {A: _don(A, mon), B: _don(B, mon, status=3, transfer_money=330000)}
	so = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"), frappe.db.count("Payment Entry"))  # noqa: E731
	truoc = so()
	with _canh(kho) as (tt, chuong):
		P._chep(list(kho.values()))
		la("đang chép: đơn mã số chưa phải đơn ERP", (C.doc_pancake(), C.la_ma(A)), (True, False))
		if not khong_nem("một lượt", P.mot_luot) and not tt.get("ngat"):
			return dung("bàn giao", False)
		la("bàn giao: thôi đọc Pancake, hai đơn ở ERP, số lạ thì không", (C.doc_pancake(), C.la_ma(A), C.la_ma(B), C.la_ma("913389999")), (False, True, True, False))
		o = C.doc(A)
		la("tiền giữ theo Pancake, không theo giá hôm nay", (o["total_price_after_sub_discount"], S.so(o.get("transfer_money"))), (330000, 100000))
		la("đơn đã giao giữ nguyên bản", frappe.db.get_value(C.DT, B, "cu_nguyen"), 1)
		q, ds = C.qua(requests), PANCAKE + "/shops/1338/orders"
		la("đọc một đơn không ra mạng", q.get(ds + "/" + A).status_code, 200)
		dung("tìm theo số điện thoại", A in [str(x["id"]) for x in q.get(ds, params={"search": "0900001338", "page_number": 1}).json()["data"]])
		khong_nem("lập Vận đơn", lambda: vd._dong_bo_pancake_ruot(NGAY))
		v = frappe.db.get_value("Van Don", {"pancake_id": A}, "name")
		dung("có vận đơn", bool(v))
		if v:
			d = frappe.get_doc("Van Don", v)
			la("món", [(m.ma_hang, flt(m.so_luong)) for m in d.mon], [(mon, 2.0)])
		la("sửa phí giao ở ERP", q.put(ds + "/" + A, json={"shipping_fee": 50000}).json()["data"]["total_price_after_sub_discount"], 350000)

		# Sau bàn giao có người còn dùng Pancake.
		kho[A] = _don(A, mon, updated_at=_luc(0), note="đổi bên Pancake", shipping_fee=0)
		kho[M] = _don(M, mon, updated_at=_luc(0))
		tt["doc_toi"] = str(get_datetime(tt["ngat"]) - datetime.timedelta(hours=1))[:19]
		khong_nem("lượt trông", P.mot_luot)
		la("đơn ERP đã sửa không bị đè, đơn mới chép về", (C.doc(A)["total_price_after_sub_discount"], C.la_ma(M)), (350000, True))
		la("báo Sales đúng hai đơn", sorted(chuong), ["Đơn %s hai bên lệch nhau" % A, "Đơn %s vừa lên bên Pancake" % M])
		chuong.clear()
		tt["doc_toi"] = str(get_datetime(tt["ngat"]) - datetime.timedelta(hours=1))[:19]
		P.mot_luot()
		la("chạy lại không báo lần hai", chuong, [])
	la("không bút toán, không dòng kho, không phiếu thu", so(), truoc)


@ca("v1350 chép hỏng giữa chừng: vẫn đọc Pancake, không mất đơn, lượt sau bàn giao được")
def _hong():
	mon = _mon(None)
	with _canh({A: _don(A, mon)}) as (tt, chuong):
		with patch.object(P, "_ngat", side_effect=ValueError("hỏng")), patch.object(frappe.db, "rollback", lambda *a, **k: None), patch.object(frappe, "log_error", lambda *a, **k: None):
			P.mot_luot()
		la("chưa bàn giao", (C.doc_pancake(), tt.get("ngat")), (True, None))
		P.mot_luot()
		la("lượt sau xong", (C.doc_pancake(), C.la_ma(A)), (False, True))


@ca("v1350 đơn còn mở chưa ghi ngày giao, 40 ngày không ai sửa: vẫn được chép trước khi ngắt; đơn đã giao cùng lúc đó thì thôi")
def _khong_ngay():
	mon = _mon(None)
	cu = _luc(-40 * 1440)
	with _canh({N: _don(N, mon, updated_at=cu, estimate_delivery_date=None), X: _don(X, mon, updated_at=cu, status=3)}) as (tt, chuong):
		khong_nem("một lượt", P.mot_luot)
		la("đã ngắt, đơn mở còn đủ tiền, đơn đã giao không chép", (C.doc_pancake(), C.la_ma(N), C.la_ma(X)), (False, True, False))
		la("phải thu", (C.doc(N) or {}).get("total_price_after_sub_discount"), 330000)
		_sao_ke(_tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name, 230000, "CK S1338O%sT1" % N)
		for _ in range(2):
			khong_nem("quét", lambda: C.quet_tien([N]))
			la("tiền về sau khi ngắt: nhận đúng một lần", (C.doc(N)["prepaid"], C.doc(N)["con_thu"]), (330000, 0))


@ca("v1350 một lần chuyển ghi hai đơn (hai mã số, hay mã số kèm mã VGB): quét hai lần cả hai đơn vẫn giữ nguyên số nợ; khoản ghi một mã thì vào đúng đơn")
def _hai_ma():
	mon, ba = _mon(None), _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
	with _canh({A: _don(A, mon), M: _don(M, mon)}) as (tt, chuong), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		khong_nem("một lượt", P.mot_luot)
		for o in (A, M):
			frappe.db.set_value(C.DT, o, "giao_luc", frappe.utils.now_datetime(), update_modified=False)
		no = lambda: [(C.doc(o)["prepaid"], C.doc(o)["con_thu"]) for o in (A, M)]  # noqa: E731
		la("lúc đầu", no(), [(100000, 230000)] * 2)
		_sao_ke(ba, 230000, "CK S1338O%sT1 S1338O%sT2" % (A, M))
		_sao_ke(ba, 230000, "CK S1338O%sT1 VGB2701E9999" % A)
		_sao_ke(ba, 230000, "CK S1338O%sT1 TCVAC345" % A)
		for _ in range(2):
			khong_nem("quét", lambda: C.quet_tien([A, M]))
			la("không tự chia", no(), [(100000, 230000)] * 2)
		_sao_ke(ba, 230000, "CK S1338O%sT1" % M)
		khong_nem("quét khoản rõ", lambda: C.quet_tien([A, M]))
		la("vào đúng đơn", no(), [(100000, 230000), (330000, 0)])


@ca("v1350 đơn cũ trả nhiều đợt, đơn đã giao còn nợ: tiền về sau khi ngắt cộng đủ vào phần đã cọc, quét lại không cộng nữa")
def _nhieu_dot():
	mon, ba = _mon(None), _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
	with _canh({A: _don(A, mon), M: _don(M, mon, status=3)}) as (tt, chuong), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		khong_nem("một lượt", P.mot_luot)
		for o in (A, M):
			frappe.db.set_value(C.DT, o, "giao_luc", frappe.utils.now_datetime(), update_modified=False)
		no = lambda: [(C.doc(o)["prepaid"], C.doc(o)["con_thu"]) for o in (A, M)]  # noqa: E731
		for tien, mong in ((150000, (250000, 80000)), (80000, (330000, 0))):
			_sao_ke(ba, tien, "CK S1338O%sT1" % A)
			_sao_ke(ba, tien, "CK S1338O%sT1" % M)
			for _ in range(2):
				khong_nem("quét", lambda: C.quet_tien([A, M]))
				la("sau khi về %s" % tien, no(), [mong] * 2)


@ca("v1350 sao kê không ghi giờ, cùng ngày với mốc chép: không cộng hai lần khoản cọc, báo Sales soát đúng một lần")
def _thieu_gio():
	mon, ba = _mon(None), _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
	with _canh({A: _don(A, mon)}) as (tt, chuong), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		khong_nem("một lượt", P.mot_luot)
		frappe.db.set_value(C.DT, A, "giao_luc", frappe.utils.now_datetime(), update_modified=False)
		# Ngày trên sao kê theo đúng ngày của bản đơn: ca chạy lúc rạng sáng vẫn đúng.
		g = _sao_ke(ba, 100000, "CK S1338O%sT1" % A, gio=False)
		frappe.db.set_value("Bank Transaction", g.name, "date", str(C.doc(A)["pancake_chot"]["moc"])[:10], update_modified=False)
		for _ in range(2):
			khong_nem("quét", lambda: C.quet_tien([A]))
			la("giữ nguyên số đã trả", (C.doc(A)["prepaid"], C.doc(A)["con_thu"]), (100000, 230000))
		la("máy tự coi là khoản cọc: không rung máy ai, không thành việc", ([x for x in chuong if "soát tiền" in x], C.don_cho_soat([A])), ([], []))


@ca("v1382 dòng sao kê thiếu giờ nhiều hơn khoản cọc mà đơn còn nợ: không báo từng đơn, hiện một dòng cho Kế toán, ghi lại tổng đã trả thì hết")
def _thieu_gio_mo_ho():
	from vagabond import don_erp, viec_ke_toan

	mon, ba = _mon(None), _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
	with _canh({A: _don(A, mon), B: _don(B, mon)}) as (_tt, chuong), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		khong_nem("một lượt", P.mot_luot)
		g = _sao_ke(ba, 150000, "CK S1338O%sT1" % A, gio=False)
		frappe.db.set_value("Bank Transaction", g.name, "date", str(C.doc(A)["pancake_chot"]["moc"])[:10], update_modified=False)
		frappe.db.set_value(C.DT, A, "giao_luc", frappe.utils.now_datetime(), update_modified=False)
		khong_nem("quét", lambda: C.quet_tien([A, B]))
		la("không cộng hai lần", (C.doc(A)["prepaid"], C.doc(A)["con_thu"]), (150000, 180000))
		cho = C.don_cho_soat([A, B])
		la("chỉ đơn mơ hồ", [r.name for r in cho], [A])
		la("một dòng, mở đúng đơn", [(d["so"], d["tien"], d["don"]) for d in viec_ke_toan.gom_soat_tien(cho)], [(1, 180000, A)])
		la("không rung máy", [x for x in chuong if "soát tiền" in x], [])
		vai = lambda *v: patch.object(frappe, "get_roles", lambda *a, **k: list(v))  # noqa: E731
		with vai("Accounts User"):
			nem("kế toán xem, không ghi sổ: không ghi được", lambda: don_erp.ghi_da_tra(A, "chuyen_khoan", 250000), frappe.PermissionError)
		with vai("Accounts User", don_erp.VAI_SOAT):
			nem("đơn không có dấu thì không", lambda: don_erp.ghi_da_tra(B, "chuyen_khoan", 200000), frappe.PermissionError)
			nem("cách trả khác thì không", lambda: don_erp.ghi_da_tra(A, "tien_mat", 50000), frappe.PermissionError)
			la("nút hiện đúng đơn", [(x["cho_soat"], x["duoc_soat"]) for x in (don_erp._xem(A), don_erp._xem(B))], [(1, 1), (0, 0)])
			khong_nem("ghi lại tổng", lambda: don_erp.ghi_da_tra(A, "chuyen_khoan", 250000))
			nem("xong rồi thì hết quyền", lambda: don_erp.ghi_da_tra(A, "chuyen_khoan", 300000), frappe.PermissionError)
		la("đã cộng khoản khách trả thêm, hết việc", (C.doc(A)["con_thu"], C.don_cho_soat([A, B])), (80000, []))
		khong_nem("quét lại", lambda: C.quet_tien([A, B]))
		la("quét lại giữ nguyên", (C.doc(A)["con_thu"], C.don_cho_soat([A, B])), (80000, []))


@ca("v1350 bấm Đã giao trễ hơn ngày giao: lập đúng một hoá đơn nháp mang ngày giao, không ghi sổ; đơn đã có tờ, tờ đã huỷ, đơn số cũ trước 2027 thì thôi")
def _giao_tre():
	from vagabond import ban_hang as bh
	from vagabond.ngay_ban import TRUONG

	mon = _mon(None)
	qua, nay = str(frappe.utils.add_days(frappe.utils.nowdate(), -1)), frappe.utils.nowdate()
	v1, v2, v3 = "VGB9912E9991", "VGB9912E9992", "VGB9912E9993"
	with _canh({A: _don(A, mon, status=3, transfer_money=330000)}) as (tt, _ch):
		P._chep([_don(A, mon, status=3, transfer_money=330000)])
		for m, tt_don in ((v1, 3), (v2, 1), (v3, 3)):
			o = S.tinh_tien(dict(_don(A, mon, status=tt_don, shipping_fee=0, transfer_money=0), id=m, display_id=m))
			d = frappe.new_doc(C.DT)
			d.update(dict(S.o_tim(o), trang_thai=tt_don, giao_luc=qua + " 09:00:00", du_lieu=json.dumps(o, ensure_ascii=False)))
			d.flags.qua_cua_don = True
			d.flags.ignore_permissions = True
			d.insert(set_name=m)
		frappe.db.set_value(C.DT, A, "giao_luc", qua + " 09:00:00", update_modified=False)
		ds = [A, v1, v2, v3]
		tim = lambda: sorted(str(o["id"]) for o, _n in bh._don_giao_tre(nay, ds))  # noqa: E731
		with patch.object(bh, "NGAY_TU_LAP_DON_CU", "2000-01-01"):
			la("đang chép: đơn số cũ chờ bàn giao; đơn chưa giao thì không", tim(), [v1, v3])
			P.mot_luot()
			frappe.db.set_value(C.DT, A, "giao_luc", qua + " 09:00:00", update_modified=False)
			la("bàn giao xong: có cả đơn số cũ", tim(), sorted([A, v1, v3]))
		with patch.object(bh, "NGAY_TU_LAP_DON_CU", "2999-01-01"):
			la("đơn số cũ trước mốc: để anh Việt quyết", tim(), [v1, v3])
			but = frappe.db.count("GL Entry")
			ct, khach = nen.cong_ty(), _khach()
			with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
					patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
				for o, n in bh._don_giao_tre(nay, [v1, v3]):
					khong_nem("lập nháp " + o["id"], lambda o=o, n=n: la("tạo mới", bh._upsert_hoa_don(o, n, ct, khach)[0], "tao_moi"))
			hd = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": v1}, fields=["name", "docstatus", "posting_date", "grand_total", "rounded_total", "remarks"])
			la("một tờ nháp, đúng ngày giao, đúng tổng đơn", [(x.docstatus, str(x.posting_date), flt(x.rounded_total) or flt(x.grand_total)) for x in hd], [(0, qua, 300000.0)])
			la("ghi chú không nhắc Pancake", hd[0].remarks.startswith("Đơn #" + v1), True)
			la("không bút toán nào", frappe.db.count("GL Entry"), but)
			la("đã có tờ: thôi", tim(), [])
			frappe.db.set_value("Sales Invoice", {"custom_pancake_id": v3}, {"vgb_huy": 1, "vgb_ma_pancake_huy": v3, "custom_pancake_id": None}, update_modified=False)
			la("tờ người đã huỷ: không dựng lại", tim(), [])
			# Đổi ngày hoá đơn rồi mới huỷ, quét hai lượt: ngày giao nằm ở ô ngày bán gốc, vẫn không dựng lại.
			ba, bon = (str(frappe.utils.add_days(nay, -x)) for x in (3, 4))
			frappe.db.set_value("Sales Invoice", {"vgb_ma_pancake_huy": v3}, {"posting_date": ba, TRUONG: qua}, update_modified=False)
			la("đổi ngày hoá đơn rồi huỷ: không dựng lại", [tim(), tim()], [[], []])
			frappe.db.set_value(C.DT, v3, "giao_luc", bon + " 09:00:00", update_modified=False)
			with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
					patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
				for o, n in bh._don_giao_tre(nay, [v3]):
					la("dời hẳn sang ngày giao khác: lập mới", bh._upsert_hoa_don(o, n, ct, khach)[0], "tao_moi")
			la("một tờ nháp đúng ngày mới, quét nữa thì thôi", ([(x.docstatus, str(x.posting_date)) for x in frappe.get_all("Sales Invoice",
				filters={"custom_pancake_id": v3}, fields=["docstatus", "posting_date"])], tim()), ([(0, bon)], []))
			la("vẫn không bút toán nào", frappe.db.count("GL Entry"), but)
