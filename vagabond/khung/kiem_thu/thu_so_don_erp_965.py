"""v965 Bỏ hẳn Pancake, mọi đơn vào sổ đơn ERP (anh Việt 22/12/2026), tầng khung.

Phép thuần (so_don_erp_thuan, don_erp_thuan), cửa đơn rẽ đúng nơi (cua_don.qua), và chốt không
còn chỗ nào gọi thẳng API đơn của Pancake. Ghi thật ở kiem_that/thu_so_don_erp_965. Dữ liệu giả."""

import datetime
import glob
import os
import json
import re
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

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


@ca("v965 chuyển khoản ghi tay trước, sao kê báo về sau: cùng một khoản thì không cộng hai lần; tổng Sales ghi gồm cả phần sao kê")
def _ck_ghi_tay():
	def ve(o, *gd):
		than = S.ghi_ngan_hang(o, [{"name": n, "tien": v} for n, v in gd])
		return S.ap_than(o, than, {}, THE) if than else o

	def tay(o, so, cach="chuyen_khoan"):
		than, loi = F.ghi_tra(o, cach, so)
		return loi or S.ap_than(o, than, {}, THE)
	tien = lambda o: (o["prepaid"], o.get("transfer_money") or 0, S.tu_ngan_hang(o))  # noqa: E731
	o = ve(tay(_don(), 200000), ("GD1", 200000))
	la("ghi tay rồi sao kê về", tien(o), (200000, 0, 200000))
	la("quét lại", S.ghi_ngan_hang(o, [{"name": "GD1", "tien": 200000}]), None)
	o = ve(tay(_don(), 200000), ("GD1", 120000))
	la("về một phần", tien(o), (200000, 80000, 120000))
	la("về nốt", tien(ve(o, ("GD1", 120000), ("GD2", 80000))), (200000, 0, 200000))
	la("về nhiều hơn số ghi", tien(ve(tay(_don(), 100000), ("GD1", 250000))), (250000, 0, 250000))
	o = ve(_don(), ("GD1", 150000))
	la("sao kê về trước, ghi đúng số đó", tien(tay(o, 150000)), (150000, 0, 150000))
	la("khách chuyển thêm không ghi mã đơn", tien(tay(o, 250000)), (250000, 100000, 150000))
	la("dòng sao kê đã tính rồi không trừ lần nữa", tien(ve(tay(o, 250000), ("GD1", 150000), ("GD3", 30000))), (250000, 70000, 180000))
	dung("nhỏ hơn sao kê thì báo", "150.000" in tay(o, 100000))
	dung("quá tổng thì báo", "không vượt" in tay(o, 280001))
	la("cách khác vẫn cộng", tien(tay(o, 130000, "tien_mat")), (280000, 0, 150000))
	du = dict(tay(tay(_don(), 140000, "tien_mat"), 140000, "the"), total_price_after_sub_discount=100000)
	la("ghi dư thì giảm được từng cách", F.ghi_tra(du, "tien_mat", 0), ({"cash": 0}, ""))
	dung("ghi dư thì không tăng được", "không vượt" in F.ghi_tra(du, "tien_mat", 140001)[1])
	la("số hiện ở ô Chuyển khoản", (F.da_tra_cach(tay(o, 250000), "chuyen_khoan"), F.da_tra_cach(o, "tien_mat")), (250000, 0))


@ca("v965 bảng xem đơn mang theo số đơn đặt trước, tình trạng yêu cầu sản xuất như ở danh sách, cả đơn đã huỷ")
def _erp_o_man():
	from vagabond import don_erp as E
	from vagabond import so_don

	nhan = []

	def gan(rows):
		nhan.append((rows[0]["pancake_id"], rows[0]["tt"]))
		rows[0].update({"so": "SO-GIA", "ycsx": "doi", "ycsx_phieu": ["MR-GIA"], "erp_loi": ""})
	with um.patch.object(so_don, "_gan_erp", gan):
		ra = [E._erp({"id": "VGB2701E0001", "status": s}) for s in (1, 3, 6, 7)]
	la("trạng thái", nhan, [("VGB2701E0001", x) for x in ("cho_giao", "da_giao", "da_huy", "da_huy")])
	la("đủ ô", ra[2], {"tt": "da_huy", "so": "SO-GIA", "erp_loi": "", "ycsx": "doi", "ycsx_phieu": ["MR-GIA"]})
	with um.patch.object(so_don, "_gan_erp", lambda rows: 0):
		la("chưa có phiếu", E._erp({"id": "VGB2701E0001", "status": 0}), {"tt": "cho_giao", "so": "", "erp_loi": "", "ycsx": "", "ycsx_phieu": []})


@ca("v975 màn chạy thật: thẻ Tạo đơn mở ngoài chat (nháp, khách cũ, mã QR), sửa đơn web, đơn khoá; bảng xem đơn (Đã báo bếp, ghi đã trả, chốt, huỷ)")
def _man_don():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "don_erp_965.js")], capture_output=True, timeout=60)
	kq = json.loads((r.stdout.decode().strip().splitlines() or ["{}"])[-1])
	la("bộ hành vi", (kq.get("so"), kq.get("loi"), r.returncode), (17, [], 0))


@ca("v975 thẻ Tạo đơn: ngày giờ đã qua thì chặn; nhắc đơn trùng, giao gấp dưới 3 giờ, thiếu bánh hôm nay; đơn ngày khác không nhắc gấp hay thiếu bánh")
def _nhac_the():
	from vagabond import hop_thu_thuan as T

	luc = datetime.datetime(2027, 1, 3, 11, 0)
	p = lambda ngay="2027-01-03", kg="15h - 17h", mon=(): {"ngay": ngay, "khung_gio": kg, "sdt": "0900000001", "phi_giao": 30000, "mon": list(mon)}  # noqa: E731
	la("đã qua", [[o for o, _c in T.moc_da_qua(x, luc)] for x in (p("2027-01-02"), p(kg="9h - 11h"), p(kg="10h - 12h"), p("2027-01-04", "9h - 11h"), p(""), p(kg=""))],
		[["ngay"], ["khung_gio"], [], [], [], []])
	la("không có chuyện", T.nhac_don(p(), luc, [], {}), [])
	la("gấp", [len(T.nhac_don(p(kg=k), luc, [], {})) for k in ("13h - 15h", "14h - 16h", "11h - 13h")], [1, 0, 1])
	r = T.nhac_don(p(), luc, [{"ma": "VGB1", "tien": 1250000}, {"ma": "9001", "tien": 0}], {})
	dung("trùng: " + str(r), len(r) == 1 and "VGB1 (1.250.000 đ), 9001." in r[0] and "0900000001" in r[0])
	mon = [{"ma": "A", "ten": "Bánh A", "sl": 1}, {"ma": "A", "ten": "Bánh A", "sl": 2}, {"ma": "B", "ten": "Bánh B", "sl": 1}, {"ma": "C", "ten": "Bánh C", "sl": 9}]
	la("thiếu bánh cộng dòng cùng mã, món ngoài bảng không nhắc", T.nhac_don(p(mon=mon), luc, [], {"A": 2, "B": 1}), ["Bánh A: Kiểm bánh hôm nay còn bán được 2, đơn cần 3."])
	la("số âm hiện 0", "còn bán được 0" in T.nhac_don(p(mon=mon[2:3]), luc, [], {"B": -1})[0], True)
	la("ngày mai không nhắc thiếu bánh", T.nhac_don(p("2027-01-04", "9h - 11h", mon), luc, [], {"A": 0}), [])


@ca("v975 người bán của hoá đơn: Sales chốt đơn trên thẻ đứng trước người bấm máy; đơn không lên từ thẻ, tài khoản máy hay đã xoá thì theo cách cũ")
def _nguoi_ban():
	from vagabond import nguoi_ban as N

	class Hd(dict):
		def is_new(self):
			return True

		def set(self, k, v):
			self[k] = v

	don = {"P1": "sales@mau.vn", "P2": "Administrator", "P3": "da-xoa@mau.vn"}
	db = um.Mock()
	db.get_value = lambda dt, loc, o: don.get(loc.get("don_pancake")) or ("sales2@mau.vn" if loc.get("phieu_dat") == "SO-1" else None)
	db.exists = lambda dt, ma: ma != "da-xoa@mau.vn"

	def ai(nen=True, **o):
		h = Hd(o)
		with um.patch.object(frappe, "db", db, create=True), um.patch.object(N, "_dang_chay_nen", lambda: nen), \
				um.patch.object(frappe, "session", types.SimpleNamespace(user="ketoan@mau.vn"), create=True):
			N.truoc_khi_luu(h)
		return h.get(N.O)
	la("máy dựng", [ai(custom_pancake_id=x) for x in ("P1", "P2", "P3", "P9")], ["sales@mau.vn", None, None, None])
	la("kế toán bấm đồng bộ", ai(False, custom_pancake_id="P1"), "sales@mau.vn")
	la("theo phiếu đặt", ai(items=[{"sales_order": "SO-1"}, {"sales_order": "SO-1"}]), "sales2@mau.vn")
	la("bán tại quầy", ai(False), "ketoan@mau.vn")
	la("đã gán tay thì giữ", ai(custom_pancake_id="P1", vgb_nguoi_ban="quanly@mau.vn"), "quanly@mau.vn")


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
		with um.patch.object(C, "bat", lambda: bat), um.patch.object(C, "co_don", lambda: co), um.patch.object(C, "doc_pancake", lambda: doc_cu), \
				um.patch.object(C, "tim", lambda p: [{"id": E}]), um.patch.object(C, "tao", lambda b: {"id": E}), \
				um.patch.object(C, "sua", lambda a, b, **k: {"id": a}), um.patch.object(C, "doc", lambda a: {"id": a} if a == E else None):
			q = C.qua(m)
			if q is m:
				return "nguyên"
			return ([x["id"] for x in q.get(ds, params={"page_number": 1}).json()["data"]], [x["id"] for x in q.get(ds, params={"page_number": 2}).json()["data"]],
				q.post(ds, json={}).json()["data"][0]["id"] if not bat else q.post(ds, json={}).json()["data"]["id"],
				q.get(mot + E).json()["data"]["id"], q.get(mot + "VGB2701E0009").status_code, q.put(mot + E, json={}).json()["data"]["id"],
				[g for g in m.goi if g != ("get", "orders")] + (lambda r: [r.json()["data"][0]["id"] if r.status_code == 200 else r.status_code])(q.get(mot + "55")))
	la("tắt, chưa có đơn", chay(False, False), "nguyên")
	la("bật", chay(True, True), ([E, "55"], ["55"], E, E, 404, E, ["55"]))
	chep_xong = chay(True, True, False)
	la("bật, thôi đọc đơn cũ", chep_xong[:2], ([E], []))
	la("chép xong: số đơn không có trong sổ là 404, không câu nào ra mạng", chep_xong[-1], [404])
	la("tắt lại", chay(False, True), ([E, "55"], ["55"], "55", E, 404, E, [("post", "orders"), "55"]))


@ca("v965 Pancake hỏng: tìm đúng mã đơn ERP vẫn ra, không hỏi Pancake; Vận đơn vẫn nhận đơn ERP và nói rõ phần thiếu; chưa có đơn ERP thì báo lỗi như cũ")
def _pancake_hong():
	from vagabond import cua_don as C
	from vagabond import van_don as V
	from vagabond.lib import PANCAKE

	ds, goi = PANCAKE + "/shops/1/orders", []

	class Hong:
		def get(self, url, params=None, **k):
			goi.append((params or {}).get("search"))
			return C.TraLoi(503, {"message": "bận"})
	with um.patch.object(C, "tim", lambda p: [{"id": "VGB2701E0001"}]), um.patch.object(C, "doc_pancake", lambda: True):
		q = C._Cua(Hong())
		r = q.get(ds, params={"search": "vgb2701e0001", "page_number": 1})
		la("ra đơn, không hỏi Pancake", (r.status_code, [x["id"] for x in r.json()["data"]], goi), (200, ["VGB2701E0001"], []))
		la("trang hai", q.get(ds, params={"search": "VGB2701E0001", "page_number": 2}).json()["data"], [])
		la("tìm khác, khoảng ngày: danh sách thiếu thì phải báo hỏng", [q.get(ds, params=p).status_code for p in ({"search": "0900000001"}, {"startDateTime": 1})], [503, 503])

	def no(*a):
		raise ValueError("bận KHOA")
	for co, mong in ((True, ["VGB2701E0001"]), (False, "ném")):
		loi, ghi = [], []
		with um.patch.object(V, "_keo_don", no), um.patch.object(C, "co_don", lambda: co), um.patch.object(C, "tim", lambda p: [{"id": "VGB2701E0001"}]), \
				um.patch.object(V.frappe, "log_error", lambda *a, **k: ghi.append(a), create=True), \
				um.patch.object(V.frappe, "get_traceback", lambda: "vết KHOA", create=True):
			try:
				kq = [x["id"] for x in V._keo_don_giao(None, "KHOA", 1, 2, loi)]
			except ValueError:
				kq = "ném"
		la("Vận đơn khi %s đơn ERP" % ("có" if co else "chưa có"), (kq, len(loi), any("KHOA" in str(g) for g in ghi)), (mong, 1 if co else 0, False))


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
	# v1162 anh Việt chọn "Cho ghi khi đang giao": chỉ mở việc ghi tiền, đã giao, đã huỷ, đã ghi sổ vẫn khoá.
	la("khoá ghi tiền", [bool(F.ly_do_khoa_tra(*x)) for x in ((0,), (1, "Đang giao"), (2,), (2, "Đang giao"), (1, "Đã giao"), (2, "Đã giao"), (3,), (4,), (6,), (6, "Đang giao"), (1, "", 1), (2, "Đang giao", 1))],
		[False, False, False, False, True, True, True, True, True, True, True, True])
	la("đổi", [bool(F.loi_doi_tt(*x)) for x in ((0, 1, "", ""), (1, 1, "", ""), (1, 6, "Khách đổi ý", ""), (1, 6, " abc ", ""), (0, 3, "", ""), (0, 6, "Khách đổi ý", "Đơn đã huỷ."))],
		[False, True, False, True, True, True])


@ca("v965 lưu vết sửa đơn: nói đúng ô đổi, số món trước và sau; không đổi thì rỗng")
def _vet():
	a = F.ra_man(_don(), GIO, CH)
	b = dict(a, ngay="2027-01-05", mon=[dict(a["mon"][0], sl=1)], phi_giao=0)
	la("không đổi", F.thay_doi(a, dict(a)), [])
	la("đổi", F.thay_doi(a, b), ["Ngày nhận: 2027-01-03 thành 2027-01-05", "Phí giao: 30.000 đ thành 0 đ", "Bánh A: 2 thành 1", "Bánh B: 1 thành 0"])


class _Dung(Exception):
	pass


def _nem_ra(cau, *a, **k):
	raise _Dung(cau)


@ca("v975 sửa đơn từ thẻ: người không phải Sales bị chặn; đơn vừa đổi ở máy khác, đơn đã khoá thì không ghi đè")
def _may_chu():
	from vagabond import don_erp as E

	with um.patch.object(E.frappe, "throw", _nem_ra, create=True):
		with um.patch.object(E, "_duoc_ghi", lambda: False):
			for ham in (lambda: E.luu_the("VGB2701E0001", "{}", ""), lambda: E.mo_the("VGB2701E0001"), lambda: E.xem_the("VGB2701E0001", "{}"), lambda: E.tong_the("VGB2701E0001", "{}")):
				nem("không quyền", ham, _Dung)
		r, o = types.SimpleNamespace(name="VGB2701E0001", modified="2027-01-02 10:00:01", giao_luc=GIO), dict(_don(), id="VGB2701E0001")
		ghi = []
		with um.patch.object(E, "_duoc_ghi", lambda: True), um.patch.object(E, "_doc", lambda ma, khoa=False: (r, o)), um.patch.object(E, "_ly_do_khoa", lambda o: ""), \
				um.patch.object(E, "get_datetime", lambda v: v), um.patch.object(E.cua_don, "sua", lambda *a, **k: ghi.append(a)):
			nem("bản cũ", lambda: E.luu_the("VGB2701E0001", "{}", "2027-01-02 10:00:00"), _Dung)
			try:
				E.luu_the("VGB2701E0001", "{}", None)
			except _Dung as e:
				dung("không gửi phiên bản cũng là bản cũ", "máy khác" in str(e))
			nem("trả quá tổng", lambda: E.ghi_da_tra("VGB2701E0001", "tien_mat", 999999999), _Dung)
			with um.patch.object(E, "_ly_do_khoa", lambda o: "Đơn đang giao."):
				nem("đã khoá, mở thẻ", lambda: E.mo_the("VGB2701E0001"), _Dung)
				nem("đã khoá, lưu", lambda: E.luu_the("VGB2701E0001", "{}", "2027-01-02 10:00:01"), _Dung)
		la("không ghi gì", ghi, [])


@ca("v975 thẻ Tạo đơn cho đơn web: đủ ô của đơn, không điền Sales hay cách trả; cửa hàng đã đóng chỉ thấy khi đơn đang nằm ở đó")
def _mo_the():
	from vagabond import don_erp as E
	from vagabond import nhap_khach

	r = types.SimpleNamespace(name="VGB2701E0001", modified="2027-01-02 10:00:01", giao_luc=GIO, nguon="Web")
	mo = lambda: {"cua_hang": [{"ma": "TCV", "ten": "9TCV", "ngan": "9TCV", "dia_chi": ""}], "p": {"ten": "Nháp khác"}, "da_len": [1]}  # noqa: E731
	for ghi, mong in (("Cửa hàng làm và giao: Tiệm Giả 2", ["TCV", "KH2"]), ("Cửa hàng làm và giao: Tiệm Giả 1", ["TCV"])):
		o = dict(_don(note=ghi + "\nÍt ngọt"), id=r.name, prepaid=50000)
		with um.patch.object(E, "_duoc_ghi", lambda: True), um.patch.object(E, "_doc", lambda ma, khoa=False: (r, o)), um.patch.object(E, "_ly_do_khoa", lambda o: ""), \
				um.patch.object(E, "get_datetime", lambda v: v), um.patch.object(E, "_ds_ch", lambda: CH), um.patch.object(E.D, "_the_tao_don", lambda ht: mo()), \
				um.patch.object(nhap_khach, "tim_theo_sdt", lambda s: ""):
			k = E.mo_the(r.name)
		la("cửa hàng", [c["ma"] for c in k["cua_hang"]], mong)
		la("ô", (k["p"]["ten"], k["p"]["ghi_chu"], k["p"]["sales"], k["p"]["thanh_toan"], [m["sl"] for m in k["p"]["mon"]], k["da_len"]), ("Khách Giả", "Ít ngọt", "", "", [2, 1], []))
		la("sửa", (k["sua"]["don_goc"], k["sua"]["da_tra"], k["sua"]["tong_cu"], k["ma"]), (1, 50000, 280000, ""))


@ca("v975 sửa đúng MỘT ô bất kỳ còn mở trên thẻ thì phải thấy thay đổi và nội dung gửi đi có ô đó; kể cả ô xuất hoá đơn và tắt xuất hoá đơn")
def _moi_o():
	hd = [{"invoice_detail": {"company_tax_id": "0100000001", "company_name": "Công ty Giả", "company_address": "1 Đường Bịa", "company_email": "a@vidu.test"}}]
	o = _don(note="Cửa hàng làm và giao: Tiệm Giả 1\nDòng một", note_print="Chúc vui", invoice_info_list=hd)
	m = F.ra_man(o, GIO, CH)
	doi = {"ten": "Tên Khác", "sdt": "0900000009", "dia_chi": "2 Đường Bịa, Phường Mẫu", "cua_hang": "KH2", "ngay": "2027-01-09", "khung_gio": "9h - 11h", "loi_chuc": "Lời khác",
		"ghi_chu": "Dòng\nmột", "phi_giao": 1000, "giam": 2000, "mst": "0100000002", "ten_cty": "Công ty Khác", "dia_chi_cty": "9 Đường Bịa", "email_hd": "b@vidu.test", "vat": 0, "tai_quay": 1}
	la("đủ ô của thẻ", sorted(set(F.O_CHUNG) - set(doi)), ["sdt_nhan", "ten_nhan"])

	def thu(**k):
		ve, _loi = F.tu_the(dict(F.ra_the(m), **k), m, {})
		goc = F.than_don(F.tu_the(F.ra_the(m), m, {})[0], o, CH, hd)
		moi = F.than_don(ve, o, CH, [{k2: ve.get(k2) for k2 in ("mst", "ten_cty", "dia_chi_cty", "email_hd")}] if ve["hd"] and any(x in k for x in ("mst", "ten_cty", "dia_chi_cty", "email_hd")) else hd)
		return len(F.thay_doi(m, ve)) > 0, moi != goc
	la("không thấy", [k for k, v in doi.items() if thu(**{k: v}) != (True, True)], [])
	la("người nhận khác", [thu(nguoi_nhan_la_nguoi_dat=0, ten_nhan="Người Khác"), thu(nguoi_nhan_la_nguoi_dat=0, sdt_nhan="0900000008")], [(True, True)] * 2)
	dai = dict(m, ghi_chu="x" * 900 + "a")
	la("ghi chú dài đổi ở cuối", len(F.thay_doi(dai, dict(dai, ghi_chu="x" * 900 + "b"))), 1)
	la("chữ cho Sales đọc", F.thay_doi(m, dict(m, hd=0)), ["Xuất hoá đơn VAT: có thành không"])
	la("đang không lấy hoá đơn thì ô công ty không tính", F.thay_doi(dict(m, hd=0), dict(m, hd=0, ten_cty="X")), [])


@ca("v975 hai dòng cùng món khác mức giảm hay quà tặng: đổi số giữa hai dòng, xoá dòng quà thêm dòng mới đều là thay đổi, câu báo phân biệt dòng nào")
def _hai_dong():
	o = _don(items=[{"variation_id": "A", "quantity": 1, "is_bonus_product": True, "discount_each_product": 100000}, {"variation_id": "A", "quantity": 2}, {"variation_id": "B", "quantity": 1}])
	m = F.ra_man(o, GIO, CH)

	def thu(sl, them=()):
		p = F.ra_the(m)
		p["mon"] = [dict(x, sl=n) for x, n in zip(p["mon"], sl)] + list(them)
		return F.thay_doi(m, F.tu_the(p, m, {"A": "Bánh A", "B": "Bánh B"})[0])
	la("giữ nguyên", thu((1, 2, 1)), [])
	la("dồn sang dòng quà", thu((2, 1, 1)), ["Bánh A (quà tặng): 1 thành 2", "Bánh A: 2 thành 1"])
	la("bỏ dòng quà, thêm dòng thường", thu((0, 2, 1), [{"ma": "A", "sl": 1}]), ["Bánh A (quà tặng): 1 thành 0", "Bánh A (dòng mới): 0 thành 1"])
	o2 = _don(items=[{"variation_id": "A", "quantity": 1, "is_bonus_product": True, "discount_each_product": 100000}, {"variation_id": "A", "quantity": 1}])
	m2 = F.ra_man(o2, GIO, CH)
	p2 = F.ra_the(m2)
	p2["mon"] = [p2["mon"][1], {"ma": "A", "sl": 1}]
	than = F.than_don(F.tu_the(p2, m2, {"A": "Bánh A"})[0], o2, CH)
	la("bỏ quà thêm dòng thường, cùng mã cùng số từng vị trí: vẫn phải gửi món", [(x["is_bonus_product"], x["discount_each_product"]) for x in than.get("items") or []], [(False, 0)] * 2)
	la("món chỉ có một dòng", thu((1, 2, 3)), ["Bánh B: 1 thành 3"])
	la("món mới", thu((1, 2, 0), [{"ma": "B", "sl": 0}]), ["Bánh B: 1 thành 0"])


@ca("v975 ô của đơn qua thẻ rồi về lại không đổi gì; dòng quà, món ngừng bán giữ nguyên; món mới phải còn bán; tự lấy thì không phí giao")
def _doi_o():
	o = _don(note="Cửa hàng làm và giao: Tiệm Giả 1\nDòng một\nDòng hai", note_print="Chúc vui",
		items=[{"variation_id": "A", "quantity": 1, "is_bonus_product": True}, {"variation_id": "A", "quantity": 2, "discount_each_product": 5000}])
	m = F.ra_man(o, GIO, CH)
	p = F.ra_the(m)
	ve, loi = F.tu_the(p, m, {})
	la("đi rồi về", (F.thay_doi(m, ve), loi), ([], []))
	dung("không gửi lại món khi không đổi", "items" not in F.than_don(ve, o, CH))
	p2 = json.loads(json.dumps(p))
	p2["mon"][1]["sl"] = 3
	p2["mon"].append({"ma": "B", "sl": 1})
	p2["mon"].append({"ma": "TAT", "ten": "Bánh Ngừng", "sl": 1})
	m2, loi = F.tu_the(p2, m, {"B": "Bánh B"})
	la("món mới ngừng bán", loi, ["Món Bánh Ngừng không có trong danh mục đang bán."])
	dong = F.than_don(m2, o, CH)["items"]
	la("dòng gửi", [(x["variation_id"], x["quantity"], x["is_bonus_product"], x["discount_each_product"]) for x in dong], [("A", 1, True, 0), ("A", 3, False, 5000), ("B", 1, False, 0)])
	# Đổi mã ở dòng cũ thì không được hưởng giảm giá, quà của dòng đó.
	p3 = dict(p, mon=[dict(p["mon"][0], ma="B")])
	la("đổi mã", [(x["variation_id"], x["is_bonus_product"]) for x in F.than_don(F.tu_the(p3, m, {"B": "Bánh B"})[0], o, CH)["items"]], [("B", False)])
	la("đổi sang món ngừng bán", len(F.tu_the(p3, m, {})[1]), 1)
	la("tự lấy", F.tu_the(dict(p, tai_quay=1, phi_giao=30000), m, {})[0]["phi_giao"], 0)
	# Codex #1347: Sales tự bấm "Người nhận là người đặt" thì dấu nằm trên đơn, vận đơn không đoán theo số trong ô địa chỉ.
	chot = F.tu_the(dict(p, sales_chon=["nguoi_nhan_la_nguoi_dat"]), m, {})[0]
	la("chốt người nhận: có thay đổi để lưu", F.thay_doi(m, chot), ["Chốt người nhận là người đặt"])
	o3 = S.ap_than(o, F.than_don(chot, o, CH), SP, THE, GIO)
	m3 = F.ra_man(o3, GIO, CH)
	la("dấu ở lại đơn, sửa ô khác không mất", (m3["nhan_chac"], F.tu_the(F.ra_the(m3), m3, {})[0]["nhan_chac"], F.thay_doi(m3, F.tu_the(F.ra_the(m3), m3, {})[0])), (1, 1, []))
	la("mở lại thẻ nhớ lựa chọn, đơn chưa chốt thì không", (F.ra_the(m3)["sales_chon"], F.ra_the(m)["sales_chon"]), (["nguoi_nhan_la_nguoi_dat"], []))
	rieng = F.tu_the(dict(F.ra_the(m3), nguoi_nhan_la_nguoi_dat=0, ten_nhan="Ai Đó"), m3, {})[0]
	la("đổi sang người nhận riêng thì bỏ dấu", S.ap_than(o3, F.than_don(rieng, o3, CH), SP, THE, GIO)["shipping_address"]["nhan_chac"], 0)
	la("người nhận là người đặt", F.tu_the(dict(p, nguoi_nhan_la_nguoi_dat=1, ten_nhan="Ai Đó"), m, {})[0]["ten_nhan"], "Khách Giả")


@ca("v975 ô còn thiếu khi sửa: đơn web không có Sales, cách trả nên không đòi; ô đơn gốc thiếu sẵn không chặn; xoá ô đang có thì đòi; đổi giảm giá phải có lý do")
def _thieu():
	cu, x = [("khung_gio", "Chưa chọn khung giờ.")], [("sales", "a"), ("thanh_toan", "b"), ("khung_gio", "c"), ("dia_chi", "Chưa có địa chỉ."), ("ly_do_giam", "Ghi lý do.")]
	la("không đổi giảm", F.thieu_the(x, cu, False), [("dia_chi", "Chưa có địa chỉ.")])
	la("đổi giảm", F.thieu_the(x, cu + [("ly_do_giam", "z")], True), [("dia_chi", "Chưa có địa chỉ."), ("ly_do_giam", "Ghi lý do.")])


@ca("v975 thẻ Tạo đơn không có hội thoại: không bao giờ đọc nhầm hội thoại bất kỳ; công tắc tắt thì không mở, không lưu, không lên đơn; không gửi QR vào chat")
def _ngoai_chat():
	from vagabond import hop_thu_don as D

	doc = []
	with um.patch.object(D.frappe.db, "get_value", lambda *a, **k: doc.append(a) or types.SimpleNamespace(name="HT-NGUOI-KHAC")):
		la("mã rỗng", [dict(D._ht(x, ["name", "khach"])) for x in (None, "")], [{}, {}])
	la("không hỏi cơ sở dữ liệu", doc, [])
	with um.patch.object(D.frappe, "throw", _nem_ra, create=True), um.patch.object(D.hop_thu, "_kiem", lambda *a, **k: None), um.patch.object(D.cua_don, "bat", lambda: False), \
			um.patch.object(D, "_sach", lambda d, *a: ({"mon": [], "sdt": "", "phi_giao": 0, "mien_phi": 0, "giam": 0}, [])):
		nem("mở", lambda: D.mo_tao_don(), _Dung)
		nem("mở với chuỗi rỗng", lambda: D.mo_tao_don(""), _Dung)
		nem("lưu", lambda: D.luu_nhap(None, None, "{}"), _Dung)
		d = types.SimpleNamespace(trang_thai="Đã lên đơn", ma_don="VGB2701E0001", get=lambda k: None)
		with um.patch.object(D.frappe, "get_doc", lambda *a: d, create=True):
			nem("QR", lambda: D.gui_qr("NHAP-1"), _Dung)


@ca("v965 dựng đơn ở máy chủ: thẻ khung giờ và thẻ yêu cầu cùng đọc được tên, mốc giao lưu một dạng UTC, sửa không gửi ngày thì giữ mốc cũ")
def _dung_may_chu():
	from vagabond import cua_don as C

	than = {"bill_full_name": "Khách Giả", "estimate_delivery_date": "2027-01-03T06:00:00Z", "items": [{"variation_id": "A", "quantity": 1}], "tags": [33]}
	# Không nạp don_hang thật: nó kéo requests, và nằm lại trong gói vagabond thì ca sau không thay được nữa.
	dh = types.SimpleNamespace(TEN_THE=THE)
	with um.patch.dict(sys.modules, {"vagabond.don_hang": dh}), um.patch.object(C, "_san_pham", lambda items: SP):
		o, giao = C._dung({}, C._than(dict(than, api_key="bí mật")))
		la("mốc giao", (giao, o["estimate_delivery_date"]), (GIO, S.utc_iso(GIO)))
		la("tên thẻ", sorted(x["name"] for x in o["tags"]), sorted([C._ten_the()[33], "13h - 15h"]))
		dung("không giữ ô lạ", "api_key" not in o)
		o2, giao2 = C._dung(o, {"shipping_fee": 5000}, giao)
		la("sửa phí", (giao2, o2["estimate_delivery_date"], o2["total_price_after_sub_discount"]), (GIO, S.utc_iso(GIO), 105000))
