"""v1135 bench: hộp Tết miễn phí giao từ 5 hộp, thẻ vị có hình (anh Việt 28/12/2026).

Đi đúng cửa tạo đơn của khách (don_hang.tao_don), nơi nhận đơn thay bằng bản giả; bản vá v1135 chạy thật execute().
Dữ liệu GIẢ, cách ly (H8 loại 15): món, mùa, thẻ Bánh của ca; mùa và thẻ thật được chứng minh giữ nguyên."""
import json
from contextlib import ExitStack
from unittest.mock import patch

import frappe

from vagabond import banh_web as bw
from vagabond import don_hang, don_web, mien_phi_km, mua_vu_web
from vagabond import mua_vu as mv
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_don_web_367 import _Tra
from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon
from vagabond.patches import v1135_hop_tet_sau_vi_phi_giao as V

TEN = "Mua Kiem Thu Phi 1135"


def _gui(nonce, mon, mua, km=3.0):
	"""Một đơn giao tận nơi qua tao_don. Trả (kết quả, thân đơn gửi đi)."""
	vet = []
	don = {"ho_ten": "Kiểm Thử Một Một Ba Năm", "dien_thoai": "0900001135", "tu_lay": False, "dia_chi": "9 Đường Thử, Phường Sài Gòn",
		"ngay_nhan": str(frappe.utils.add_days(frappe.utils.nowdate(), 10)) + "T13:00:00", "nonce": ("KiemThat1135" + nonce).ljust(24, "x"),
		"items": [{"variation_id": m, "quantity": n} for m, n in mon], "dong_y": True, "thanh_toan": "bank"}
	c = frappe.get_cached_doc("Vagabond Settings")
	cu = c.pancake_shop_id
	c.pancake_shop_id = cu or "67355"
	try:
		with ExitStack() as st:
			for p in (patch.object(don_hang, "phi_giao", lambda **k: {"ok": 1, "total_fee": 42000, "km_thang": km}),
					patch.object(don_hang, "_uuid_tu_ma", lambda c, k, ma: "00000000-0000-0000-0000-000000001135"),
					patch.object(don_hang, "key", lambda c, f: "khoa-thu"),
					patch.object(don_hang.requests, "post", lambda url, **k: (vet.append(k.get("json")), _Tra(200, {"success": True, "data": {"id": "91135" + nonce}}))[1]),
					patch.object(don_web, "nguong_mien_phi", lambda: 1000000), patch.object(mien_phi_km, "doc", lambda: 7),
					patch.object(mua_vu_web, "doc_mua_web", lambda *a, **k: {"doc": mua, "ma_mua": set(), "loai_theo_ma": {}} if mua else None)):
				st.enter_context(p)
			r = don_hang.tao_don(json.dumps(don))
	finally:
		c.pancake_shop_id = cu
	if r.get("ma_yeu_cau"):
		_DA_TAO.append((don_web.DOCTYPE, r["ma_yeu_cau"]))
	return r, (vet or [{}])[0]


@ca("v1135 bench: tạo đơn web thật, 4 hộp thu phí giao, 5 hộp miễn, ngoài 7 km thu, đơn lẫn đủ một trong hai mức; ghi chú cho Sales nói đúng lý do")
def _():
	hop = _mon("BAWC-KIEM-1135-H", "Hộp Thử 1135", 820000)
	banh = _mon("BAWC-KIEM-1135-B", "Bánh Thử 1135", 500000)
	mua = frappe._dict(mp_ma_hang=hop, mp_tu_so=5, mp_ten="Hộp Thử 1135")
	for nonce, mon, m, km, phi in (("a", [(hop, 4)], mua, 3, 42000), ("b", [(hop, 5)], mua, 3, 0), ("c", [(hop, 5)], mua, 7.5, 42000),
			("d", [(hop, 4), (banh, 1)], mua, 3, 42000), ("e", [(hop, 1), (banh, 2)], mua, 3, 0), ("f", [(hop, 2)], None, 3, 0)):
		r, gui = _gui(nonce, mon, m, km)
		la("đơn %s nhận được: %s" % (nonce, str(r)[:160]), r.get("ok"), 1)
		la("đơn %s phí khách trả" % nonce, int(gui.get("shipping_fee") or 0), phi)
		la("đơn %s cờ miễn phí" % nonce, bool(gui.get("is_free_shipping")), phi == 0)
		la("đơn %s ghi chú theo số hộp" % nonce, "từ 5 Hộp Thử 1135" in (gui.get("note") or ""), nonce == "b")


def _that(ma):
	return [str(x) for x in frappe.db.sql("select count(*), max(modified) from `tabVagabond Mua Vu` where name != %s", (TEN,))[0]] + [
		str(x) for x in frappe.db.sql("select count(*), sum(length(coalesce(vi_hinh, ''))) from `tabVagabond Banh Web` where ma_hang not like %s", ("%" + ma + "%",))[0]]


@ca("v1135 bench: bản vá điền thẻ vị và mức 5 hộp đúng một lần, ô người đã sửa thì giữ, mùa đã đóng không chạm; khai thiếu ô thì báo")
def _():
	ma = _mon("BASS-KIEM-1135-V", "Hộp Thử 1135 V", 820000)
	that = _that(ma)
	doc = frappe.get_doc({"doctype": mv.DT, "ten_mua": TEN, "tinh_trang": "Da dong", "tu_ngay": "2036-01-01", "den_ngay": "2036-01-31",
		"dong": [{"ma_hang": ma, "ten_banh": "Hộp Thử 1135 V", "sx_dau_mua": 50, "nhom_web": "Hộp Thử 1135 V"}]}).insert(ignore_permissions=True)
	the = frappe.get_doc({"doctype": bw.DT, "khoa": "hop-thu-1135-v", "ten": "Hộp Thử 1135 V", "trang_thai": bw.DANG_HIEN, "ma_hang": ma,
		"anh": '[{"url": "/files/kiem-1135.jpg", "bam": ""}]', "mua_vu": 1}).insert(ignore_permissions=True)
	_DA_TAO.append((the.doctype, the.name))
	o = lambda: tuple(str(x or "") for x in frappe.db.get_value(mv.DT, TEN, ["mp_ma_hang", "mp_tu_so", "mp_ten"]))  # noqa: E731
	with patch.object(V, "MA", ma), patch.object(V, "PHI", dict(V.PHI, mp_ma_hang=ma)):
		V.execute()
		la("mùa đã đóng không chạm", o()[0], "")
		frappe.db.set_value(mv.DT, TEN, "tinh_trang", "Dang ban", update_modified=False)
		V.execute()
		la("khai mức", o(), (ma, "5", "Hộp Tết Eau de Mùi"))
		la("sáu thẻ vị", len(bw.doc_vi(frappe.db.get_value(bw.DT, the.name, "vi_hinh"))), 6)
		frappe.db.set_value(mv.DT, TEN, "mp_tu_so", 7, update_modified=False)
		frappe.db.set_value(bw.DT, the.name, "vi_hinh", "[]", update_modified=False)
		V.execute()
		la("chạy lại giữ ô người đã sửa", (o()[1], frappe.db.get_value(bw.DT, the.name, "vi_hinh")), ("7", "[]"))
	doc.reload()
	doc.mp_tu_so = 0
	loi = ""
	try:
		doc.save(ignore_permissions=True)
	except frappe.ValidationError as e:
		loi = str(e)
	dung("khai thiếu thì báo: " + loi[:60], "Miễn phí giao theo số hộp" in loi)
	la("mùa và thẻ thật giữ nguyên", _that(ma), that)
