# -*- coding: utf-8 -*-
"""v874 (anh Việt 16/12/2026 "bật cache đi em ... đốt tiền thế này"): bật cache lời gọi AI.

16/12 chi AI 11,3 USD một ngày, ~13 nghìn token vào mỗi lượt, không lượt nào đọc cache. Ca chốt:
1. Thân yêu cầu: bật cache thì luật và phần không đổi có đánh dấu cache 1 giờ, phần đổi theo lượt
   không đánh dấu; tắt (hồ sơ, bài đăng) thì thân y như cũ.
2. Phần đầu GIỐNG TỪNG BYTE giữa hai hội thoại khác nhau, giờ khác nhau (trả lời khách: sổ tay;
   Gợi ý và Điền đơn: ngày, khung giờ, món). Giờ phút, hội thoại chỉ ở phần sau.
3. Danh sách món đưa AI xếp theo mã, không nhảy thứ tự khi ai đó sửa một món.
4. Tiền: đọc cache Sonnet 5.5 0,05 lần giá vào, ghi cache 1 giờ gấp đôi, ghi 5 phút 1,25; việc nền
   ghi dòng chi phí tính ra đúng số tiền như lúc gọi.
5. Đường Meta Model API nhận chuỗi ghép đúng thứ tự.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import chi_phi_ai_thuan as CT  # noqa: E402
from vagabond import mo_hinh_ai as M  # noqa: E402

CC = {"type": "ephemeral", "ttl": "1h"}


@ca("v874 thân yêu cầu: bật cache thì luật và phần không đổi có đánh dấu 1 giờ, phần đổi theo lượt không; tắt thì y như cũ")
def _than():
	hp = M.HaiPhan("SỔ TAY GIẢ\n", "Hôm nay: 16/12/2026 09:00.\nHỘI THOẠI: chào")
	t = M.than_yeu_cau("claude-sonnet-5-5", "LUẬT GIẢ", hp, 700, 0, cache=True)
	la("luật thành khối có cache", t["system"], [{"type": "text", "text": "LUẬT GIẢ", "cache_control": CC}])
	nd = t["messages"][0]["content"]
	la("hai khối", len(nd), 2)
	la("khối đầu là phần không đổi, có cache", nd[0], {"type": "text", "text": "SỔ TAY GIẢ\n", "cache_control": CC})
	la("khối sau là phần đổi theo lượt, không cache", nd[1], {"type": "text", "text": hp[1]})
	tat = M.than_yeu_cau("claude-sonnet-5-5", "LUẬT GIẢ", hp, 700, 0)
	la("tắt: luật là chuỗi như cũ", tat["system"], "LUẬT GIẢ")
	la("tắt: lời hỏi là chuỗi ghép đúng thứ tự", tat["messages"][0]["content"], "SỔ TAY GIẢ\n" + hp[1])
	cu = M.than_yeu_cau("claude-sonnet-5-5", "he", "noi", 100)
	la("chuỗi thường, không cache: thân cũ", (cu["system"], cu["messages"][0]["content"]), ("he", "noi"))
	la("bật cache với chuỗi thường: chỉ luật có cache, lời hỏi giữ chuỗi",
		M.than_yeu_cau("claude-sonnet-5-5", "he", "noi", 100, cache=True)["messages"][0]["content"], "noi")
	la("phần đầu rỗng: gửi chuỗi phần sau", M.noi_dung_cache(M.HaiPhan("", "sau")), "sau")
	khoi = [{"type": "image", "source": {}}]
	dung("danh sách khối (ảnh) giữ nguyên", M.noi_dung_cache(khoi) is khoi)
	la("chuoi_nguoi ghép đúng thứ tự", M.chuoi_nguoi(M.HaiPhan("a", "b")), "ab")


def _tin(noi, phut):
	return Doi(name="T%d" % phut, chieu="Vào", noi_dung=noi, luc=dt.datetime(2026, 12, 16, 9, phut))


@ca("v874 Gợi ý và Điền đơn: phần đầu (ngày, khung giờ, món) giống từng byte giữa hai hội thoại; hội thoại, câu mẫu chỉ ở phần sau")
def _hoi_dien():
	from vagabond import hop_thu_don as D

	mon = [Doi(ma="P1", ten="Bánh thử A", gia=100000), Doi(ma="P2", ten="Bánh thử B", gia=200000)]
	with um.patch("frappe.utils.nowdate", lambda: "2026-12-16", create=True):
		a = D.hoi_dien([_tin("cho chị 1 bánh A", 1)], mon, "\nCÂU MẪU: x\n", None)
		b = D.hoi_dien([_tin("giao chiều nay được không", 7), _tin("địa chỉ giả", 8)], mon, "\n", None)
	dung("trả HaiPhan", isinstance(a, M.HaiPhan))
	la("phần đầu giống từng byte", a[0], b[0])
	dung("phần đầu có món", "P1 | Bánh thử A | 100000" in a[0])
	dung("phần đầu không có hội thoại", "HỘI THOẠI" not in a[0] and "cho chị" not in a[0])
	dung("phần sau có hội thoại và câu mẫu", "cho chị 1 bánh A" in a[1] and "CÂU MẪU: x" in a[1])
	dung("chuỗi ghép vẫn đủ các khối cũ theo thứ tự", a.chuoi().index("KHUNG GIỜ GIAO") < a.chuoi().index("MÓN")
		< a.chuoi().index("CÂU MẪU") < a.chuoi().index("HỘI THOẠI"))


@ca("v874 trả lời khách: phần đầu chỉ có sổ tay, giống từng byte giữa hai hội thoại và hai giờ khác nhau; giờ phút, món, khách ở phần sau")
def _tu_lieu():
	from vagabond import tro_ly_tu_lieu as TL

	va = [um.patch.object(TL, "_danh_muc_web", lambda: {}), um.patch.object(TL, "ho_so_mon", lambda dm=None: []),
		um.patch.object(TL, "khoi_khach", lambda h, x: "KHÁCH ĐÃ BIẾT: giả %s" % h.get("name")),
		um.patch.object(TL, "don_dau_web", lambda: ""), um.patch.object(TL, "cau_mau_da_duyet", lambda: []),
		um.patch.object(TL, "so_tay", lambda c: "Mục giả: giao trong ngày.")]
	for v in va:
		v.start()
	try:
		(a0, a1), _ = TL.dung_hai_phan({}, Doi(name="HT-A"), [_tin("bánh nào ngon", 1)], "chị", None, dt.datetime(2026, 12, 16, 9, 1))
		(b0, b1), _ = TL.dung_hai_phan({}, Doi(name="HT-B"), [_tin("còn bánh không", 40)], "anh", None, dt.datetime(2026, 12, 16, 15, 40))
		chu, _m = TL.dung({}, Doi(name="HT-A"), [_tin("bánh nào ngon", 1)], "chị", None, dt.datetime(2026, 12, 16, 9, 1))
	finally:
		for v in reversed(va):
			v.stop()
	la("phần đầu giống từng byte", a0, b0)
	dung("phần đầu là sổ tay", a0.startswith("SỔ TAY TRẢ LỜI KHÁCH:\nMục giả"))
	dung("giờ phút không ở phần đầu", "Hôm nay" not in a0 and "09:01" not in a0)
	dung("phần sau có giờ và khách", "Hôm nay: 16/12/2026 09:01" in a1 and "HT-A" in a1)
	la("dung (bộ đề) = phần đầu + phần sau, cùng chữ với câu gửi khách", chu, a0 + a1)
	la("sổ tay trống", TL.phan_so_tay(""), "SỔ TAY TRẢ LỜI KHÁCH:\n(chưa có)\n\n")
	la("sổ tay cắt 30000 ký tự", len(TL.phan_so_tay("x" * 40000)), len("SỔ TAY TRẢ LỜI KHÁCH:\n") + 30000 + 2)


@ca("v874 soạn câu trả lời khách: lời gửi AI là HaiPhan, phần đầu giống nhau ở cả tư liệu mới lẫn bản cũ, giờ phút ở phần sau")
def _soan():
	from vagabond import hop_thu_tro_ly as TLY
	from vagabond import tro_ly_tu_lieu as TL
	from vagabond.khung.kiem_thu import thu_tro_ly_810 as C
	from vagabond.khung.kiem_thu import thu_tro_ly_811 as C11

	for bat in (0, 1):
		kho = C._kho("Tự động")
		kho.cd["tl_tu_lieu_moi"] = bat
		kho.cd["so_tay"] = "Mục giả cũ."
		goi = []

		def gia_goi(c_goc, he_thong, nguoi, *a, **k):
			goi.append(nguoi)
			return json.dumps({"tra_loi": "Dạ vâng ạ", "chu_de": "hoi_vi", "can_nguoi": False})

		def gia_hai(c, h, tin, xung, loai=None, bay_gio=None):
			return (TL.phan_so_tay("Mục giả mới."), "Hôm nay: %s.\n" % bay_gio.strftime("%d/%m/%Y %H:%M")), []

		with um.patch.object(TL, "dung_hai_phan", gia_hai), um.patch.object(TLY, "_goi", gia_goi):
			C11._soan_ghi(kho)
		dung("có gọi AI (bật=%d)" % bat, len(goi) == 1)
		if not goi:
			continue
		dung("HaiPhan (bật=%d)" % bat, isinstance(goi[0], M.HaiPhan))
		if bat:
			la("phần đầu là sổ tay (bật=1)", goi[0][0], TL.phan_so_tay("Mục giả mới."))
		else:
			# v923 (#885): tư liệu mới tắt thì bảng món cũng ở phần đầu (đọc cache), thứ tự sổ tay rồi món.
			dung("phần đầu là sổ tay rồi bảng món (bật=0)", goi[0][0].startswith(TL.phan_so_tay("Mục giả cũ."))
				and "MÓN (mã | tên | giá):" in goi[0][0])
			dung("phần sau không còn bảng món (bật=0)", "MÓN (" not in goi[0][1])
		dung("phần đầu không có giờ phút (bật=%d)" % bat, "Hôm nay" not in goi[0][0])
		dung("giờ ở phần sau, hội thoại ở phần sau (bật=%d)" % bat, "Hôm nay" in goi[0][1] and "HỘI THOẠI" in goi[0][1])


@ca("v874 _goi: đường Anthropic bật cache (luật + phần đầu), đường Meta nhận chuỗi ghép")
def _goi():
	import sys
	import types

	from vagabond import hop_thu_tro_ly as TLY

	than, gui = [], []

	def gia_goi_mh(rq, khoa, mo_hinh, dung_than, cho, api=None, viec="khac"):
		than.append(dung_than(mo_hinh))
		return type("R", (), {"status_code": 200, "json": lambda s: {"content": [{"type": "text", "text": "ok"}]}})(), mo_hinh

	def post(url, headers=None, data=None, timeout=None):
		gui.append(json.loads(data))
		return type("R", (), {"status_code": 200, "json": lambda s: {}})()

	hp = M.HaiPhan("PHẦN ĐẦU\n", "PHẦN SAU")
	# CI không có requests: _goi nạp requests trong thân hàm, nên đặt bản giả cho cả ca.
	cu = sys.modules.get("requests")
	sys.modules["requests"] = types.SimpleNamespace(post=post)
	try:
		with um.patch.object(M, "goi", gia_goi_mh), um.patch("vagabond.lib.key", lambda c, k: "khoa-gia", create=True), \
				um.patch.object(M, "doc_chu", lambda j: "ok"):
			TLY._goi(Doi(tro_ly_mo_hinh="claude-sonnet-5-5"), "LUẬT", hp)
			TLY._goi(Doi(), "LUẬT", hp, mo_hinh="muse-thu")
	finally:
		if cu is None:
			sys.modules.pop("requests", None)
		else:
			sys.modules["requests"] = cu
	dung("luật có cache", than and than[0]["system"][0].get("cache_control") == CC)
	dung("phần đầu có cache", than and than[0]["messages"][0]["content"][0]["cache_control"] == CC)
	la("Meta nhận chuỗi ghép đúng thứ tự", gui and gui[0]["messages"][0]["content"], "PHẦN ĐẦU\nPHẦN SAU")


@ca("v874 danh sách món đưa AI xếp theo mã, không nhảy thứ tự khi món được sửa")
def _mon_xep():
	from vagabond import hop_thu_don as D

	with um.patch.object(frappe.db, "sql", lambda *a, **k: [Doi(ma="P3"), Doi(ma="P1"), Doi(ma="P2")], create=True):
		la("xếp theo mã", [m.ma for m in D._mon_cho_ai()], ["P1", "P2", "P3"])


@ca("v874 tiền: đọc cache Sonnet 5.5 0,05 lần giá vào, ghi 1 giờ gấp đôi, ghi 5 phút 1,25; mô hình khác đọc 0,1")
def _tien():
	u = {"input_tokens": 1000000, "output_tokens": 0, "cache_read_input_tokens": 1000000,
		"cache_creation_input_tokens": 3000000, "cache_creation": {"ephemeral_1h_input_tokens": 1000000, "ephemeral_5m_input_tokens": 2000000}}
	# 2 (vào) + 0,1 (đọc 0,05 x 2) + 2 x 2 x 1,25 (ghi 5 phút) + 1 x 2 x 2 (ghi 1 giờ) = 11,1
	la("Sonnet 5.5", CT.tinh_usd("claude-sonnet-5-5", u), 11.1)
	la("Opus 5.5 đọc 0,05", CT.tinh_usd("claude-opus-5-5", {"cache_read_input_tokens": 1000000}), 0.2)
	la("Fable 5.2 đọc 0,025", CT.tinh_usd("claude-fable-5-2", {"cache_read_input_tokens": 1000000}), 0.2)
	la("Sonnet 5 vẫn 0,1 (không ăn giá 5.5)", CT.tinh_usd("claude-sonnet-5", {"cache_read_input_tokens": 1000000}), 0.2)
	la("Haiku 5.5 đọc 0,1", CT.tinh_usd("claude-haiku-5-5", {"cache_read_input_tokens": 10000000}), 0.1)
	la("không có phần 1 giờ: ghi 1,25 như cũ", CT.tinh_usd("claude-sonnet-5-5", {"cache_creation_input_tokens": 1000000}), 2.5)
	la("phần 1 giờ lạ lớn hơn tổng: không tính quá tổng",
		CT.tinh_usd("claude-sonnet-5-5", {"cache_creation_input_tokens": 1000000, "cache_creation": {"ephemeral_1h_input_tokens": 5000000}}), 4.0)
	la("cache_creation không phải dict: 0", CT.doc_usage({"cache_creation": "x"})["ghi_cache_1h"], 0)


@ca("v874 ghi chi phí: việc nền ghi dòng nhận đủ phần ghi cache 1 giờ, tiền trên dòng bằng tiền lúc gọi")
def _ghi_dong():
	from vagabond import chi_phi_ai as C

	xep = []
	u = {"input_tokens": 100, "output_tokens": 50, "cache_read_input_tokens": 9000, "cache_creation_input_tokens": 4000,
		"cache_creation": {"ephemeral_1h_input_tokens": 4000}}
	with um.patch.object(frappe, "enqueue", lambda *a, **k: xep.append(k), create=True), \
			um.patch.object(C, "cong_nhanh", lambda usd: None):
		C.ghi("tra_loi_khach", "claude-sonnet-5-5", u)
	dung("có xếp việc", len(xep) == 1)
	if xep:
		la("tiền dòng ghi = tiền lúc gọi", CT.tinh_usd("claude-sonnet-5-5", xep[0]["usage"]), CT.tinh_usd("claude-sonnet-5-5", u))


@ca("v874 Gợi ý cho Sales: tin khách mới nhất đã có kết quả đọc thì không gọi AI lại; tin mới thì đọc")
def _khong_doc_lap():
	from vagabond.khung.kiem_thu import thu_goi_y_sales_777 as C

	tin = [Doi(name="TIN-1", chieu="Vào", noi_dung="Cho chị 1 bánh", luc="2026-12-10 10:00:00")]
	for luu_tin, mong in (("TIN-1", False), ("TIN-0", True), (None, True)):
		with um.patch.object(frappe.db, "get_value", lambda dt_, ten, truong, *a, **k: json.dumps({"tin": luu_tin}) if luu_tin and isinstance(truong, str) else None,
				create=True):
			luu, hoi = C._doc_mot(tin, C.AI_LAP_DON_CU, moc=None)
		la("kết quả đang lưu tới %s: có gọi AI" % luu_tin, bool(hoi), mong)
		la("kết quả đang lưu tới %s: có ghi kết quả" % luu_tin, bool(luu), mong)
