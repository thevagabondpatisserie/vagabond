"""v965 Bỏ hẳn Pancake, mọi đơn vào sổ đơn ERP (anh Việt 22/12/2026), tầng khung.

Phép thuần (so_don_erp_thuan, don_erp_thuan), cửa đơn rẽ đúng nơi (cua_don.qua), và chốt không
còn chỗ nào gọi thẳng API đơn của Pancake. Ghi thật ở kiem_that/thu_so_don_erp_965. Dữ liệu giả."""

import contextlib
import datetime
import glob
import os
import re
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

frappe = gia_lap()

from vagabond import don_erp_thuan as F  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SP = {"A": {"ten": "Bánh A", "gia": 100000, "anh": "/a.jpg"}, "B": {"ten": "Bánh B", "gia": 50000, "anh": ""}}
CH = [{"ma": "TCV", "ten": "Tiệm Giả 1", "ten_ngan": "9TCV", "ngan": "9TCV", "nhan": "Pickup tại 9TCV", "dia_chi": "9 Đường Giả, Phường Mẫu"},
	{"ma": "KH2", "ten": "Tiệm Giả 2", "ten_ngan": "", "ngan": "", "nhan": "", "dia_chi": "2 Đường Bịa"}]
THE = {74: "Xuất hoá đơn", 33: "Gọi trước khi giao"}
GIO = datetime.datetime(2027, 1, 3, 13)


def _don(**k):
	than = {"bill_full_name": "Khách Giả", "bill_phone_number": "0900000001", "items": [{"variation_id": "A", "quantity": 2}, {"variation_id": "B", "quantity": 1}],
		"shipping_address": {"full_name": "Khách Giả", "phone_number": "0900000001", "address": "1 Đường Bịa, Phường Mẫu, TP Giả"}, "shipping_fee": 30000}
	than.update(k)
	return S.ap_than({}, than, SP, THE, GIO)


@ca("v965 công tắc: tắt thì không, bật mà chưa tới ngày thì chưa, đúng ngày 1/1/2027 thì chạy, không ghi ngày thì chạy ngay")
def _cong_tac():
	la("bảng", [bool(S.dang_bat(*x)) for x in ((0, "2027-01-01", "2027-01-05"), (1, "2027-01-01", "2026-12-31"), (1, "2027-01-01", "2027-01-01"),
		("1", "", "2026-12-30"), (None, None, "2027-02-01"))], [False, False, True, True, False])


@ca("v965 giá đọc ở ERP, bên gửi không quyết giá; giảm từng món, giảm cả đơn, phí giao cộng đúng; còn thu không âm")
def _tien():
	o = _don(items=[{"variation_id": "A", "quantity": 2, "discount_each_product": 10, "is_discount_percent": True, "retail_price": 1}, {"variation_id": "B", "quantity": 1}],
		total_discount=5000, cash=100000)
	la("tổng", (o["total_price"], o["total_price_after_sub_discount"], o["prepaid"], o["con_thu"]), (250000, 250000 - 20000 - 5000 + 30000, 100000, 155000))
	la("trả dư", _don(transfer_money=999999)["con_thu"], 0)
	la("đã trả từ web và tiền về ngân hàng không cộng hai lần", _don(prepaid=280000, bank_payments={"GD1": 280000})["prepaid"], 280000)
	nem("món lạ", lambda: _don(items=[{"variation_id": "Z", "quantity": 1}]), S.LoiDon)
	nem("số lượng 0", lambda: _don(items=[{"variation_id": "A", "quantity": 0}]), S.LoiDon)
	nem("đơn không món", lambda: _don(items=[]), S.LoiDon)


@ca("v965 sửa đơn: ô không gửi thì giữ; món đã có trong đơn giữ giá lúc lên dù bảng giá đổi hay món ngừng bán; món mới lấy giá mới")
def _sua():
	o = _don()
	p = S.ap_than(o, {"items": [{"variation_id": "A", "quantity": 3}, {"variation_id": "C", "quantity": 1}]}, {"C": {"ten": "C", "gia": 7000}, "A": {"ten": "A mới", "gia": 999999}}, THE)
	la("giá", [(x["variation_id"], x["variation_info"]["retail_price"], x["quantity"]) for x in p["items"]], [("A", 100000, 3), ("C", 7000, 1)])
	la("tên khách giữ", p["bill_full_name"], "Khách Giả")
	la("bản cũ không bị sửa", [x["quantity"] for x in o["items"]], [2, 1])
	la("ngừng bán vẫn sửa số được", S.ap_than(o, {"items": [{"variation_id": "B", "quantity": 4}]}, {}, THE)["total_price"], 200000)


@ca("v965 thẻ khung giờ: có sẵn từ mốc giao, đổi giờ thì bỏ thẻ cũ, không đẻ hai thẻ giờ")
def _the():
	o = _don(tags=[74])
	la("có", [x["name"] for x in o["tags"]], ["Xuất hoá đơn", "13h - 15h"])
	la("đổi giờ", [x["name"] for x in S.ap_than(o, {"estimate_delivery_date": "x"}, {}, THE, GIO.replace(hour=9))["tags"]], ["Xuất hoá đơn", "9h - 11h"])
	la("gửi thẻ giờ riêng thì theo thẻ", [x["name"] for x in _don(tags=[{"id": 85, "name": "9h - 11h"}])["tags"]], ["9h - 11h"])


@ca("v965 tiền chuyển khoản: chạy lại không cộng hai lần, dòng mới thì cộng thêm; nội dung hai mã đơn thì bỏ qua")
def _ngan_hang():
	o = _don()
	than = S.ghi_ngan_hang(o, [{"name": "GD1", "tien": 200000, "luc": "2027-01-02"}])
	o = S.ap_than(o, than, {}, THE)
	la("còn thu", (o["prepaid"], o["con_thu"]), (200000, 80000))
	la("chạy lại", S.ghi_ngan_hang(o, [{"name": "GD1", "tien": 200000}]), None)
	o = S.ap_than(o, S.ghi_ngan_hang(o, [{"name": "GD1", "tien": 200000}, {"name": "GD2", "tien": 80000}]), {}, THE)
	la("đủ", (o["prepaid"], o["con_thu"], len(o["payment_purchase_histories"])), (280000, 0, 2))
	la("hai mã", [S.nhieu_ma(x) for x in ("VGB2701E0001", "CK VGB2701E0001 vgb2701e0002", "VGB2701E0001 VGB2701E0001", None)], [False, True, False, False])


@ca("v965 tách đường API: danh sách, một đơn; mã QR, sản phẩm, nơi khác không phải đơn")
def _duong():
	g = "https://pos.gia/api/v1"
	la("bảng", [S.tach_duong(g + x, g) for x in ("/shops/1/orders", "/shops/1/orders/55", "/shops/1/orders/VGB2701E0001", "/shops/1/orders/payment_qr", "/shops/1/products")]
		+ [S.tach_duong("https://noi.khac/shops/1/orders", g)], [("ds", ""), ("don", "55"), ("don", "VGB2701E0001"), ("", ""), ("", ""), ("", "")])


class _Mang:
	def __init__(self):
		self.goi = []

	def _tra(self, *a):
		self.goi.append(a)
		return types.SimpleNamespace(status_code=200, json=lambda: {"data": [{"id": "55"}]})

	def get(self, url, params=None, **k):
		return self._tra("get", url.rsplit("/", 1)[1])

	def post(self, url, params=None, json=None, **k):
		return self._tra("post", url.rsplit("/", 1)[1])

	def put(self, url, params=None, json=None, **k):
		return self._tra("put", url.rsplit("/", 1)[1])


@ca("v965 cửa đơn: tắt và chưa có đơn ERP thì đúng thư viện cũ; bật thì tạo không ra mạng; đọc gộp đơn cũ; mã nào về nơi nấy; tắt lại vẫn đọc được đơn ERP")
def _cua():
	from vagabond import cua_don as C
	from vagabond.lib import PANCAKE

	ds, mot = PANCAKE + "/shops/1/orders", PANCAKE + "/shops/1/orders/"
	E = "VGB2701E0001"

	def chay(bat, co, doc_cu=True):
		m = _Mang()
		with um.patch.object(C, "bat", lambda: bat), um.patch.object(C, "_co_don", lambda: co), um.patch.object(C, "doc_pancake", lambda: doc_cu), \
				um.patch.object(C, "tim", lambda p: [{"id": E}]), um.patch.object(C, "tao", lambda b: {"id": E}), \
				um.patch.object(C, "sua", lambda a, b: {"id": a}), um.patch.object(C, "doc", lambda a: {"id": a} if a == E else None):
			q = C.qua(m)
			if q is m:
				return "nguyên"
			return ([x["id"] for x in q.get(ds, params={"page_number": 1}).json()["data"]], [x["id"] for x in q.get(ds, params={"page_number": 2}).json()["data"]],
				q.post(ds, json={}).json()["data"][0]["id"] if not bat else q.post(ds, json={}).json()["data"]["id"],
				q.get(mot + E).json()["data"]["id"], q.get(mot + "VGB2701E0009").status_code, q.put(mot + E, json={}).json()["data"]["id"],
				[g for g in m.goi if g != ("get", "orders")] + [q.get(mot + "55").json()["data"][0]["id"]])
	la("tắt, chưa có đơn", chay(False, False), "nguyên")
	la("bật", chay(True, True), ([E, "55"], ["55"], E, E, 404, E, ["55"]))
	la("bật, thôi đọc đơn cũ", chay(True, True, False)[:2], ([E], []))
	la("tắt lại", chay(False, True), ([E, "55"], ["55"], "55", E, 404, E, [("post", "orders"), "55"]))


@ca("v965 lỗi đơn trả như Pancake trả 422 kèm câu báo, không ném lạ; câu báo đổi đúng nơi giữ đơn")
def _loi():
	from vagabond import cua_don as C

	def hong():
		raise S.LoiDon("Đơn chưa có món nào.")
	r = C._tra(hong)
	la("422", (r.status_code, r.ok, r.json()["message"]), (422, False, "Đơn chưa có món nào."))
	la("câu", S.doi_chu("Đơn đã huỷ trên Pancake POS, gửi sang Pancake"), "Đơn đã huỷ trong ERP, gửi sang ERP")


@ca("v965 chốt một cửa: không mô đun nào gọi thẳng requests tới API đơn của Pancake, trừ cửa đơn")
def _mot_cua():
	sai = []
	for tep in sorted(glob.glob(os.path.join(GOC, "**", "*.py"), recursive=True)):
		if os.sep + "khung" + os.sep in tep or tep.endswith("cua_don.py"):
			continue
		s = open(tep, encoding="utf-8").read()
		for m in re.finditer(r"\brequests\s*\.\s*(?:get|post|put)\(\s*[^,\n]*", s):
			if re.search(r"/orders(?!/payment_qr)", m.group(0)) and "SEPAY" not in m.group(0):
				sai.append("%s: %s" % (os.path.relpath(tep, GOC), m.group(0)))
	la("không còn", sai, [])


def _p(**k):
	return dict({"ten": "Khách Giả", "sdt": "0900 000 001", "nhan_rieng": 0, "tu_lay": 0, "cua_hang": "TCV", "dia_chi": "1 Đường Bịa, Phường Mẫu", "ngay": "2027-01-03",
		"khung_gio": "13h - 15h", "mon": [{"ma": "A", "sl": 2}], "phi_giao": 30000, "giam": 0, "loi_chuc": "Chúc vui", "ghi_chu": "Ít ngọt", "the": [33], "hd": 0}, **k)


@ca("v965 màn Lên đơn: thiếu ô nào báo ô đó; ngày đã qua chặn đơn mới nhưng không chặn sửa đơn giữ nguyên ngày cũ; mã số thuế sai thì báo")
def _loi_o():
	la("đủ", F.loi_o(_p(), CH, "2027-01-03"), [])
	la("từng ô", [len(F.loi_o(_p(**k), CH, "2027-01-03")) for k in ({"ten": " "}, {"sdt": "123"}, {"dia_chi": "x"}, {"khung_gio": ""}, {"ngay": "hôm nay"}, {"mon": []},
		{"mon": [{"ma": "A", "sl": 1.5}]}, {"phi_giao": -1}, {"tu_lay": 1, "cua_hang": "LA"}, {"hd": 1, "mst": "12"}, {"hd": 1, "mst": "0100000000-001"})], [1] * 10 + [0])
	la("ngày qua", (len(F.loi_o(_p(), CH, "2027-01-04")), F.loi_o(_p(), CH, "2027-01-04", "2027-01-03")), (1, []))
	la("tự lấy không cần địa chỉ", F.loi_o(_p(tu_lay=1, dia_chi=""), CH, "2027-01-03"), [])


@ca("v965 màn Lên đơn ra đơn rồi mở lại: mọi ô như lúc điền; ghi chú không nhân đôi dòng cửa hàng; giờ giao đúng giờ Việt Nam")
def _vong():
	p = _p(nhan_rieng=1, ten_nhan="Người Nhận", sdt_nhan="0900000002", giam=10000)
	than = F.than_don(p, {}, CH)
	la("mốc UTC", than["estimate_delivery_date"], "2027-01-03T06:00:00")
	o = S.ap_than({}, than, SP, THE, GIO)
	m = F.ra_man(o, GIO, CH)
	la("như lúc điền", {k: m[k] for k in p if k not in ("mon", "sdt")}, {k: v for k, v in p.items() if k not in ("mon", "sdt")})
	la("số điện thoại", m["sdt"], "0900000001")
	o2 = S.ap_than(o, F.than_don(dict(m, cua_hang="KH2"), o, CH), SP, THE, GIO)
	la("đổi cửa hàng, một dòng", (o2["note"], F.ra_man(o2, GIO, CH)["cua_hang"]), ("Cửa hàng làm và giao: Tiệm Giả 2\nÍt ngọt", "KH2"))
	tl = S.ap_than(o, F.than_don(dict(m, tu_lay=1), o, CH), SP, THE, GIO)
	la("đổi sang tự lấy: địa chỉ tiệm, bỏ phí giao", (tl["shipping_address"]["address"], tl["shipping_fee"], tl["received_at_shop"], F.ra_man(tl, GIO, CH)["dia_chi"]), (CH[0]["dia_chi"], 0, True, ""))
	web = dict(tl, note="")
	la("đơn web tự lấy không có dòng cửa hàng: đọc theo địa chỉ", F.ra_man(web, GIO, CH)["cua_hang"], "TCV")


@ca("v965 sửa đơn: món không đổi thì không gửi dòng món; dòng đổi số giữ giảm giá, quà của nó; thẻ lạ của đơn giữ, thẻ giờ thay")
def _sua_man():
	o = _don(items=[{"variation_id": "A", "quantity": 2, "discount_each_product": 10000}, {"variation_id": "B", "quantity": 1, "is_bonus_product": True}], tags=[{"id": 68, "name": "Bánh tặng"}, 33])
	m = F.ra_man(o, GIO, CH)
	dung("không gửi món", "items" not in F.than_don(m, o, CH))
	m["mon"][0]["sl"], m["khung_gio"] = 5, "15h - 17h"
	than = F.than_don(m, o, CH)
	la("giữ giảm, quà", [(x["quantity"], x["discount_each_product"], x["is_bonus_product"]) for x in than["items"]], [(5, 10000, False), (1, 0, True)])
	la("thẻ", [x["name"] for x in S.ap_than(o, than, {}, THE, GIO.replace(hour=15))["tags"]], ["Bánh tặng", "15h - 17h", "Gọi trước khi giao"])
	m["mon"][1]["sl"] = 0
	la("số 0 là bỏ món", [x["variation_id"] for x in F.than_don(m, o, CH)["items"]], ["A"])


@ca("v965 khoá sửa: đang giao, đã giao, đã huỷ, hoá đơn đã ghi sổ thì không sửa, không huỷ; xác nhận chỉ từ Mới; huỷ phải có lý do")
def _khoa():
	la("khoá", [bool(F.ly_do_khoa(*x)) for x in ((0,), (1, "Cần phân công"), (1, "Đang giao"), (2,), (3,), (6,), (1, "", 1))], [False, False, True, True, True, True, True])
	la("đổi", [bool(F.loi_doi_tt(*x)) for x in ((0, 1, "", ""), (1, 1, "", ""), (1, 6, "Khách đổi ý", ""), (1, 6, " abc ", ""), (0, 3, "", ""), (0, 6, "Khách đổi ý", "Đơn đã huỷ."))],
		[False, True, False, True, True, True])


@ca("v965 lưu vết sửa đơn: nói đúng ô đổi, số món trước và sau; không đổi thì rỗng")
def _vet():
	a = F.ra_man(_don(), GIO, CH)
	b = dict(a, ngay="2027-01-05", mon=[dict(a["mon"][0], sl=1)], phi_giao=0)
	la("không đổi", F.thay_doi(a, dict(a)), [])
	la("đổi", F.thay_doi(a, b), ["Ngày nhận: 2027-01-03 thành 2027-01-05", "Phí giao: 30.000 đ thành 0 đ", "Bánh A: 2 thành 1", "Bánh B: 1 thành 0"])


@ca("v965 lên đơn từ màn: công tắc tắt thì không lập được; người không phải Sales bị chặn; đơn vừa đổi ở máy khác thì không ghi đè")
def _may_chu():
	from vagabond import don_erp as E

	class Dung(Exception):
		pass

	def nem_ra(cau, *a, **k):
		raise Dung(cau)
	with um.patch.object(E.frappe, "throw", nem_ra, create=True):
		with um.patch.object(E, "_duoc_ghi", lambda: False):
			nem("không quyền", lambda: E.luu(None, "{}"), Dung)
		with um.patch.object(E, "_duoc_ghi", lambda: True), um.patch.object(E.cua_don, "bat", lambda: False):
			nem("chưa bật", lambda: E.luu(None, "{}", khoa_gui="x" * 20), Dung)
		r, o = types.SimpleNamespace(name="VGB2701E0001", modified="2027-01-02 10:00:01", giao_luc=GIO), dict(_don(), id="VGB2701E0001")
		ghi = []
		with um.patch.object(E, "_duoc_ghi", lambda: True), um.patch.object(E, "_doc", lambda ma, khoa=False: (r, o)), um.patch.object(E, "_ly_do_khoa", lambda o: ""), \
				um.patch.object(E, "get_datetime", lambda v: v), um.patch.object(E.cua_don, "sua", lambda *a, **k: ghi.append(a)):
			nem("bản cũ", lambda: E.luu("VGB2701E0001", "{}", phien_ban="2027-01-02 10:00:00"), Dung)
			nem("trả quá tổng", lambda: E.ghi_da_tra("VGB2701E0001", "tien_mat", 999999999), Dung)
		la("không ghi gì", ghi, [])


@ca("v965 cửa hàng đã đóng: đơn mới không chọn được, đơn đang nằm ở đó mở ra vẫn thấy đúng cửa hàng")
def _cua_hang_dong():
	from vagabond import diem_ban
	from vagabond import don_erp as E
	from vagabond import so_don

	dang_mo = lambda chi_bat=False: [c for c in CH if c["ma"] == "TCV" or not chi_bat]  # noqa: E731
	with um.patch.object(so_don, "_kiem_quyen", lambda: None), um.patch.object(diem_ban, "ds", dang_mo), um.patch.object(E, "_ds_ch", lambda: CH), \
			um.patch.object(E, "_duoc_ghi", lambda: True), um.patch.object(E.cua_don, "bat", lambda: True), um.patch.object(E, "nowdate", lambda: "2027-01-02"), \
			um.patch.object(E, "_xem", lambda ma: {"p": {"cua_hang": "KH2"}}):
		la("đơn mới", [c["ma"] for c in E.mo()["cua_hang"]], ["TCV"])
		la("đơn cũ ở cửa hàng đã đóng", [c["ma"] for c in E.mo("VGB2701E0001")["cua_hang"]], ["TCV", "KH2"])


@ca("v965 dựng đơn ở máy chủ: thẻ khung giờ và thẻ yêu cầu cùng đọc được tên, mốc giao lưu một dạng UTC, sửa không gửi ngày thì giữ mốc cũ")
def _dung_may_chu():
	from vagabond import cua_don as C

	than = {"bill_full_name": "Khách Giả", "estimate_delivery_date": "2027-01-03T06:00:00Z", "items": [{"variation_id": "A", "quantity": 1}], "tags": [33]}
	# don_hang nạp requests, máy CI tay không không có: chỉ khi đó mới thay bằng bản giả, rồi trả sys.modules về cũ.
	try:
		import requests  # noqa: F401
		mang = contextlib.nullcontext()
	except ImportError:
		mang = um.patch.dict(sys.modules, {"requests": um.MagicMock()})
	with mang, um.patch.object(C, "_san_pham", lambda items: SP):
		o, giao = C._dung({}, C._than(dict(than, api_key="bí mật")))
		la("mốc giao", (giao, o["estimate_delivery_date"]), (GIO, S.utc_iso(GIO)))
		la("tên thẻ", sorted(x["name"] for x in o["tags"]), sorted([C._ten_the()[33], "13h - 15h"]))
		dung("không giữ ô lạ", "api_key" not in o)
		o2, giao2 = C._dung(o, {"shipping_fee": 5000}, giao)
		la("sửa phí", (giao2, o2["estimate_delivery_date"], o2["total_price_after_sub_discount"]), (GIO, S.utc_iso(GIO), 105000))
