"""v1230 chạy thật trong điểm lưu: lượt đêm chuyển nguyên liệu món pha tại quầy về kho quầy (anh Việt 30/12/2026).

Món nước giả của v877: một ly lấy 10 "cacao" và 3 "kem". Quầy, Kho tổng, Lab là kho riêng của ca, mỗi kho một
tài khoản để sổ cái phải thể hiện chuyển kho. Cổng kế toán H10.5: phiếu chuyển Nợ kho quầy / Có kho xuất, không
chạm chi phí; giá vốn chỉ vào 632 một lần qua phiếu xuất dùng của hoá đơn. Không đọc kho, hoá đơn thật.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import diem_ban
from vagabond import hach_toan_kho as hk
from vagabond import kho_san_xuat as ksx
from vagabond import may_ghi_sx as M
from vagabond import tu_chuyen_nvl as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import vao_nhom_nl
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _bat, _gl, _hoa_don, _nen, _so
from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _sach_may
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _bu, _ton
from vagabond.khung.kiem_that.thu_tru_nvl_cong_thuc_877 import _dung_mon, _ghi_so, _sach_ct
from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import CHAI, _dem_kho, _khai_chai, _nhap_lui, _phieu_chuyen, _phieu_xin


def _sach(ham):
	return _sach_may(_sach_ct(ham))


def _quan(cacao_tong=1000, kem_lab=50):
	"""Quầy trống; Kho tổng có cacao (chai 300), Lab có kem. Mua giá 1.000 từ hôm kia."""
	ct, _kho, tk621, tk154, tk632 = _nen("KT1230-")
	w = frappe._dict(cty=ct, ct=ct, tk632=tk632)
	w.quay, w.tk_quay = _kho_rieng(ct, "1230-QUAY")
	w.tong, w.tk_tong = _kho_rieng(ct, "1230-TONG")
	w.lab, w.tk_lab = _kho_rieng(ct, "1230-LAB")
	cfg = diem_ban.ds()
	for d in cfg:
		if not d["quay"]:
			d["kho_tang"] = w.quay
	frappe.db.set_single_value("Vagabond Settings", diem_ban.TRUONG, json.dumps(cfg, ensure_ascii=False))
	_bat(hk.O_CT_TU)
	w.ly, w.cacao, w.kem, _nuoc, _foam = _dung_mon(ct, w.quay)
	vao_nhom_nl(w.cacao, w.kem)
	for m in (w.cacao, w.kem):
		frappe.clear_document_cache("Item", m)
	_khai_chai(w.cacao)
	for ma, kho, sl in ((w.cacao, w.tong, cacao_tong), (w.kem, w.lab, kem_lab)):
		if sl:
			_nhap_lui(w, ma, kho, sl, add_days(today(), -2))
	return w


def _ban(w, sl, gio=None):
	hd = _hoa_don(w.ct, w.ly, sl)
	if gio:
		hd.set_posting_time, hd.posting_time = 1, gio
		hd.save()
	hd = _ghi_so(hd)
	la("bán lúc quầy chưa có hàng trên sổ: chưa trừ kho", (hd.docstatus, hd.vgb_chua_tru_kho), (1, 1))
	return hd


def _dem(w, *hd):
	_bat(M.O_TU)
	with patch.object(ksx, "KHO_GOC", w.tong), patch.object(T, "_kho_nguon", lambda: [w.tong, w.lab]):
		kq = M.chay(chi_hd=[h.name for h in hd], dem={}, commit=False)
	for h in hd:
		h.reload()
	return kq


@ca("v1230 bán 2 ly khi quầy trống: cacao đi nguyên chai 300 từ Kho tổng, kem đúng 6 từ Lab, Nợ kho quầy / Có kho xuất, hoá đơn trừ đủ, Nợ 632 đúng 26.000; chạy lại không chuyển thêm")
@_sach
def _tron_chuoi():
	w = _quan()
	hd = _ban(w, 2)
	kq = _dem(w, hd)
	la("không món nào chờ", (kq["quay"]["chua"], len(kq["quay"]["phieu"]), kq["chua"]), ({}, 2, {}))
	pc, pk = _phieu_chuyen(w.cacao), _phieu_chuyen(w.kem)
	la("một chai cacao, 6 kem, mang dấu máy", [(float(p.sl), p.may) for p in pc + pk], [(float(CHAI), 1), (6.0, 1)])
	la("tồn Kho tổng, Lab", (_ton(w.cacao, w.tong), _ton(w.kem, w.lab)), (700.0, 44.0))
	la("tồn quầy còn phần dư của chai", (_ton(w.cacao, w.quay), _ton(w.kem, w.quay)), (280.0, 0.0))
	for p, tk, tien in ((pc[0], w.tk_tong, 300000.0), (pk[0], w.tk_lab, 6000.0)):
		gl = _gl("Stock Entry", p.name)
		la("Nợ kho quầy, Có kho xuất", (_so(gl, w.tk_quay), _so(gl, tk)), (tien, -tien))
		la("không chạm chi phí", {d.account for d in gl}, {w.tk_quay, tk})
	la("hoá đơn đủ", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	la("giá vốn vào 632 một lần", sum(_so(_gl("Stock Entry", b.name), w.tk632) for b in _bu(hd.name)), 26000.0)
	kq = _dem(w, hd)
	la("chạy lại không chuyển thêm", (kq["quay"]["phieu"], len(_phieu_chuyen(w.cacao)), _ton(w.cacao, w.tong)), ([], 1, 700.0))


@ca("v1230 món hết ở mọi kho không kéo món khác: cacao vẫn chuyển và trừ, kem chờ và nêu lý do; Lab có hàng thì đêm sau trừ nốt, không chuyển cacao lần nữa")
@_sach
def _mot_mon_het():
	w = _quan(kem_lab=0)
	hd = _ban(w, 2)
	kq = _dem(w, hd)
	la("kem còn thiếu 6", {k: v[0] for k, v in kq["quay"]["chua"].items()}, {(w.kem, w.quay): 6.0})
	la("hoá đơn trừ một phần", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu, _ton(w.cacao, w.quay)), (1, "Một phần", 280.0))
	_nhap_lui(w, w.kem, w.lab, 50, today())
	kq = _dem(w, hd)
	la("đêm sau đủ", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu, kq["quay"]["chua"]), (0, "Đủ", {}))
	la("cacao vẫn một chai, kem 6", (len(_phieu_chuyen(w.cacao)), _ton(w.kem, w.lab)), (1, 44.0))


@ca("v1230 CỔNG CHẶN quầy đã kiểm kê sau lúc bán: số đếm đã gồm phần đã dùng nên không chuyển, không trừ món đó; món chưa đếm vẫn chuyển")
@_sach
def _quay_da_dem():
	w = _quan()
	hd = _ban(w, 2, "00:00:10")
	_dem_kho(w, w.quay, w.cacao, 500, today(), "00:00:20")
	kq = _dem(w, hd)
	la("không chuyển cacao", (_phieu_chuyen(w.cacao), _ton(w.cacao, w.tong), _ton(w.cacao, w.quay)), ([], 1000.0, 500.0))
	la("kem vẫn chuyển, hoá đơn hết chờ", (_ton(w.kem, w.lab), hd.vgb_chua_tru_kho, kq["quay"]["chua"]), (44.0, 0, {}))


@ca("v1230 Kho tổng kiểm kê SAU khi quầy lấy hàng: phiếu chuyển ghi trước lần đếm, số đếm 700 giữ nguyên, chênh lệch kiểm kê co từ thiếu 300 về 0; ghi sau thì Kho tổng còn 400 là sai")
@_sach
def _tong_da_dem():
	from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _chay_lai_gia_von, _lech_dem
	w = _quan()
	w.nvl = w.c1 = w.c2 = w.tp = w.cacao
	hd = _ban(w, 2, "00:00:10")
	sr = _dem_kho(w, w.tong, w.cacao, 700, today(), "00:00:20")
	la("lúc đếm thiếu một chai", _lech_dem(sr, w.cacao), -300.0)
	kq = _dem(w, hd)
	la("chuyển một chai, không món chờ", ([float(p.sl) for p in _phieu_chuyen(w.cacao)], kq["quay"]["chua"]), ([300.0], {}))
	se = frappe.get_doc("Stock Entry", _phieu_chuyen(w.cacao)[0].name)
	la("ghi một giây trước lần đếm", (str(se.posting_date), str(se.posting_time).split(".")[0].zfill(8)), (today(), "00:00:19"))
	_chay_lai_gia_von(w)
	la("số đếm giữ nguyên", _ton(w.cacao, w.tong), 700.0)
	la("chênh lệch kiểm kê về 0", _lech_dem(sr, w.cacao), 0.0)
	la("quầy nhận chai, trừ 20", (_ton(w.cacao, w.quay), hd.vgb_chua_tru_kho), (280.0, 0))


@ca("v1230 quầy đang có phiếu xin Kho tổng 100: chai máy chuyển nối vào phiếu đó, kho không giao lần hai")
@_sach
def _phieu_xin_cho():
	w = _quan()
	mr = _phieu_xin(frappe._dict(cty=w.cty, nvl=w.cacao, bep=w.quay), w.tong, 100)
	hd = _ban(w, 2)
	_dem(w, hd)
	mr.reload()
	la("phiếu xin xong", (float(mr.per_ordered), mr.status), (100.0, "Transferred"))
	la("vẫn đúng một chai", _ton(w.cacao, w.tong), 700.0)


@ca("v1230 một món bị ERPNext từ chối thì lùi riêng món đó: món kia vẫn chuyển, không để lại phiếu dở, lý do vào nhật ký")
@_sach
def _mot_mon_hong():
	from vagabond import xuat_kho
	w = _quan(kem_lab=0)
	_nhap_lui(w, w.kem, w.tong, 50, add_days(today(), -2))
	hd = _ban(w, 2)
	goc, mau = xuat_kho.lap_phieu_chuyen, frappe.db.count("Stock Entry", {"to_warehouse": w.quay})

	def hong(tu, den, sach, *a, **k):
		ten = goc(tu, den, sach, *a, **k)
		if any(x["ma"] == w.kem for x in sach):
			frappe.throw("Ca kiểm: kem bị từ chối")
		return ten
	with patch.object(xuat_kho, "lap_phieu_chuyen", hong), patch.object(T, "_quy_cach_cua", lambda cac: {m: CHAI for m in cac}):
		kq = _dem(w, hd)
	la("chỉ kem hỏng", {k: v[1] for k, v in kq["quay"]["chua"].items()}, {(w.kem, w.quay): "Ca kiểm: kem bị từ chối"})
	la("cacao vẫn chuyển, kem đứng yên", (_ton(w.cacao, w.tong), _ton(w.kem, w.tong)), (700.0, 50.0))
	la("đúng một phiếu mới", frappe.db.count("Stock Entry", {"to_warehouse": w.quay}) - mau, 1)
	la("hoá đơn trừ một phần", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (1, "Một phần"))
	from vagabond.nhat_ky_dong_bo import DT
	nk = frappe.get_all(DT, filters={"nhip": M.NHIP, "doi_tuong": "Nguyen lieu", "ten_doi_tuong": w.kem}, fields=["ghi_chu", "gia_tri_moi"])
	la("nhật ký", [(r.ghi_chu, float(r.gia_tri_moi)) for r in nk], [("Ca kiểm: kem bị từ chối", 6.0)])
	r = M.cho_bao_cao(today(), today())
	dung("không lẫn vào danh sách bánh chưa ghi", w.kem not in {x["ma"] for x in r["chua"]})


# Mọi ca đọc, ghi Cài đặt RIÊNG, không chạm Cài đặt của site thử (loại 15).
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
