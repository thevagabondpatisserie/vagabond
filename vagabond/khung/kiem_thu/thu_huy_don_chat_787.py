# -*- coding: utf-8 -*-
"""v787: Pancake huỷ đơn thì Chat, Quản lý đơn hàng đặt trước và trang mã QR cùng biết
(kiểm thử Sales 11/12/2026, BL-13 và BL-14).

Lỗi đã thấy: đơn chat tự lấy, chuyển khoản, huỷ trên POS Pancake. Chưa có Van Don nên
van_don._theo_don_huy bỏ qua; đơn chat không có trạng thái huỷ; mã QR vẫn Cho thanh toan.
Kết quả: Chat ghi Chờ khách trả, Cần chuẩn bị vẫn đếm bánh, trang QR vẫn mời chuyển tiền.

Ca chốt:
  - phép thuần: mã nội bộ và mã hiển thị của đơn Pancake, trạng thái huỷ, trạng thái dòng
    chat, chữ "Cần thu khi giao" tách chưa trả, đã trả, đã huỷ;
  - ap_huy_pancake trên bảng giả: ghi dấu huỷ đúng đơn chat, huỷ đúng mã QR chưa thu, KHÔNG
    đụng mã đã thu, đơn ERP, đơn khác; chạy lại không ghi thêm; Pancake chưa huỷ thì không ghi;
  - hai nhịp đọc Pancake cùng gọi một nguồn: don_huy.dong_bo và van_don._theo_don_huy khi
    chưa có Van Don; lỗi một đơn không kéo đổ nhịp;
  - màn: Quản lý đơn hàng đặt trước đếm lại Cần chuẩn bị, Chat ra chip Đã huỷ, Gửi QR bị chặn
    cả ở đơn chat lẫn khi Pancake báo huỷ lúc xin mã.

Mọi mã đơn, tên, số điện thoại trong ca là dữ liệu giả.
"""

import datetime
import json
import unittest.mock as um
import types

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()

import frappe  # noqa: E402

from vagabond import huy_don_chat as H  # noqa: E402
from vagabond import so_don_thuan as T  # noqa: E402

LUC = datetime.datetime(2026, 12, 11, 13, 30)


# ================================================================ phép thuần

@ca("v787 mã của đơn Pancake: mã nội bộ cho đơn chat, mã hiển thị cho mã QR; trạng thái 6, 7 là huỷ")
def _thuan():
	la("đủ mã", H.ma_cua_don({"id": "P-77", "display_id": 90805, "system_id": "90805"}), ("P-77", {"90805"}))
	la("thiếu id dùng system_id", H.ma_cua_don({"system_id": 90806})[0], "90806")
	la("rỗng", H.ma_cua_don(None), ("", set()))
	dung("6 huỷ", H.la_huy({"status": 6}))
	dung("7 xoá", H.la_huy({"status": "7"}))
	dung("3 đã nhận không phải huỷ", not H.la_huy({"status": 3}))
	dung("rác không ném", not H.la_huy({"status": "x"}))


@ca("v787 dòng chat: có dấu huỷ thì Đã huỷ dù chưa có Van Don, chưa trả, chuyển khoản")
def _tt_chat():
	la("dấu huỷ thắng", T.tt_chat("Đã lên đơn", "chuyen_khoan", False, "", True), "da_huy")
	la("không dấu thì như cũ", T.tt_chat("Đã lên đơn", "chuyen_khoan", False, ""), "cho_tt")
	r = T.chot_tt({"nguon": "chat", "_d_tt": "Đã lên đơn", "_pt": "chuyen_khoan", "_huy": 1})
	la("chot_tt đọc dấu huỷ", (r["tt"], r["nhan_tt"]), ("da_huy", "Đã huỷ"))


@ca("v787 Cần thu khi giao: chờ chuyển khoản không đọc như đã trả; huỷ, giao xong, đã trả có chữ riêng; có tiền thì để số")
def _nhan_thu():
	c = lambda tt, thu: T.chot_thu({"tt": tt, "thu": thu})["nhan_thu"]  # noqa: E731
	la("chờ chuyển khoản", c("cho_tt", 0), "Chưa trả: chờ khách chuyển khoản, không thu khi giao")
	la("đã huỷ, kể cả có số thu cũ", c("da_huy", 30000), "Đơn đã huỷ, không thu")
	la("giao xong", c("da_giao", 0), "Đã giao xong")
	la("đã trả", c("cho_giao", 0), "Khách đã trả, không thu khi giao")
	la("còn thu thì rỗng (màn hiện số)", c("cho_giao", 30000), "")
	la("nguồn không theo dõi", T.chot_thu({"tt": "cho_giao", "thu": None})["nhan_thu"], "")
	dung("chữ cũ dễ hiểu nhầm không còn", "Không còn phải thu" not in open(
		__import__("os").path.join(__import__("os").path.dirname(T.__file__), "public", "js", "bep", "63-don-dat-truoc.js"),
		encoding="utf-8").read())


# ================================================================ bảng giả

class Kho:
	"""Hai bảng Don Hop Thu, Yeu Cau TT như MariaDB: sql đọc đúng mệnh đề where của mô đun."""

	def __init__(self, don, yc):
		self.don = don
		self.yc = yc
		self.ghi = []
		self.nhat_ky = []
		self.khoa = 0
		# Codex #734: mã QR mà sao kê đã khớp (khách đã chuyển, nhịp kiểm tiền chưa chạy).
		self.da_chuyen = set()

	def sao_ke(self, y):
		return "BT-" + y["name"] if y["name"] in self.da_chuyen else None

	def sql(self, q, a=None, as_dict=False, **k):
		if "for update" in q:
			self.khoa += 1
		if "tabVagabond Don Hop Thu" in q:
			assert "don_pancake = %(pid)s" in q and "'Đã lên đơn'" in q and "ifnull(phieu_dat, '') = ''" in q
			return [Doi(d) for d in self.don if d["don_pancake"] == a["pid"] and d["trang_thai"] == "Đã lên đơn"
				and not d.get("phieu_dat")]
		if "tabVagabond Yeu Cau TT" in q:
			assert "tinh_trang = 'Cho thanh toan'" in q
			return [Doi(y) for y in self.yc if y["ma_don"] in a["ma"] and y["tinh_trang"] == "Cho thanh toan"]
		raise AssertionError("câu lạ " + q)

	def set_value(self, dt, name, k, v=None, **kw):
		gt = k if isinstance(k, dict) else {k: v}
		self.ghi.append((dt, name, gt))
		for r in {"Vagabond Don Hop Thu": self.don, "Vagabond Yeu Cau TT": self.yc}[dt]:
			if r["name"] == name:
				r.update(gt)


def _kho():
	return Kho(
		[{"name": "DHT-1", "don_pancake": "P-77", "ma_don": "90805", "trang_thai": "Đã lên đơn", "phieu_dat": "", "huy_luc": None},
			{"name": "DHT-2", "don_pancake": "P-88", "ma_don": "90806", "trang_thai": "Đã lên đơn", "phieu_dat": "", "huy_luc": None},
			{"name": "DHT-3", "don_pancake": "P-77", "ma_don": "CHT1", "trang_thai": "Đã lên đơn", "phieu_dat": "SO-1", "huy_luc": None}],
		[{"name": "YC-1", "ma_don": "90805", "tinh_trang": "Cho thanh toan", "so_tien": 30000},
			{"name": "YC-2", "ma_don": "90805", "tinh_trang": "Da thanh toan", "so_tien": 30000},
			{"name": "YC-3", "ma_don": "90806", "tinh_trang": "Cho thanh toan", "so_tien": 50000}])


def _chay(kho, ham, *a, **k):
	from vagabond import hop_thu_don, nhat_ky_dong_bo

	va = [um.patch.object(frappe.db, "sql", kho.sql), um.patch.object(frappe.db, "set_value", kho.set_value),
		um.patch.object(hop_thu_don, "_sao_ke_khop", kho.sao_ke),
		um.patch.object(H, "now_datetime", lambda: LUC),
		um.patch.object(nhat_ky_dong_bo, "ghi", lambda *x, **y: kho.nhat_ky.append(x))]
	for v in va:
		v.start()
	try:
		return ham(*a, **k)
	finally:
		for v in reversed(va):
			v.stop()


HUY = {"id": "P-77", "display_id": 90805, "system_id": 90805, "status": 6}


@ca("v787 Pancake huỷ đơn tự lấy chưa có vận đơn: đơn chat có dấu huỷ, mã QR chưa thu thành Da huy; mã đã thu, đơn ERP, đơn khác giữ nguyên")
def _ap_huy():
	kho = _kho()
	kq = _chay(kho, H.ap_huy_pancake, HUY)
	la("ghi đúng đơn chat, đúng mã QR", kq, {"don": ["DHT-1"], "qr": ["YC-1"]})
	la("dấu huỷ", (kho.don[0]["huy_luc"], kho.don[0]["huy_ly_do"]), (LUC, "Pancake báo đơn đã huỷ"))
	la("mã QR", {y["name"]: y["tinh_trang"] for y in kho.yc}, {"YC-1": "Da huy", "YC-2": "Da thanh toan", "YC-3": "Cho thanh toan"})
	dung("ghi chú mã QR nói rõ máy huỷ", "Máy huỷ mã QR chưa thu" in kho.yc[0]["ghi_chu"])
	dung("đơn khác, đơn ERP không có dấu", kho.don[1]["huy_luc"] is None and kho.don[2]["huy_luc"] is None)
	dung("đọc dưới khoá hàng (hai câu for update)", kho.khoa == 2)
	la("hai dòng nhật ký có vết", len(kho.nhat_ky), 2)
	# Huỷ lặp (hai nhịp cùng thấy, hoặc bấm đối soát lại): không ghi thêm gì.
	n = len(kho.ghi)
	kq = _chay(kho, H.ap_huy_pancake, HUY)
	la("chạy lại không ghi", (kq, len(kho.ghi)), ({"don": [], "qr": []}, n))


@ca("v787 Codex #734: khách đã chuyển (sao kê đã khớp) ngay trước lượt huỷ: mã QR thành Đã thanh toán, không huỷ")
def _da_chuyen_truoc():
	kho = _kho()
	kho.da_chuyen.add("YC-1")
	kq = _chay(kho, H.ap_huy_pancake, HUY)
	la("đơn chat vẫn có dấu huỷ", kq["don"], ["DHT-1"])
	la("mã đã thu không bị huỷ", (kq["qr"], kq.get("qr_da_thu")), ([], ["YC-1"]))
	la("trạng thái mã", (kho.yc[0]["tinh_trang"], kho.yc[0].get("tra_luc")), ("Da thanh toan", LUC))
	dung("nhật ký ghi mã đã thu", any("đã thu" in str(x) for x in kho.nhat_ky))


@ca("v787 Pancake chưa báo huỷ (đơn đã nhận, thiếu id) thì không ghi gì: không lấy việc thiếu vận đơn làm căn cứ huỷ")
def _khong_huy():
	kho = _kho()
	la("đã nhận", _chay(kho, H.ap_huy_pancake, dict(HUY, status=3)), {"don": [], "qr": []})
	la("thiếu id", _chay(kho, H.ap_huy_pancake, {"status": 6}), {"don": [], "qr": []})
	la("không ghi", kho.ghi, [])


@ca("v787 mã QR lưu theo mã đơn của đơn chat cũng bị huỷ khi Pancake trả mã hiển thị khác dạng")
def _ma_tu_don_chat():
	kho = _kho()
	kq = _chay(kho, H.ap_huy_pancake, {"id": "P-77", "status": 6})
	la("lấy mã hiển thị từ đơn chat", kq["qr"], ["YC-1"])


@ca("v787 hai nhịp đọc Pancake cùng gọi một nguồn: don_huy.dong_bo cho mọi đơn huỷ; van_don._theo_don_huy cả khi chưa có Van Don")
def _hai_nhip():
	from vagabond import don_huy, van_don

	goi = []
	gia = lambda o, nhip: goi.append((o["id"], nhip)) or {"don": [], "qr": []}  # noqa: E731
	with um.patch.object(H, "ap_huy_an_toan", gia), \
			um.patch.object(don_huy, "_keo_don_huy", lambda n: [dict(HUY), dict(HUY, id="P-88", display_id=90806)]), \
			um.patch.object(don_huy, "_doc_don", lambda o: {"ma_don": ""}), \
			um.patch.object(don_huy, "don_ban_dem", lambda *a: 0), \
			um.patch.dict("sys.modules", {"vagabond.ban_hang": Doi(_sepay_theo_don=lambda *a: {})}), \
			um.patch.object(frappe, "session", Doi(user="Administrator")):
		don_huy.dong_bo(3)
	la("don_huy gọi cho từng đơn huỷ", goi, [("P-77", "don_huy"), ("P-88", "don_huy")])
	# Codex #734: đơn bị XOÁ (trạng thái 7) cũng tới đơn chat, mã QR; bảng hoàn tiền chỉ nhận đơn huỷ (6).
	goi.clear()
	doc = []
	with um.patch.object(H, "ap_huy_an_toan", gia), \
			um.patch.object(don_huy, "_keo_don_huy", lambda n: [dict(HUY, id="P-99", status=7)]), \
			um.patch.object(don_huy, "_doc_don", lambda o: doc.append(o["id"]) or {"ma_don": ""}), \
			um.patch.object(don_huy, "don_ban_dem", lambda *a: 0), \
			um.patch.dict("sys.modules", {"vagabond.ban_hang": Doi(_sepay_theo_don=lambda *a: {})}), \
			um.patch.object(frappe, "session", Doi(user="Administrator")):
		don_huy.dong_bo(3)
	la("đơn xoá: tới đơn chat", goi, [("P-99", "don_huy")])
	la("đơn xoá: không vào bảng hoàn tiền", doc, [])
	trang = [{"id": "P-1", "status": 6}, {"id": "P-2", "status": 7}, {"id": "P-3", "status": 3}]

	class _Tra:
		def raise_for_status(self):
			pass

		def json(self):
			return {"data": trang}

	with um.patch.dict("sys.modules", {"requests": types.SimpleNamespace(get=lambda *a, **k: _Tra())}), \
			um.patch.object(don_huy, "_shop", lambda: ({}, "SHOP-GIA")), um.patch("vagabond.lib.key", lambda c, t: "khoa-gia"):
		la("quét theo ngày cập nhật giữ đơn huỷ và đơn xoá", [o["id"] for o in don_huy._keo_don_huy(3)], ["P-1", "P-2"])
	goi.clear()
	with um.patch.object(H, "ap_huy_an_toan", gia), um.patch.object(frappe.db, "get_value", lambda *a, **k: None):
		van_don._theo_don_huy(dict(HUY))
	la("van_don gọi dù không có Van Don", goi, [("P-77", "van_don")])


@ca("v787 lỗi khi ghi huỷ một đơn: lùi điểm lưu, ghi Error Log, nhịp đi tiếp")
def _loi_mot_don():
	loi, lui = [], []

	def hong(o, nhip):
		raise RuntimeError("hỏng")

	with um.patch.object(H, "ap_huy_pancake", hong), \
			um.patch.object(frappe, "log_error", lambda *a, **k: loi.append(a)), \
			um.patch.object(frappe.db, "rollback", lambda **k: lui.append(k)):
		kq = H.ap_huy_an_toan(dict(HUY), "don_huy")
	la("trả rỗng", kq, {"don": [], "qr": []})
	la("lùi đúng điểm lưu", lui, [{"save_point": "huy_don_chat"}])
	la("một dòng Error Log", len(loi), 1)


# ================================================================ màn

@ca("v787 Quản lý đơn hàng đặt trước: đơn chat tự lấy chuyển khoản không có Van Don, Pancake đã huỷ: Đã huỷ, không đếm vào Cần chuẩn bị")
def _so_don():
	from vagabond.khung.kiem_thu import thu_so_don_745 as S

	b = S._bang()
	ngay = S._ngay(S.HOM_NAY, 9)
	b["Vagabond Don Hop Thu"].append({"name": "DHT-9", "trang_thai": "Đã lên đơn", "tong": 30000, "ma_don": "90805",
		"don_pancake": "P-77", "hoi_thoai": "HT-9", "modified": S.HOM_NAY + " 13:16:00", "huy_luc": None,
		"du_lieu": json.dumps({"ngay": ngay, "khung_gio": "15h - 17h", "cua_hang": "TCV", "tai_quay": 1, "ten": "Khách Thử",
			"sdt": "0900000009", "thanh_toan": "chuyen_khoan", "mon": [{"ma": "M9", "ten": "Bánh Mini Thử", "sl": 1}]})})
	kq, _ = S._chay(b)
	r = [x for x in kq["rows"] if x["ma"] == "90805"][0]
	la("trước khi Pancake báo huỷ: chờ thanh toán, chữ không đọc như đã trả", (r["tt"], r["nhan_thu"]),
		("cho_tt", "Chưa trả: chờ khách chuyển khoản, không thu khi giao"))
	dung("đếm trong Cần chuẩn bị", any(m["ma"] == "M9" for m in T.tong_mon(kq["rows"])))
	b["Vagabond Don Hop Thu"][-1]["huy_luc"] = "2026-12-11 13:30:00"
	kq, _ = S._chay(b)
	r = [x for x in kq["rows"] if x["ma"] == "90805"][0]
	la("sau khi có dấu huỷ", (r["tt"], r["nhan_tt"], r["thu"], r["nhan_thu"]), ("da_huy", "Đã huỷ", 0, "Đơn đã huỷ, không thu"))
	dung("không đếm vào Cần chuẩn bị", not any(m["ma"] == "M9" for m in T.tong_mon(kq["rows"])))


@ca("v787 Chat tư vấn khách: đơn Pancake có dấu huỷ ra chip Đã huỷ, không còn Chờ khách trả, nhịp kiểm tiền không tính đơn đó")
def _chat_chip():
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_thuan as ht
	from vagabond.khung.kiem_thu import thu_tien_chat_757 as V

	don = [V._don("D1", "90805"), dict(V._don("D2", "90806"), huy_luc="2026-12-11 13:30:00")]
	kho = V._Kho([], don, [V._yc("Y1", "90805"), V._yc("Y2", "90806")], [])
	ds = [Doi(x, _p=json.loads(x["du_lieu"])) for x in don]
	kq = V._chay(kho, hd.tien_cac_don, ds)
	la("chip", {k: v["chu"] for k, v in kq.items()}, {"D1": "Chờ khách trả", "D2": "Đã huỷ"})
	dung("đơn huỷ không chặn hội thoại sang Đã nhận", not ht.ht_da_tra_het([kq["D1"]]) and ht.ht_da_tra_het(
		[{"ma": "da_tra"}, kq["D2"]]))
	dung("mọi nơi đọc đơn đã lên xin cột huy_luc", "huy_luc" in hd.COT_DON)


@ca("v787 Gửi QR: đơn chat có dấu huỷ bị chặn; Pancake báo huỷ ngay lúc xin mã thì không phát mã nào")
def _chan_qr():
	from vagabond import hop_thu_don as hd, thanh_toan
	from vagabond import hop_thu_khach as hop_thu

	d = Doi(name="DHT-9", trang_thai="Đã lên đơn", ma_don="90805", du_lieu=json.dumps({"thanh_toan": "chuyen_khoan"}),
		phieu_dat="", huy_luc="2026-12-11 13:30:00")
	with um.patch.object(hop_thu, "_kiem", lambda *a, **k: None), um.patch.object(frappe, "get_doc", lambda *a: d), \
			um.patch.object(thanh_toan, "chuan_bi_yeu_cau", lambda *a: (_ for _ in ()).throw(AssertionError("không được xin mã"))):
		nem("đơn chat đã huỷ", lambda: hd.gui_qr("DHT-9"), frappe.ValidationError)
	xin = []
	with um.patch.object(thanh_toan, "cfg", lambda: Doi(pancake_shop_id="1")), um.patch.object(thanh_toan, "key", lambda c, f: "k"), \
			um.patch.object(thanh_toan, "_don_pancake", lambda c, k, m: dict(HUY)), \
			um.patch.object(thanh_toan, "_xin_qr", lambda *a: xin.append(a) or ({}, "")):
		nem("Pancake báo huỷ", lambda: thanh_toan.chuan_bi_yeu_cau("90805", "0900000009"), frappe.ValidationError)
	la("không xin mã mới", xin, [])
