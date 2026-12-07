# -*- coding: utf-8 -*-
"""v727 góp ý Felix 07/12/2026 cho đơn giao của quầy (WEBORDER).

Ý 1, hoá đơn công ty trên form Đặt giao:
  - Khách xin hoá đơn công ty bằng ô tích trên form, không ghi tay vào Ghi chú cho quầy.
  - Máy chủ kiểm ở CỬA NHẬP (tao_don) bằng đúng luật của phiếu quầy: mã số thuế 10, 12, 13 số
    (một nguồn hoa_don_vat.chuan_mst), có mã thì có tên riêng, email đúng dạng m-invoice nhận.
  - Quầy Xác nhận: phiếu tạm tính mang sẵn bốn ô hoá đơn, thu ngân không gõ lại. Đơn cũ mà
    thông tin không còn hợp lệ thì phiếu để trống, KHÔNG chặn quầy xác nhận đơn khách đã trả.
  - Thẻ đơn và tin Zalo nói khách xin hoá đơn công ty.

Toàn phép thuần hoặc lớp chạm hệ thay bằng bản giả, không Frappe thật, không requests.
"""

import io
import json
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu import thu_don_quay_662 as t662

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _dq():
	from vagabond import don_quay

	return don_quay


@ca("v727 Felix ý 1: khối hoá đơn khách gửi: không gửi hay gửi rỗng là không xin; mã số thuế sai độ dài, thiếu tên riêng, email sai đều báo câu cho khách; hợp lệ thì chuẩn hoá (13 số thành 10-3, bỏ khoảng trắng)")
def _doc_hoa_don_727():
	d = _dq()
	la("không gửi", d.doc_hoa_don(None), (None, ""))
	la("gửi rỗng", d.doc_hoa_don({"tax_code": "", "name": " ", "address": "", "email": ""}), (None, ""))
	la("không phải dict", d.doc_hoa_don("0100000000"), (None, ""))
	hd, loi = d.doc_hoa_don({"tax_code": "010000000", "name": "Công ty TNHH Mẫu"})
	dung("9 số: câu sai độ dài", hd is None and "10 số" in loi)
	hd, loi = d.doc_hoa_don({"tax_code": "0100000000", "name": "Công ty TNHH"})
	dung("chỉ có loại hình, không tên riêng: báo điền đủ tên", hd is None and "tên công ty" in loi)
	hd, loi = d.doc_hoa_don({"tax_code": "0100000000", "name": ""})
	dung("có mã mà không tên: báo", hd is None and "tên công ty" in loi)
	hd, loi = d.doc_hoa_don({"tax_code": "0100000000", "name": "Công ty TNHH Mẫu", "email": "_ketoan@mau.vn"})
	dung("email m-invoice từ chối (gạch dưới đầu): báo", hd is None and loi.startswith("Email nhận hoá đơn chưa đúng"))
	la("13 số thành 10-3, gom khoảng trắng",
		d.doc_hoa_don({"tax_code": "0100000000 001", "name": "  Công ty   TNHH Mẫu ", "address": " 1  Đường Mẫu ", "email": " a@mau.vn "}),
		({"tax_code": "0100000000-001", "name": "Công ty TNHH Mẫu", "address": "1 Đường Mẫu", "email": "a@mau.vn"}, ""))
	la("12 số hộ kinh doanh giữ nguyên, email để trống được",
		d.doc_hoa_don({"tax_code": "079000000001", "name": "Hộ kinh doanh Mẫu"})[0]["tax_code"], "079000000001")


@ca("v727 Felix ý 1 (H8 loại 3): một nguồn luật mã số thuế: ban_hang._chuan_mst chỉ gọi hoa_don_vat.chuan_mst, không còn tự tính; bảng 10, 12, 13 số và sai độ dài")
def _mot_nguon_mst_727():
	from vagabond import hoa_don_vat as h

	la("bảng", [h.chuan_mst("0100000000"), h.chuan_mst("079000000001"), h.chuan_mst("0100000000001"), h.chuan_mst("0100000000-001"),
		h.chuan_mst("01000"), h.chuan_mst(None), h.chuan_mst("01000000001")],
		["0100000000", "079000000001", "0100000000-001", "0100000000-001", "", "", ""])
	src = io.open(os.path.join(GOI, "ban_hang.py"), encoding="utf-8").read()
	i = src.index("\ndef _chuan_mst(")
	than = src[i:src.index("\ndef ", i + 5)]
	dung("ban_hang._chuan_mst gọi hoa_don_vat.chuan_mst", "return hoa_don_vat.chuan_mst(s)" in than)
	dung("không còn tự cắt 13 số trong ban_hang._chuan_mst", "so[:10]" not in than)


def _tao_don_ghi_snap(raw_kw):
	"""Chạy tao_don với bản giả của thu_don_quay_662, ghi lại snapshot đơn được ghi."""
	import unittest.mock as um

	from vagabond import don_web

	d = _dq()
	vet = t662._Vet()
	ghi = []
	ps = t662._moi_truong_tao_don(vet, [t662._kq()])
	ps.append(um.patch.object(don_web, "tao_ban_ghi", side_effect=lambda n, dl: (ghi.append(json.loads(dl["snapshot"])),
		__import__("types").SimpleNamespace(name="DW-2612-00001"))[1]))
	kq = t662._chay(ps, lambda: d.tao_don(t662._don_gui(**raw_kw)))
	return kq, ghi


@ca("v727 Felix ý 1: tao_don chặn hoá đơn sai ở cửa nhập (không ghi đơn, câu cho khách); hợp lệ thì snapshot giữ khối đã chuẩn hoá; không xin thì hoa_don None như cũ")
def _tao_don_hoa_don_727():
	kq, ghi = _tao_don_ghi_snap({"hoa_don": {"tax_code": "01234", "name": "Công ty TNHH Mẫu"}})
	la("mã sai: không tạo", (kq.get("ok"), bool(ghi)), (0, False))
	dung("câu nói độ dài mã", "10 số" in kq.get("cau", ""))
	kq, ghi = _tao_don_ghi_snap({"hoa_don": {"tax_code": "0100000000", "name": "Công ty TNHH Mẫu", "address": "1 Đường Mẫu", "email": "a@mau.vn"}})
	la("hợp lệ: tạo đơn", kq.get("ok"), 1)
	la("snapshot giữ hoá đơn", ghi[0]["hoa_don"], {"tax_code": "0100000000", "name": "Công ty TNHH Mẫu", "address": "1 Đường Mẫu", "email": "a@mau.vn"})
	kq, ghi = _tao_don_ghi_snap({})
	la("không xin: hoa_don None", (kq.get("ok"), ghi[0]["hoa_don"]), (1, None))


def _xac_nhan_voi(snap_them):
	d = _dq()
	vet = t662._Vet()
	r = t662._ban_ghi_xn()
	snap = json.loads(r["snapshot"])
	snap.update(snap_them)
	r["snapshot"] = json.dumps(snap)
	nhan = {}
	co, ps = t662._moi_truong_quay(vet, r, tao=lambda k: (nhan.update(k), {"name": "BILL-1", "grand_total": 107000})[1])
	kq = t662._chay(ps, lambda: d.xac_nhan("DW-2611-00001", 15))
	return kq, nhan


@ca("v727 Felix ý 1: Xác nhận lập phiếu tạm tính mang sẵn tên, mã số thuế, địa chỉ, email khách đã điền; không xin thì không gửi ô nào; đơn cũ thông tin không còn hợp lệ vẫn xác nhận được, phiếu để trống")
def _xac_nhan_hoa_don_727():
	kq, nhan = _xac_nhan_voi({"hoa_don": {"tax_code": "0100000000", "name": "Công ty TNHH Mẫu", "address": "1 Đường Mẫu", "email": "a@mau.vn"}})
	la("xác nhận", kq.get("ok"), 1)
	la("bốn ô hoá đơn", [nhan.get("xhd_ten"), nhan.get("xhd_mst"), nhan.get("xhd_dia_chi"), nhan.get("xhd_email")],
		["Công ty TNHH Mẫu", "0100000000", "1 Đường Mẫu", "a@mau.vn"])
	kq, nhan = _xac_nhan_voi({})
	la("không xin: không có ô xhd", (kq.get("ok"), sorted(k for k in nhan if k.startswith("xhd_"))), (1, []))
	kq, nhan = _xac_nhan_voi({"hoa_don": {"tax_code": "01234", "name": "Công ty TNHH Mẫu"}})
	la("thông tin cũ sai: vẫn xác nhận, không gửi ô", (kq.get("ok"), sorted(k for k in nhan if k.startswith("xhd_"))), (1, []))


@ca("v727 Felix ý 1: thẻ đơn có khối xhd (tên, mã số thuế) khi khách xin, None khi không; tin Zalo đơn mới có dòng khách xin hoá đơn công ty")
def _the_va_tin_727():
	d = _dq()
	r = {"name": "DW-2612-00002", "vgb_tt_quay": d.TT_CHO_XN, "creation": "2026-12-07 09:00:00", "ho_ten": "Khách Mẫu", "dien_thoai": "0900000000",
		"tu_lay": 0, "tien_banh": 95000, "vgb_tt_da_thu": 117000}
	snap = {"dia_chi": "1 Đường Mẫu", "weborder": {"dong": []}, "hoa_don": {"tax_code": "0100000000", "name": "Công ty TNHH Mẫu"}}
	la("thẻ có xhd", d.the_don(r, snap)["xhd"], {"ten": "Công ty TNHH Mẫu", "mst": "0100000000"})
	la("không xin: None", d.the_don(r, {"weborder": {"dong": []}})["xhd"], None)
	_, dong = d.soan_tin_moi(r["name"], "District 1", r, snap, "")
	dung("tin có dòng hoá đơn công ty", any("hoá đơn công ty" in x for x in dong))
	_, dong = d.soan_tin_moi(r["name"], "District 1", r, {"weborder": {"dong": []}}, "")
	dung("tin không xin thì không có dòng đó", not any("hoá đơn công ty" in x for x in dong))


# ---------------------------------------------------------------- Ý 2: tài xế GreenSM huỷ

@ca("v727 Felix ý 2 THUẦN: trạng thái GreenSM có chữ CANCEL (hoa thường) là huỷ, còn lại không; chỉ đơn Đã gọi xe chuyển được 'tai_xe_huy' về Đã xác nhận; các ô đổi gỡ mã xe, link, cước, giữ mã cũ nối tiếp, không lặp")
def _thuan_tx_huy_727():
	d = _dq()
	la("bảng trạng thái", [d.gsm_da_huy(x) for x in ("CANCELLED", "canceled", "DRIVER_CANCELLED", "ASSIGNING", "IN_DELIVERY",
		"COMPLETED", "", None)], [True, True, True, False, False, False, False, False])
	la("nguồn chuyển", [d.chuyen_duoc(t, "tai_xe_huy") for t in d.TRANG_THAI], [None, None, None, d.TT_XN, None, None])
	o = d.ghi_tai_xe_huy({"vgb_gsm_id": "G2", d.O_GSM_CU: "G1"}, "2026-12-07 10:00:00")
	la("các ô", o, {"vgb_tt_quay": d.TT_XN, "vgb_gsm_id": None, "vgb_gsm_link": None, "vgb_gsm_phi": 0,
		d.O_TX_HUY: "2026-12-07 10:00:00", d.O_GSM_CU: "G1, G2"})
	la("không lặp mã cũ", d.ghi_tai_xe_huy({"vgb_gsm_id": "G1", d.O_GSM_CU: "G1"}, "x")[d.O_GSM_CU], "G1")
	r = {"name": "WO-1", "vgb_tt_quay": d.TT_XN, d.O_TX_HUY: "2026-12-07 10:00:00", "ho_ten": "Khách Mẫu"}
	la("thẻ: tài xế huỷ khi Đã xác nhận", d.the_don(r, {})["tx_huy"], 1)
	la("thẻ: đã gọi xe mới (Đã gọi xe) thì thôi báo", d.the_don(dict(r, vgb_tt_quay=d.TT_GOI_XE), {})["tx_huy"], 0)
	la("thẻ: chưa từng huỷ", d.the_don(dict(r, **{d.O_TX_HUY: None}), {})["tx_huy"], 0)
	t, dong = d.soan_tin_tx_huy("WO-1", "District 1", r, {"dia_chi": "1 Đường Mẫu"}, True, "https://x/ban-tai-quay")
	la("tiêu đề", t, "Tài xế huỷ đơn giao WO-1 · District 1")
	dung("tin chỉ việc cần làm và link", "Tìm tài xế mới" in " ".join(dong) and dong[-1] == "https://x/ban-tai-quay")
	dung("máy thấy hay quầy bấm nói khác nhau", "GreenSM báo" in dong[2] and "Quầy bấm" in d.soan_tin_tx_huy("WO-1", "", r, {}, False, "")[1][2])


def _moi_truong_huy(vet, r, bao=None):
	import unittest.mock as um

	import frappe

	d = _dq()
	co, ps = t662._moi_truong_quay(vet, r)
	return ps + [
		um.patch.object(d, "_bao_tx_huy", side_effect=lambda ma, rr, tu_may: vet.su.append(("bao", ma, tu_may))),
		um.patch.object(frappe.utils, "now_datetime", return_value="2026-12-07 10:00:00", create=True),
	]


@ca("v727 Felix ý 2: quầy bấm Tài xế báo huỷ trên đơn Đã gọi xe: trong khoá đơn, đơn về Đã xác nhận, gỡ mã xe, báo nhóm cửa hàng, commit; bấm lần hai hay màn cũ (đơn đã Đang làm, Đã giao) thì báo màn cũ, không ghi, không báo (H8 loại 1, 4)")
def _tay_tx_huy_727():
	d = _dq()
	vet = t662._Vet()
	r = t662._ban_ghi_xn(vgb_tt_quay=d.TT_GOI_XE, vgb_gsm_id="G1")
	kq = t662._chay(_moi_truong_huy(vet, r), lambda: d.tai_xe_huy("DW-2611-00001", "G1"))
	la("kết quả", kq, {"ok": 1, "tt": d.TT_XN})
	la("thứ tự: khoá, ghi, báo, commit, nhả", [x if isinstance(x, str) else x[0] for x in vet.su][-5:],
		["khoa", "set", "bao", "commit", "nha"])
	ghi = [x for x in vet.su if isinstance(x, tuple) and x[0] == "set"][0]
	la("ghi đúng các ô", ghi[3], d.ghi_tai_xe_huy(r, "2026-12-07 10:00:00"))
	la("báo là quầy bấm", [x for x in vet.su if isinstance(x, tuple) and x[0] == "bao"], [("bao", "DW-2611-00001", False)])
	for tt in (d.TT_XN, d.TT_XONG, d.TT_TU_CHOI):
		vet = t662._Vet()
		loi = ""
		try:
			t662._chay(_moi_truong_huy(vet, t662._ban_ghi_xn(vgb_tt_quay=tt)), lambda: d.tai_xe_huy("DW-2611-00001", "G1"))
		except Exception as e:
			loi = str(e)
		dung("%s: báo màn cũ" % tt, "màn này vừa cũ" in loi)
		dung("%s: không ghi, không báo, vẫn nhả khoá" % tt, not any(isinstance(x, tuple) and x[0] in ("set", "bao") for x in vet.su)
			and vet.su[-1][0] == "nha")


@ca("v727 Felix ý 2: lượt máy tự soát mang mã chuyến nó vừa hỏi: quầy đã gọi xe mới (mã khác) hay đơn đã đổi trạng thái thì dừng im, không ném lỗi, không ghi; đúng chuyến thì ghi và báo là GreenSM báo")
def _may_tx_huy_727():
	d = _dq()
	for r, mong in ((t662._ban_ghi_xn(vgb_tt_quay=d.TT_GOI_XE, vgb_gsm_id="G2"), {"ok": 0}),
			(t662._ban_ghi_xn(vgb_tt_quay=d.TT_XONG, vgb_gsm_id="G1"), {"ok": 0}),
			(t662._ban_ghi_xn(vgb_tt_quay=d.TT_GOI_XE, vgb_gsm_id="G1"), {"ok": 1, "tt": d.TT_XN})):
		vet = t662._Vet()
		kq = t662._chay(_moi_truong_huy(vet, r), lambda: d._mot_luot("DW-2611-00001", d._tx_huy_trong_khoa, "DW-2611-00001", "G1"))
		la("kết quả %s %s" % (r["vgb_tt_quay"], r["vgb_gsm_id"]), kq, mong)
		co_ghi = any(isinstance(x, tuple) and x[0] == "set" for x in vet.su)
		la("ghi khi đúng chuyến", co_ghi, bool(mong["ok"]))
		if mong["ok"]:
			la("báo là máy thấy", [x for x in vet.su if isinstance(x, tuple) and x[0] == "bao"], [("bao", "DW-2611-00001", True)])


@ca("v727 Felix ý 2 (H8 loại 2): nhịp mỗi phút: không có chuyến đang chạy thì dừng, không hỏi GreenSM; hỏi tối đa SOAT_TOI_DA chuyến MỚI NHẤT trong SOAT_NGAY ngày; chỉ chuyến CANCEL mới chuyển; một chuyến GreenSM lỗi không chặn chuyến sau và Error Log mỗi giờ một lần")
def _soat_727():
	import types
	import unittest.mock as um

	import frappe

	import sys

	import vagabond
	from vagabond import lib

	d = _dq()
	hoi, chuyen, loi = [], [], []
	ds = [{"name": "WO-3", "vgb_gsm_id": "G3"}, {"name": "WO-2", "vgb_gsm_id": "G2"}, {"name": "WO-1", "vgb_gsm_id": "G1"}]
	tt = {"G3": "CANCELLED", "G2": "ERR", "G1": "IN_DELIVERY"}
	loc = {}

	class LoiGsm(Exception):
		pass

	def goi(c, duong, body=None, phuong_thuc="POST"):
		hoi.append((duong, phuong_thuc))
		ma = duong.rsplit("/", 1)[1]
		if tt[ma] == "ERR":
			raise LoiGsm("GreenSM trả mã 502")
		return {"data": {"status": tt[ma]}}

	gsm = types.ModuleType("vagabond.greensm")
	gsm.goi, gsm.LoiGsm = goi, LoiGsm
	gsm.co_khoa = lambda c: True
	gsm.dang_thu = lambda c: False
	bo_nho = {}

	def get_all(dt, filters=None, fields=None, order_by=None, limit_page_length=None, **k):
		loc.update(filters=filters, order_by=order_by, limit=limit_page_length)
		return [dict(x) for x in ds]

	ps = [um.patch.dict(sys.modules, {"vagabond.greensm": gsm}), um.patch.object(vagabond, "greensm", gsm, create=True),
		um.patch.object(frappe, "get_all", side_effect=get_all, create=True),
		um.patch.object(lib, "cfg", return_value={}, create=True),
		um.patch.object(lib, "cache_get", side_effect=lambda k: bo_nho.get(k), create=True),
		um.patch.object(lib, "cache_set", side_effect=lambda k, v, t: bo_nho.__setitem__(k, v), create=True),
		um.patch.object(frappe.db, "rollback", return_value=None, create=True),
		um.patch.object(frappe, "get_traceback", return_value="tb", create=True),
		um.patch.object(frappe, "log_error", side_effect=lambda *a, **k: loi.append(a), create=True),
		um.patch.object(frappe.utils, "now_datetime", return_value=__import__("datetime").datetime(2026, 12, 7, 10, 0), create=True),
		um.patch.object(d, "_mot_luot", side_effect=lambda ma, ham, *a: chuyen.append((ma, a)) or {"ok": 1})]
	la("một chuyến huỷ", t662._chay(ps, d.soat_tai_xe), 1)
	la("hỏi đủ ba chuyến bằng GET", [x[0] for x in hoi], ["/orders/G3", "/orders/G2", "/orders/G1"])
	la("chỉ chuyển chuyến huỷ, mang mã chuyến, là lượt máy", chuyen, [("WO-3", ("WO-3", "G3", True))])
	la("mới nhất trước, có trần", (loc["order_by"], loc["limit"]), ("creation desc", d.SOAT_TOI_DA))
	la("lọc đúng kênh, Đã gọi xe, có mã xe, trong hạn", (loc["filters"]["vgb_kenh"], loc["filters"]["vgb_tt_quay"],
		loc["filters"]["vgb_gsm_id"], loc["filters"]["creation"][0]), (d.KENH, d.TT_GOI_XE, ["is", "set"], ">="))
	la("một Error Log", len(loi), 1)
	hoi[:] = []
	t662._chay(ps, d.soat_tai_xe)
	la("lỗi lặp trong giờ không ghi thêm", len(loi), 1)
	ds[:] = []
	hoi[:] = []
	la("không có chuyến: 0, không hỏi GreenSM", (t662._chay(ps, d.soat_tai_xe), hoi), (0, []))


@ca("v727 Felix ý 2: Gọi xe thành công (Tìm tài xế mới) xoá dấu tài xế huỷ; dải chờ đếm đúng đơn Đã xác nhận có dấu huỷ; lịch mỗi phút đăng ký; tin Zalo khai trong danh mục, mốc là tin đơn giao mới, bản vá tích theo mốc và có trong patches.txt; cửa tai_xe_huy whitelist")
def _noi_day_727():
	import ast
	import sys
	import unittest.mock as um

	with um.patch.object(sys.modules["frappe.utils"], "get_url", lambda p="": "https://site" + p, create=True):
		from vagabond import kenh_zalo as kz

	d = _dq()
	src = io.open(os.path.join(GOI, "don_quay.py"), encoding="utf-8").read()
	fn = src[src.index("\ndef _goi_xe_trong_khoa("):src.index("\ndef gieo_khung_ma(")]
	dung("gọi xe xoá dấu huỷ", "O_TX_HUY: None" in fn)
	fn = src[src.index("\ndef dem_tx_huy("):src.index("\ndef _nguon_bill(")]
	dung("đếm Đã xác nhận có dấu huỷ", '"vgb_tt_quay": TT_XN' in fn and 'O_TX_HUY: ["is", "set"]' in fn)
	gmb = io.open(os.path.join(GOI, "goi_mon_ban.py"), encoding="utf-8").read()
	dung("dem_cho trả web_huy", '"web_huy": don_quay.dem_tx_huy(d["ma"])' in gmb)
	hk = io.open(os.path.join(GOI, "hooks.py"), encoding="utf-8").read()
	cay = ast.parse(hk)
	goi = [n for n in ast.walk(cay) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "append"
		and n.args and getattr(n.args[0], "value", "") == "vagabond.don_quay.soat_tai_xe"]
	dung("lịch mỗi phút", len(goi) == 1 and getattr(goi[0].func.value.args[0], "value", "") == "* * * * *")
	la("tin trong danh mục", (kz.TIN[d.MA_TIN_TX_HUY][0], kz.TIN[d.MA_TIN_TX_HUY][3], kz.TIN[d.MA_TIN_TX_HUY][4]),
		("Bán hàng, cửa hàng", "viec", "ban_hang"))
	la("mốc", kz.TIN_MOC[d.MA_TIN_TX_HUY], "bh_weborder_moi")
	import importlib

	vt = importlib.import_module("vagabond.patches.v727_tin_tai_xe_huy")
	la("bản vá tích đúng mã", vt.TIN_MOI, (d.MA_TIN_TX_HUY,))
	pt = io.open(os.path.join(os.path.dirname(GOI), "vagabond", "patches.txt"), encoding="utf-8").read()
	dung("bản vá có trong patches.txt", "vagabond.patches.v727_tin_tai_xe_huy" in pt)
	ptsrc = io.open(os.path.join(GOI, "patches", "v727_tin_tai_xe_huy.py"), encoding="utf-8").read()
	dung("bản vá không commit giữa lượt cập nhật", "commit" not in ptsrc.replace("Không commit", ""))
	ten = {f["fieldname"]: f for f in d.TRUONG_MOI[d.DT]}
	la("hai ô mới sau cước GreenSM", (ten[d.O_TX_HUY]["insert_after"], ten[d.O_GSM_CU]["insert_after"]), ("vgb_gsm_phi", d.O_TX_HUY))
	from vagabond import tin_xac_nhan_don as tx

	la("mục tin Zalo xác nhận đứng sau hai ô mới", tx.TRUONG_MOI[d.DT][0]["insert_after"], d.O_GSM_CU)


@ca("Codex #666 (H8 loại 4, 8): thẻ cũ của chuyến G1 bấm Tài xế báo huỷ sau khi máy đã thấy G1 huỷ và quầy đã gọi G2: báo màn cũ, KHÔNG gỡ G2, không báo nhóm; thiếu mã chuyến cũng không gỡ; thẻ đơn mang mã chuyến đang hiện")
def _codex666_man_cu_727():
	d = _dq()
	for gui in ("G1", "", None):
		vet = t662._Vet()
		r = t662._ban_ghi_xn(vgb_tt_quay=d.TT_GOI_XE, vgb_gsm_id="G2", vgb_gsm_link="https://x/g2")
		loi = ""
		try:
			t662._chay(_moi_truong_huy(vet, r), lambda: d.tai_xe_huy("DW-2611-00001", gui))
		except Exception as e:
			loi = str(e)
		dung("mã %r: báo đã gọi chuyến khác" % (gui,), "đã gọi chuyến xe khác" in loi)
		dung("mã %r: không ghi, không báo, vẫn nhả khoá" % (gui,), not any(isinstance(x, tuple) and x[0] in ("set", "bao") for x in vet.su)
			and vet.su[-1][0] == "nha")
	la("thẻ mang mã chuyến", d.the_don({"name": "WO-1", "vgb_tt_quay": d.TT_GOI_XE, "vgb_gsm_id": "G2"}, {})["gsm"], "G2")
