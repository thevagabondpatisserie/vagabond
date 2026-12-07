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
