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


def _quan(cacao_tong=1200, kem_lab=50):
	"""Quầy trống; Kho tổng có cacao bốn chai nguyên (chai 300, có phần lẻ thì máy lấy phần lẻ trước), Lab có kem. Mua giá 1.000 từ hôm kia."""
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


def _dem(w, *hd, diem=("SALES",)):
	"""Một lượt đêm. Quầy của ca khai ở điểm Sales nên cho phép điểm đó, thay cho District 1 thật."""
	_bat(M.O_TU)
	with patch.object(T, "DIEM_DUOC_CHUYEN", diem), patch.object(ksx, "KHO_GOC", w.tong), patch.object(T, "_kho_nguon", lambda: [w.tong, w.lab]):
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
	la("tồn Kho tổng, Lab", (_ton(w.cacao, w.tong), _ton(w.kem, w.lab)), (900.0, 44.0))
	la("tồn quầy còn phần dư của chai", (_ton(w.cacao, w.quay), _ton(w.kem, w.quay)), (280.0, 0.0))
	for p, tk, tien in ((pc[0], w.tk_tong, 300000.0), (pk[0], w.tk_lab, 6000.0)):
		gl = _gl("Stock Entry", p.name)
		la("Nợ kho quầy, Có kho xuất", (_so(gl, w.tk_quay), _so(gl, tk)), (tien, -tien))
		la("không chạm chi phí", {d.account for d in gl}, {w.tk_quay, tk})
	la("hoá đơn đủ", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	la("giá vốn vào 632 một lần", sum(_so(_gl("Stock Entry", b.name), w.tk632) for b in _bu(hd.name)), 26000.0)
	kq = _dem(w, hd)
	la("chạy lại không chuyển thêm", (kq["quay"]["phieu"], len(_phieu_chuyen(w.cacao)), _ton(w.cacao, w.tong)), ([], 1, 900.0))


@ca("v1230 món hết ở mọi kho không kéo món khác: cacao vẫn chuyển và trừ, kem chờ và nêu lý do; Lab có hàng thì đêm sau trừ nốt, không chuyển cacao lần nữa")
@_sach
def _mot_mon_het():
	w = _quan(kem_lab=0)
	hd = _ban(w, 2)
	kq = _dem(w, hd)
	la("kem còn thiếu 6", {k: v[0] for k, v in kq["quay"]["chua"].items()}, {(w.kem, w.quay): 6.0})
	la("hoá đơn trừ một phần", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu, _ton(w.cacao, w.quay)), (1, "Một phần", 280.0))
	_nhap_lui(w, w.kem, w.lab, 50, today(), gio="00:00:05")  # bench chạy sau nửa đêm thì 8 giờ sáng còn ở tương lai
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
	la("không chuyển cacao", (_phieu_chuyen(w.cacao), _ton(w.cacao, w.tong), _ton(w.cacao, w.quay)), ([], 1200.0, 500.0))
	la("kem vẫn chuyển, hoá đơn hết chờ", (_ton(w.kem, w.lab), hd.vgb_chua_tru_kho, kq["quay"]["chua"]), (44.0, 0, {}))


@ca("v1230 Kho tổng kiểm kê SAU khi quầy lấy hàng: phiếu chuyển ghi trước lần đếm, số đếm 900 giữ nguyên, chênh lệch kiểm kê co từ thiếu 300 về 0; ghi sau thì Kho tổng còn 600 là sai")
@_sach
def _tong_da_dem():
	from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _chay_lai_gia_von, _lech_dem
	w = _quan()
	w.nvl = w.c1 = w.c2 = w.tp = w.cacao
	hd = _ban(w, 2, "00:00:10")
	sr = _dem_kho(w, w.tong, w.cacao, 900, today(), "00:00:20")
	la("lúc đếm thiếu một chai", _lech_dem(sr, w.cacao), -300.0)
	kq = _dem(w, hd)
	la("chuyển một chai, không món chờ", ([float(p.sl) for p in _phieu_chuyen(w.cacao)], kq["quay"]["chua"]), ([300.0], {}))
	se = frappe.get_doc("Stock Entry", _phieu_chuyen(w.cacao)[0].name)
	la("ghi một giây trước lần đếm", (str(se.posting_date), str(se.posting_time).split(".")[0].zfill(8)), (today(), "00:00:19"))
	_chay_lai_gia_von(w)
	la("số đếm giữ nguyên", _ton(w.cacao, w.tong), 900.0)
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
	la("vẫn đúng một chai", _ton(w.cacao, w.tong), 900.0)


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
	la("cacao vẫn chuyển, kem đứng yên", (_ton(w.cacao, w.tong), _ton(w.kem, w.tong)), (900.0, 50.0))
	la("đúng một phiếu mới", frappe.db.count("Stock Entry", {"to_warehouse": w.quay}) - mau, 1)
	la("hoá đơn trừ một phần", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (1, "Một phần"))
	from vagabond.nhat_ky_dong_bo import DT
	nk = frappe.get_all(DT, filters={"nhip": M.NHIP, "doi_tuong": "Nguyen lieu", "ten_doi_tuong": w.kem}, fields=["ghi_chu", "gia_tri_moi"])
	la("nhật ký", [(r.ghi_chu, float(r.gia_tri_moi)) for r in nk], [("Ca kiểm: kem bị từ chối", 6.0)])
	r = M.cho_bao_cao(today(), today())
	dung("không lẫn vào danh sách bánh chưa ghi", w.kem not in {x["ma"] for x in r["chua"]})


def _dem_khop(kho, ma, sl, gio):
	"""Phiếu kiểm kê đã ghi sổ mà món đếm khớp: ERPNext không có dòng điều chỉnh nào (kiem_ke._ghi_so)."""
	d = frappe.get_doc({"doctype": "Phieu Kiem Ke", "kho": kho, "ngay_kiem": today(), "pham_vi": "Tất cả", "trang_thai": "Đang kiểm",
		"items": [{"item_code": ma, "item_name": ma, "dvt": "Gram", "so_luong": sl, "da_dem": 1}]})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Phieu Kiem Ke", d.name))
	frappe.db.set_value("Phieu Kiem Ke", d.name, {"trang_thai": "Đã ghi sổ", "vgb_chup_luc": "%s %s" % (today(), gio)}, update_modified=False)


@ca("v1230 CỔNG CHẶN Kho tổng đếm khớp 1200 sau lúc bán (không có dòng điều chỉnh): không chuyển cacao, số đếm giữ nguyên, nêu lý do; kem vẫn chuyển (Codex #1257)")
@_sach
def _tong_dem_khop():
	w = _quan()
	hd = _ban(w, 2, "00:00:10")
	_dem_khop(w.tong, w.cacao, 1200, "00:00:20")
	kq = _dem(w, hd)
	la("cacao đứng yên", (_phieu_chuyen(w.cacao), _ton(w.cacao, w.tong)), ([], 1200.0))
	la("lý do", kq["quay"]["chua"], {(w.cacao, w.quay): (20.0, T.LD_KHOP)})
	la("kem vẫn chuyển", (_ton(w.kem, w.lab), hd.vgb_chua_tru_kho), (44.0, 1))


@ca("v1230 CỔNG CHẶN điểm bán chưa được duyệt: đúng District 1 mới tự chuyển, quầy khác không có phiếu nào, hoá đơn chờ như cũ (Codex #1257)")
@_sach
def _diem_chua_duyet():
	la("chỉ District 1", T.DIEM_DUOC_CHUYEN, ("TCV",))
	w = _quan()
	hd = _ban(w, 2)
	kq = _dem(w, hd, diem=T.DIEM_DUOC_CHUYEN)
	la("không chuyển gì", (kq["quay"], _ton(w.cacao, w.tong), _ton(w.kem, w.lab), hd.vgb_chua_tru_kho), ({"phieu": [], "chua": {}}, 1200.0, 50.0, 1))


def _dung_quay(viec):
	"""Chạy `viec` khi ô Dừng tự chuyển nguyên liệu về quầy đang tích, rồi trả ô về như cũ."""
	cu = hk._moc(M.O_DUNG_QUAY)
	try:
		_bat(M.O_DUNG_QUAY, 1)
		return viec()
	finally:
		frappe.db.set_single_value("Vagabond Settings", M.O_DUNG_QUAY, int(cu or 0))
		frappe.clear_document_cache("Vagabond Settings")


@ca("v1230 CỔNG CHẶN tích ô Dừng tự chuyển nguyên liệu về quầy: quầy không có phiếu chuyển nào, hoá đơn chờ như cũ; bỏ tích thì đêm sau chuyển, trừ đủ")
@_sach
def _dung_rieng_quay():
	w = _quan()
	hd = _ban(w, 2)
	kq = _dung_quay(lambda: _dem(w, hd))
	la("không chuyển gì", (kq["quay"], _phieu_chuyen(w.cacao), _phieu_chuyen(w.kem), _ton(w.cacao, w.tong), hd.vgb_chua_tru_kho),
		({"phieu": [], "chua": {}}, [], [], 1200.0, 1))
	kq = _dem(w, hd)
	la("bỏ tích thì chuyển", (len(kq["quay"]["phieu"]), hd.vgb_chua_tru_kho, _ton(w.cacao, w.tong)), (2, 0, 900.0))


@ca("v1230 tích ô Dừng tự chuyển nguyên liệu về quầy: bếp vẫn ghi đủ hai bánh, vẫn lấy một chai từ Kho tổng")
@_sach_may
def _dung_quay_bep_van_chay():
	from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _dem_bu
	w, hd = _bep_hom_qua()
	kq = _dung_quay(lambda: _dem_bu(w, hd, tong=w.tong))
	la("ghi đủ 2: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 2.0})
	la("Kho tổng đi một chai", (_ton(w.nvl, w.tong), _ton(w.nvl, w.bep)), (701.0, 40.0))


@ca("v1230 CỔNG CHẶN bill quầy trước ngày trừ theo công thức: máy ghi cho bếp bật sớm hơn cũng không chuyển cho bill đó, chỉ chuyển cho bill từ ngày bật")
@_sach
def _truoc_ngay_bat():
	w = _quan()
	qua = add_days(today(), -1)
	_bat(hk.O_BAN_TU, add_days(today(), -5))
	cu = _hoa_don(w.ct, w.ly, 5)
	cu.update({"set_posting_time": 1, "posting_date": qua, "due_date": qua, "posting_time": "10:00:00"})
	cu.save()
	cu = _ghi_so(cu)
	hd = _ban(w, 2)
	_bat(M.O_TU, add_days(today(), -5))
	with patch.object(T, "DIEM_DUOC_CHUYEN", ("SALES",)), patch.object(ksx, "KHO_GOC", w.tong), patch.object(T, "_kho_nguon", lambda: [w.tong, w.lab]):
		kq = M.chay(chi_hd=[cu.name, hd.name], dem={}, commit=False)
	hd.reload()
	la("chỉ kem của 2 ly hôm nay", (_ton(w.kem, w.lab), kq["quay"]["chua"], hd.vgb_chua_tru_kho), (44.0, {}, 0))
	la("bill hôm qua không có phiếu trừ", _bu(cu.name), [])


def _bep_hom_qua():
	"""Bếp còn 400, thiếu 260 cho hai bánh bán hôm qua 10:00; Kho tổng 1000 (chai 300) đếm lúc 18:00 cùng ngày."""
	from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _dung
	from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _ban_hom_qua
	w = _dung(nvl=1, tong=1)
	_khai_chai(w.nvl)
	truoc = add_days(today(), -3)
	_nhap_lui(w, w.nvl, w.bep, 399, truoc)
	_nhap_lui(w, w.nvl, w.tong, 1000, truoc)
	hd = _ban_hom_qua(w, 2)
	return w, hd


@ca("v1230 CỔNG CHẶN bếp lấy một chai rồi Kho tổng mới đếm còn 700: phiếu chuyển ghi trước lần đếm, Kho tổng không bị trừ lần hai, thiếu 300 của lần đếm về 0, bánh ghi đủ, 621 đúng 660.000")
@_sach_may
def _bep_tong_da_dem():
	from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _phieu_may
	from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _chay_lai_gia_von, _dem_bu, _lech_dem
	w, hd = _bep_hom_qua()
	qua = add_days(today(), -1)
	sr = _dem_kho(w, w.tong, w.nvl, 700, qua, "18:00:00")
	la("lúc đếm thiếu một chai", _lech_dem(sr, w.nvl), -300.0)
	kq = _dem_bu(w, hd, tong=w.tong)
	la("ghi đủ 2: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 2.0})
	may = [p for p in _phieu_chuyen(w.nvl) if p.may]
	la("một chai, ghi trước lần đếm", [(float(p.sl), *[str(x) for x in frappe.db.get_value("Stock Entry", p.name, ["posting_date", "posting_time"])]) for p in may],
		[(300.0, qua, "17:59:59")])
	_chay_lai_gia_von(w)
	la("Kho tổng 700 đếm được + 1 về hôm nay; bếp 400 + 300 - 660", (_ton(w.nvl, w.tong), _ton(w.nvl, w.bep)), (701.0, 40.0))
	la("lần đếm hết thiếu", _lech_dem(sr, w.nvl), 0.0)
	la("bánh ghi giờ này", str(frappe.db.get_value("Stock Entry", _phieu_may(w.tp)[0], "posting_date")), today())
	la("giá thành hai bánh", _so(_gl("Stock Entry", _phieu_may(w.tp)[0]), w.tk_tp), 660000.0)


@ca("v1230 CỔNG CHẶN bếp thiếu mà Kho tổng đếm khớp sổ sau lúc bán: không chuyển; tồn bếp đủ một bánh thì ghi một, bánh kia chờ và nêu lý do")
@_sach_may
def _bep_tong_khop():
	from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _so_lenh
	from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _dem_bu
	w, hd = _bep_hom_qua()
	_dem_khop(w.tong, w.nvl, 1001, "00:00:01")
	kq = _dem_bu(w, hd, tong=w.tong)
	la("một bánh vừa đủ tồn bếp, một bánh chờ", kq.get("da"), {(w.tp, w.kho_tp): 1.0})
	dung("lý do: %r" % kq["chua"], T.LD_KHOP in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])
	la("Kho tổng giữ nguyên, một lệnh", (_ton(w.nvl, w.tong), _so_lenh(w)[0]), (1001.0, 1))


# Mọi ca đọc, ghi Cài đặt RIÊNG, không chạm Cài đặt của site thử (loại 15).
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
