# -*- coding: utf-8 -*-
"""v1146 form đặt bánh Sales gửi khách: bánh Sales chọn sẵn, phần còn lại y trang đặt bánh; riêng thanh toán tách ra,
Sales bấm Xác nhận đơn thì khách mới được mời trả (anh Việt chốt 28/12/2026).

Cổng chặn phải giữ: khi đơn còn chờ xác nhận, biên nhận KHÔNG có tài khoản, mã QR, nút thẻ, và cổng thẻ KHÔNG tạo
giao dịch. Tiền đã về thì vẫn ghi nhận. Đơn web thường không đổi gì. Mọi tên, số, mã trong ca là dữ liệu giả.
Trang khách chạy thật ở hanh_vi/form_khach_761.mjs và hanh_vi/thanh_toan_web_638.mjs.
"""

import datetime
import json
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la, nem
from vagabond.khung.kiem_thu import thu_form_khach_761 as f761
from vagabond.khung.kiem_thu import thu_thanh_toan_web_638 as w
from vagabond.khung.kiem_thu.thu_don_chat_erp_747 import _p
from vagabond.khung.kiem_thu.thu_hanh_trinh_chat_1082 import _San
from vagabond import form_khach_thuan as F, thanh_toan_web as tw, thanh_toan_web_thuan as ttt

TK = {"bank": "MB", "stk": "0000000000", "ten": "CONG TY GIA"}


def _khoi(onepay=True, **them):
	from vagabond import qr_chuyen_khoan

	dbg = w._Db([w._dw(**them)])
	vat = w._vat(dbg, onepay_dung=onepay) + [um.patch.object(tw, "_onepay_dung", lambda: onepay),
		um.patch.object(qr_chuyen_khoan, "anh_qr", lambda *a, **k: "QR")]
	vat.append(um.patch.object(tw, "_tk", lambda: dict(TK)))
	return w._chay(vat, lambda: tw.khoi_thanh_toan(dbg.get_value(tw.DT, w.TEN, tw.F_DOC, as_dict=True)))


@ca("v1146 biên nhận đơn chờ Sales xác nhận: có số tiền, KHÔNG tài khoản, mã QR, nút thẻ; đơn web thường vẫn mời trả ngay")
def _cho():
	k = _khoi(vgb_cho_xn=ttt.CHO_XN)
	la("trạng thái", k["trang_thai"], "cho_xn")
	la("không có đường trả nào", [x for x in ("ck", "the", "the_tat") if x in k], [])
	la("vẫn nói số tiền", k["con"], 936000)
	la("không nhận là đã xác nhận", k.get("da_xn"), None)
	t = _khoi()
	la("đơn web thường", (t["trang_thai"], "ck" in t, "the" in t, t.get("da_xn")), ("cho", True, False, None))


@ca("v1146 Sales xác nhận xong: biên nhận mời trả, khách chọn chuyển khoản hoặc thẻ; cổng thẻ tắt thì chỉ chuyển khoản")
def _da():
	k = _khoi(vgb_cho_xn=ttt.DA_XN)
	la("mời trả cả hai cách", (k["trang_thai"], "ck" in k, bool((k.get("the") or {}).get("duong")), k.get("da_xn")), ("cho", True, True, 1))
	la("cổng tắt", "the" in _khoi(onepay=False, vgb_cho_xn=ttt.DA_XN), False)


@ca("v1146 khối chờ xác nhận là phép thuần: đã trả đủ, đã huỷ giữ nguyên; thiếu tiền cũng chưa mời trả thêm; giá trị rỗng không đổi")
def _thuan():
	for tt, mong in (("cho", "cho_xn"), ("thieu", "cho_xn"), ("tai_quay", "cho_xn"), ("da_thu", "da_thu"), ("huy", "huy")):
		k = ttt.khoi_cho_xac_nhan({"trang_thai": tt, "ck": 1, "the": 1, "the_tat": 1}, ttt.CHO_XN)
		la(tt, (k["trang_thai"], len(k)), (mong, 1 if mong == "cho_xn" else 4))
	for g in (None, "", ttt.DA_XN):
		la("giá trị %s" % g, ttt.khoi_cho_xac_nhan({"trang_thai": "cho", "ck": 1}, g), {"trang_thai": "cho", "ck": 1})


@ca("v1146 cổng thẻ không tạo giao dịch khi đơn chờ xác nhận, đọc trong khoá; xác nhận xong thì qua được chốt này")
def _the_chan():
	from vagabond import onepay as op

	for xn, chan in ((ttt.CHO_XN, True), (ttt.DA_XN, False)):
		dbg = w._Db([w._dw(vgb_cho_xn=xn)])
		loi = ""
		with um.patch.object(tw, "tim_don", lambda ma, k: w.TEN), um.patch.object(op, "dung_duoc", lambda c=None: True), \
				um.patch.object(tw, "_con", lambda d: 0):
			try:
				w._chay(w._vat(dbg), lambda: tw.tao_gd("DW", "k"))
			except Exception as e:  # noqa: BLE001
				loi = str(e)
		la("%s: bị chặn vì chờ xác nhận" % xn, "chờ The Vagabond xác nhận" in loi, chan)
		dung("đọc trong khoá", w.TEN in dbg.khoa)


@ca("v1146 đơn chờ xác nhận mà tiền đã về (khách tự chuyển đúng nội dung) thì vẫn ghi đã thu, không bỏ rơi tiền")
def _tien_ve():
	dbg = w._Db([w._dw(vgb_cho_xn=ttt.CHO_XN)], [{"name": "BT-9", "description": "S67355O91853T", "deposit": 936000}])
	la("ghi đã thu", (w._chay(w._vat(dbg), lambda: tw.khop_ck(w.TEN)), dbg.dw[w.TEN]["vgb_tt_trang_thai"]), (ttt.TT_DA_THU, "Da thu"))
	dbg = w._Db([w._dw(vgb_cho_xn=ttt.CHO_XN)])
	la("chưa mời trả thì không tự nối tiền không mang mã", w._chay(w._vat(dbg), lambda: tw.cho_ck(w.TEN, 936000)), False)
	dbg.dw[w.TEN]["vgb_cho_xn"] = ttt.DA_XN
	la("xác nhận rồi thì nối được", w._chay(w._vat(dbg), lambda: tw.cho_ck(w.TEN, 936000)), True)


@ca("v1146 mở thanh toán: chỉ đổi đơn đang chờ, bấm hai lần đổi một lần, đơn web thường không đụng")
def _mo():
	dbg = w._Db([w._dw(vgb_cho_xn=ttt.CHO_XN), w._dw(name="DW-2611-00124")])
	r = w._chay(w._vat(dbg), lambda: [tw.mo_thanh_toan(x) for x in (w.TEN, w.TEN, "DW-2611-00124", "", None)])
	la("lượt đổi", r, [1, 0, 0, 0, 0])
	la("dấu trên đơn", (dbg.dw[w.TEN]["vgb_cho_xn"], dbg.dw["DW-2611-00124"].get("vgb_cho_xn")), (ttt.DA_XN, None))


@ca("v1146 nút Xác nhận đơn của đơn khách tự điền: mở thanh toán đúng đơn web một lần, xếp một tin; thiếu ô của thẻ Tạo đơn không chặn; huỷ hay chưa đẩy được thì chưa mở")
def _nut():
	web = json.dumps(_p(don_web="DW-GIA-1", dia_chi="", thanh_toan=""))
	mo = []
	with _San(tam=1, du_lieu=web) as s, um.patch.object(tw, "mo_thanh_toan", lambda ten: mo.append(ten) or 1):
		s.hd.xac_nhan_don("DHT-1")
		s.hd.xac_nhan_don("DHT-1")
		la("mở đúng đơn web, một lần, một tin", (mo, len(s.xep), s.d["tam"]), (["DW-GIA-1"], 1, 0))
	for ten, dn in (("đã huỷ", dict(tt=6)), ("chưa đọc được", dict(tt=None))):
		mo.clear()
		with _San(tam=1, du_lieu=web, **dn) as s, um.patch.object(tw, "mo_thanh_toan", lambda ten: mo.append(ten) or 1):
			nem(ten, lambda: s.hd.xac_nhan_don("DHT-1"))
			la(ten + ": chưa mở thanh toán", (mo, s.d["tam"]), ([], 1))
	mo.clear()
	with _San(tam=1, du_lieu=web) as s, um.patch.object(tw, "mo_thanh_toan", lambda ten: mo.append(ten) or 1):
		s.hd.kiem_don_tam("90001")
		s.hd.khi_don_xac_nhan("90001")
		la("xác nhận ở Quản lý đơn hàng đặt trước cũng mở", mo, ["DW-GIA-1"])
	mo.clear()
	with _San(tam=1) as s, um.patch.object(tw, "mo_thanh_toan", lambda ten: mo.append(ten) or 1):
		s.hd.xac_nhan_don("DHT-1")
		la("đơn Tạm Sales tự lên: không đụng đơn web nào", mo, [])


@ca("v1146 gói mở form: form mới mang cờ khoá giỏ; form đã phát trước bản này không có cờ thì giữ cách cũ; lời dặn cũ hứa mã thanh toán đổi sang câu mới")
def _goi():
	ch = F.doc_cau_hinh("")
	la("mới", F.goi_mo(ch, {"mon": [{"ma": "M1", "sl": 1}], "khoa_gio": 1}, [], "")["khoa_gio"], 1)
	la("cũ", F.goi_mo(ch, {"mon": [{"ma": "M1", "sl": 1}]}, [], "").get("khoa_gio") or 0, 0)
	la("câu cũ lưu trong Cài đặt", F.doc_cau_hinh(json.dumps({"loi_dan": F.LOI_DAN_CU}))["loi_dan"], F.MAC_DINH["loi_dan"])
	la("câu quản lý tự viết giữ nguyên", F.doc_cau_hinh(json.dumps({"loi_dan": "Câu riêng"}))["loi_dan"], "Câu riêng")
	dung("câu mới không hứa trả ngay", "trang sau có mã thanh toán" not in F.MAC_DINH["loi_dan"])


@ca("v1146 nhắc Sales chỗ đơn khách gửi khác bản nháp: thiếu bánh, khoản giảm, miễn phí giao; khớp thì không nhắc")
def _khac():
	mon = [{"ma": "M1", "ten": "Bánh Giả", "sl": 2}]
	la("khớp", F.khac_ban_nhap({"mon": mon}, {"mon": mon, "phi_giao": 36000}), [])
	r = F.khac_ban_nhap({"mon": mon, "giam": 50000, "mien_phi": 1}, {"mon": [{"ma": "M1", "sl": 1}], "giam": 0, "phi_giao": 36000})
	dung("đủ ba điều", len(r) == 3 and "Bánh Giả: Sales chọn 2, đơn có 1" in r[0] and "50.000 đ" in r[1] and "miễn phí giao" in r[2])
	la("khách thêm món từ gợi ý: không nhắc", F.khac_ban_nhap({"mon": mon}, {"mon": mon + [{"ma": "M2", "sl": 1}]}), [])
	la("nháp rỗng", F.khac_ban_nhap(None, {"mon": mon}), [])


@ca("v1146 khách mở lại link sau khi gửi: máy chủ chỉ đưa đường biên nhận đúng dạng của chính đơn đó")
def _den():
	from vagabond import form_khach as fk

	bn, khac = "/banh/xong/" + "b" * 43, "/banh/xong/" + "k" * 43
	for ten, link, cua, giu, dw, mong in (
			("đơn của form", "https://x.vn" + bn, "DW-1", "", "DW-1", bn),
			("link không phải biên nhận", "https://x.vn/don-hang/90001-k7m2xq9p", "DW-1", "", "DW-1", ""),
			("bản nháp mang đơn web khác: không lộ biên nhận đơn đó", "https://x.vn" + khac, "DW-9", "", "DW-1", ""),
			("chưa ghi vào hội thoại: đường giữ lại", "", "", bn, "DW-1", bn),
			("form chưa có đơn web", "https://x.vn" + bn, "", bn, "", "")):
		def lay(dt, ten_bg, o=None, **k):
			if o == "link_tt":
				return link
			if dt == fk.DT:
				return json.dumps({"bien_nhan": giu})
			return Doi(trang_thai="Đã lên đơn" if cua else "Nháp", du_lieu=json.dumps({"don_web": cua}))
		with um.patch.object(f761.frappe.db, "get_value", lay, create=True):
			la(ten, fk._duong_bien_nhan(Doi(name="F1", nhap="DHT-1", don_web=dw)), mong)



@ca("v1146 nhịp ghi bù: chỉ ghi lại đơn đang chờ xác nhận chưa vào hội thoại; đơn đã ghi, đã huỷ, đơn web thường thì bỏ qua")
def _bu():
	from vagabond import form_khach as fk

	ds = [Doi(name="F%d" % i, don_web="DW-%d" % i, nhap="N%d" % i) for i in range(1, 6)]
	web = {"DW-1": (ttt.CHO_XN, "Da nhan"), "DW-2": (ttt.CHO_XN, "Da nhan"), "DW-3": (ttt.CHO_XN, "Da huy"), "DW-4": ("", "Da nhan"),
		"DW-5": (ttt.CHO_XN, "Da nhan")}
	hoi, ghi = [], []

	def lay(dt, ten, o=None, **k):
		if dt == "Vagabond Don Web":
			return Doi(vgb_cho_xn=web[ten][0], trang_thai=web[ten][1])
		# N5: Codex #1141, bản nháp đã thành đơn Sales tự lên, không phải đơn web của form.
		tt = "Đã lên đơn" if ten in ("N2", "N5") else "Nháp"
		return tt if o == "trang_thai" else Doi(trang_thai=tt, du_lieu=json.dumps({"don_web": "DW-2"} if ten == "N2" else {}))
	with um.patch.object(f761.frappe, "get_all", lambda dt, filters=None, **k: hoi.append(filters) or ds), \
			um.patch.object(f761.frappe.db, "get_value", lay, create=True), \
			um.patch.object(fk, "now_datetime", lambda: datetime.datetime(2026, 12, 28, 13, 0)), \
			um.patch.object(fk, "add_to_date", lambda d, days=0, minutes=0: d + datetime.timedelta(days=days, minutes=minutes)), \
			um.patch.object(fk, "_dien", lambda ten: {"bien_nhan": "/banh/xong/" + ten, "so_dia_chi": {"ma_dia_chi": "DC-1"}}), \
			um.patch.object(fk, "sau_dat", lambda *a: ghi.append(a)):
		la("ghi hai đơn", fk.quet_sot(["F1", "F2", "F3", "F4", "F5"]), 2)
	la("đúng đơn, đúng đường biên nhận", ghi, [("F1", "DW-1", "/banh/xong/F1", {"ma_dia_chi": "DC-1"}), ("F5", "DW-5", "/banh/xong/F5", {"ma_dia_chi": "DC-1"})])
	la("chỉ form của lượt gọi", hoi[0]["name"], ["in", ["F1", "F2", "F3", "F4", "F5"]])
