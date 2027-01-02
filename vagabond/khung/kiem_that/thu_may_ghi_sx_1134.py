"""v1134 chạy thật trong điểm lưu: máy tự ghi sản xuất mỗi đêm (anh Việt chọn 28/12/2026).

Dựng đúng chuỗi thật: quầy bán bánh khi kho điểm bán chưa có, hoá đơn ghi sổ "Chưa trừ
kho"; lượt đêm lập lệnh, làm bán thành phẩm còn thiếu, nhập bánh vào kho điểm bán, rồi
trừ kho hoá đơn. Cổng kế toán H10.5: đối chiếu số tiền, chiều Nợ/Có, tài khoản 621, 154,
632, kho. Mọi mã, kho, công thức, hoá đơn, số Kiểm bánh là của ca (chi_hd, dem), không
commit, không đọc bản ghi khác.

Bánh ổ cần 2 bánh khuôn C2 + 30 NVL; C2 cần 1 ruột C1 + 100 NVL; C1 cần 50 NVL: một bánh
ổ ăn 330 NVL giá 1.000.
"""
import functools
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import diem_ban
from vagabond import hach_toan_kho as hk
from vagabond import may_ghi_sx as M
from vagabond import tru_kho_bu as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _bat, _gl, _hoa_don, _luu, _nen, _sach, _so
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _bu, _nhap, _ton
from vagabond.khung.kiem_that.thu_tu_lam_cap_duoi_648 import _the_gioi


def _tat_may():
	frappe.db.sql("delete from `tabSingles` where doctype=%s and field=%s", ("Vagabond Settings", M.O_TU))
	frappe.clear_document_cache("Vagabond Settings")
	frappe.clear_cache(doctype="Vagabond Settings")
	la("đã tắt máy tự ghi", M.moc(), None)


def _sach_may(ham):
	@functools.wraps(ham)
	def boc():
		try:
			return ham()
		finally:
			_tat_may()
	return _sach(boc)


def _dung(nvl=1000, theo_lo=0, tong=0):
	"""Tiệm của ca: kho điểm bán Sales, kho bếp có `nvl` nguyên liệu, công thức ba cấp."""
	ct, _kho, tk621, tk154, tk632 = _nen("KT1134-")
	w = _the_gioi(nvl_bep=nvl, nvl_tong=tong)
	cfg = diem_ban.ds()
	for d in cfg:
		if not d["quay"]:
			d["kho_tang"] = w.kho_tp
	frappe.db.set_single_value("Vagabond Settings", diem_ban.TRUONG, json.dumps(cfg, ensure_ascii=False))
	goc = frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ["in", ["", None]]}, "name") or "All Item Groups"
	nhom = _luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "KT1134 banh " + frappe.generate_hash(length=8),
		"parent_item_group": goc, "is_group": 0})).name
	doi = {"item_group": nhom}
	if theo_lo:
		doi.update(has_batch_no=1, create_new_batch=1, shelf_life_in_days=3)
	frappe.db.set_value("Item", w.tp, doi, update_modified=False)
	frappe.clear_document_cache("Item", w.tp)
	# Kho nguyên liệu của ca: công thức ghi kho nguồn (bench không có bếp phụ trách của món).
	frappe.db.set_value("BOM", w.cha.name, "default_source_warehouse", w.bep, update_modified=False)
	w.update(ct=ct, tk621=tk621, tk154=tk154, tk632=tk632)
	return w


def _ban(w, sl, ngay=None):
	hd = _hoa_don(w.ct, w.tp, sl)
	if ngay:
		hd.set_posting_time = 1
		hd.posting_date, hd.due_date = ngay, ngay
		hd.save()
	hd.submit()
	hd.reload()
	la("bán lúc chưa có bánh: chưa trừ kho", (hd.docstatus, hd.vgb_chua_tru_kho), (1, 1))
	return hd


def _phieu_may(ma):
	"""Phiếu sản xuất máy ghi của một mã, cũ trước."""
	return frappe.db.sql_list("""select s.name from `tabStock Entry` s join `tabStock Entry Detail` d on d.parent = s.name
		where s.docstatus = 1 and s.vgb_may_ghi_sx = 1 and d.is_finished_item = 1 and d.item_code = %s
		order by s.creation""", (ma,))


def _so_lenh(w):
	return [frappe.db.count("Work Order", {"production_item": m, "docstatus": 1}) for m in (w.tp, w.c2, w.c1)]


@ca("v1134 bán 2, Kiểm bánh ghi bếp làm 3: máy làm 3 bánh cả ba cấp, Nợ 621 / Có kho 990.000, Nợ kho / Có 154 đúng giá, trừ hoá đơn Nợ 632 660.000, còn 1 bánh; chạy lại không ghi thêm")
@_sach_may
def _tron_chuoi():
	w = _dung()
	hd = _ban(w, 2)
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[hd.name], dem={w.tp: 3}, commit=False)
	la("đã ghi", (kq.get("da"), kq.get("chua"), kq.get("hd")), ({(w.tp, w.kho_tp): 3.0}, {}, 1))
	la("nguyên liệu còn 1000 - 3x330", _ton(w.nvl, w.bep), 10.0)
	la("ruột, bánh khuôn làm bao nhiêu dùng hết", (_ton(w.c1, w.bep), _ton(w.c2, w.bep)), (0.0, 0.0))
	la("còn 1 bánh chưa bán", _ton(w.tp, w.kho_tp), 1.0)
	phieu = [(m, _phieu_may(m)) for m in (w.c1, w.c2, w.tp)]
	la("mỗi món một phiếu máy ghi", [len(p) for _, p in phieu], [1, 1, 1])
	tong_621_nvl = 0
	for ma, p in phieu:
		gl = _gl("Stock Entry", p[0])
		sle = frappe.get_all("Stock Ledger Entry", filters={"voucher_no": p[0], "is_cancelled": 0},
			fields=["item_code", "stock_value_difference"])
		vao = round(sum(x.stock_value_difference for x in sle if x.item_code == ma), 2)
		ra = -round(sum(x.stock_value_difference for x in sle if x.item_code != ma), 2)
		la("%s: Nợ 621 bằng nguyên liệu xuất" % ma, _so(gl, w.tk621), ra)
		la("%s: Có 154 bằng bánh nhập" % ma, _so(gl, w.tk154), -vao)
		la("%s: sổ cái cân" % ma, round(sum(d.debit - d.credit for d in gl), 2), 0)
		tong_621_nvl -= sum(x.stock_value_difference for x in sle if x.item_code == w.nvl)
	la("nguyên liệu thô vào giá thành", round(tong_621_nvl, 2), 990000.0)
	gl = _gl("Stock Entry", phieu[2][1][0])
	la("Nợ kho điểm bán đúng giá ba bánh", _so(gl, w.tk_tp), 990000.0)
	hd.reload()
	la("hoá đơn đã trừ đủ", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	bu = _bu(hd.name)
	la("một phiếu xuất cho hoá đơn", len(bu), 1)
	gl = _gl("Stock Entry", bu[0].name)
	la("Nợ 632, Có kho điểm bán", (_so(gl, w.tk632), _so(gl, w.tk_tp)), (660000.0, -660000.0))
	truoc = _so_lenh(w)
	kq = M.chay(chi_hd=[hd.name], dem={w.tp: 3}, commit=False)
	la("chạy lại cùng đêm: không ghi gì", (kq.get("da"), kq.get("chua"), _so_lenh(w)), ({}, {}, truoc))
	se = frappe.get_doc("Stock Entry", phieu[2][1][0])
	dung("phiếu nói rõ máy ghi", "Máy tự ghi đêm" in (se.remarks or ""))


@ca("v1391 bánh tính theo Món (không bật số nguyên), kho bếp đủ 1 trong 3: máy ghi đúng 1 bánh trọn, không thử 1,5 cái, còn 2 nêu lý do thiếu nguyên liệu")
@_sach_may
def _dem_theo_mon():
	w = _dung(nvl=400)
	mon = _luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT1388 " + frappe.generate_hash(length=6), "must_be_whole_number": 0})).name
	frappe.db.set_value("Item", w.tp, "stock_uom", mon, update_modified=False)
	frappe.db.set_value("BOM", w.cha.name, "uom", mon, update_modified=False)
	frappe.clear_document_cache("Item", w.tp)
	frappe.clear_document_cache("BOM", w.cha.name)
	hd = _ban(w, 3)
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False)
	k = (w.tp, w.kho_tp)
	la("ghi được đúng 1: %r" % kq.get("chua"), kq.get("da"), {k: 1.0})
	la("còn 2 chưa ghi", (kq["chua"].get(k) or {}).get("so"), 2.0)
	dung("lý do là thiếu nguyên liệu: %r" % kq["chua"], "chưa đủ nguyên liệu" in kq["chua"][k]["ly_do"] and "phân số" not in kq["chua"][k]["ly_do"])
	la("lệnh ghi đúng đơn vị của món", frappe.db.get_value("Work Order", {"production_item": w.tp, "docstatus": 1}, "stock_uom"), mon)
	la("nguyên liệu còn 400 - 330", _ton(w.nvl, w.bep), 70.0)
	gl = _gl("Stock Entry", _phieu_may(w.tp)[0])
	la("Nợ kho điểm bán, Có 154 đúng giá một bánh", (_so(gl, w.tk_tp), _so(gl, w.tk154)), (330000.0, -330000.0))


@ca("v1134 kho bếp chỉ đủ một bánh: máy ghi 1, phần thiếu nêu lý do, không để lại lệnh dở; hoá đơn trừ một phần")
@_sach_may
def _thieu_nvl():
	w = _dung(nvl=400)
	hd = _ban(w, 2)
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False)
	k = (w.tp, w.kho_tp)
	la("ghi được 1", kq.get("da"), {k: 1.0})
	la("còn 1 chưa ghi", (kq["chua"].get(k) or {}).get("so"), 1.0)
	dung("lý do là thiếu nguyên liệu: %r" % kq["chua"], "chưa đủ nguyên liệu" in ((kq["chua"].get(k) or {}).get("ly_do") or ""))
	la("mỗi cấp đúng một lệnh", _so_lenh(w), [1, 1, 1])
	la("nguyên liệu còn 400 - 330", _ton(w.nvl, w.bep), 70.0)
	hd.reload()
	la("hoá đơn trừ một phần", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (1, "Một phần"))
	# Bản tin thứ Hai và BC18 đọc đúng hai phần này.
	r = M.cho_bao_cao(today(), today())
	la("báo cáo: đã ghi", [(x["ma"], float(x["sl"])) for x in r["da"] if x["ma"] == w.tp], [(w.tp, 1.0)])
	la("báo cáo: chưa ghi", [(x["ma"], x["sl"]) for x in r["chua"] if x["ma"] == w.tp], [(w.tp, 1.0)])
	# Chạy lại trong ngày: vẫn thiếu thì báo cáo không cộng đôi.
	M.chay(chi_hd=[hd.name], dem={}, commit=False)
	r = M.cho_bao_cao(today(), today())
	la("chạy lại vẫn thiếu: vẫn báo 1", [(x["ma"], x["sl"]) for x in r["chua"] if x["ma"] == w.tp], [(w.tp, 1.0)])
	from vagabond import tin_hao_hut as th
	d = th._doc_du_lieu(today(), today())
	dung("BC18 có dòng máy chưa ghi đủ", any(x["muc"] == th.MUC_MAY for x in th.dong_bao_cao(d, today())))
	dung("bánh máy ghi không bị nhắc thiếu lệnh", w.tp in d["da_lam"])
	la("phiếu máy ghi không bị xét là bếp không cân", [x for x in d["phieu"] if x["kho"] in (w.kho_tp, w.bep)], [])
	# Nhập đủ nguyên liệu rồi chạy lại: hết thiếu, lỗi của lượt trước không còn trong báo cáo.
	_nhap(w.ct, w.bep, w.nvl, 260)
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False)
	la("ghi nốt 1: %r" % kq.get("chua"), kq.get("da"), {k: 1.0})
	r = M.cho_bao_cao(today(), today())
	la("báo cáo hết dòng thiếu", [x for x in r["chua"] if x["ma"] == w.tp], [])
	la("báo cáo: đã ghi 2", [float(x["sl"]) for x in r["da"] if x["ma"] == w.tp], [2.0])


@ca("v1134 chưa đặt ngày thì không ghi gì; đặt rồi thì hoá đơn trước ngày đó không được làm bù, không lấy bánh máy ghi; bấm tay vẫn trừ")
@_sach_may
def _ngay_bat():
	w = _dung()
	hom_qua = add_days(today(), -1)
	_bat(hk.O_BAN_TU, hom_qua)
	cu = _ban(w, 1, hom_qua)
	moi = _ban(w, 1)
	la("tắt", M.chay(chi_hd=[cu.name, moi.name], dem={w.tp: 9}, commit=False), {"tat": 1})
	la("không lệnh nào", _so_lenh(w), [0, 0, 0])
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[cu.name, moi.name], dem={w.tp: 2}, commit=False)
	la("chỉ làm cho tờ hôm nay và phần dư", kq.get("da"), {(w.tp, w.kho_tp): 2.0})
	# Chỉ hai tờ của ca (loại 15): lọc kết quả _hd_cho thật, không đụng tờ khác trên site thử.
	goc, cua_ca = tb._hd_cho, {cu.name, moi.name}
	with patch.object(tb, "_hd_cho", lambda *a, **k: [t for t in goc(*a, **k) if t in cua_ca]):
		tb.tru_bu_kho(kho=w.kho_tp)
	cu.reload()
	moi.reload()
	la("tờ hôm nay đủ, tờ hôm qua không lấy bánh dư", (moi.vgb_chua_tru_kho, cu.vgb_chua_tru_kho, _ton(w.tp, w.kho_tp)), (0, 1, 1.0))
	tb.tru_bu(cu.name, nguon="kiem that", tay=True)
	cu.reload()
	la("kế toán bấm tay thì trừ", (cu.vgb_chua_tru_kho, _ton(w.tp, w.kho_tp)), (0, 0.0))


@ca("v1134 bánh còn ở kho bếp thì không làm thêm mà báo thiếu phiếu chuyển; có lệnh đang mở thì để bếp hoàn tất; xem trước không ghi gì")
@_sach_may
def _khong_lam_thua():
	w = _dung()
	_nhap(w.ct, w.bep, w.tp, 5)
	hd = _ban(w, 2)
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False)
	la("không ghi", kq.get("da"), {})
	la("lý do", kq["chua"], {(w.tp, w.kho_tp): {"so": 2.0, "ly_do": M.LD_CHUYEN}})
	la("không lệnh", _so_lenh(w), [0, 0, 0])
	hd2 = _ban(w, 9)  # bếp còn 5, thiếu thật 4
	from vagabond.khung.kiem_that.thu_tu_lam_cap_duoi_648 import _lenh_nhu_app
	_lenh_nhu_app(w.cty, w.tp, w.cha.name, 4, w.bep, w.kho_tp)
	truoc = (_so_lenh(w), frappe.db.count("Stock Entry"))
	kh = M.ke_hoach(today(), [hd2.name], {})
	la("kế hoạch", (kh["lam"], kh["cho"]), ({(w.tp, w.kho_tp): 4.0}, {(w.tp, w.kho_tp): 5.0}))
	kq = M.chay(chi_hd=[hd2.name], dem={}, commit=False)
	la("có lệnh mở: không đẻ lệnh trùng", (kq.get("da"), _so_lenh(w), frappe.db.count("Stock Entry")), ({}, truoc[0], truoc[1]))
	dung("nêu cả hai lý do", M.LD_LENH_MO in kq["chua"][(w.tp, w.kho_tp)]["ly_do"] and M.LD_CHUYEN in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])


@ca("v1134 điểm bán còn sẵn bánh cho tờ đang chờ: không làm thêm, vẫn trừ kho cho hoá đơn đó trong đêm")
@_sach_may
def _co_san():
	w = _dung()
	hd = _ban(w, 2)
	frappe.flags[M.CO] = True  # nhập bánh mà không gọi trừ bù ngay, như tồn có từ trước
	try:
		_nhap(w.ct, w.kho_tp, w.tp, 2)
	finally:
		frappe.flags[M.CO] = False
	hd.reload()
	la("vẫn chờ", hd.vgb_chua_tru_kho, 1)
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False)
	hd.reload()
	la("không làm thêm, một tờ được trừ", (kq.get("da"), kq.get("chua"), kq.get("hd")), ({}, {}, 1))
	la("hoá đơn đủ, tồn 0, không lệnh", (hd.vgb_chua_tru_kho, _ton(w.tp, w.kho_tp), _so_lenh(w)), (0, 0.0, [0, 0, 0]))


@ca("v1134 kế toán huỷ phiếu máy ghi vì bếp báo lệch: đêm sau máy không ghi lại phần dư đó")
@_sach_may
def _huy_khong_ghi_lai():
	w = _dung()
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[], dem={w.tp: 1}, commit=False)
	la("ghi phần dư", kq.get("da"), {(w.tp, w.kho_tp): 1.0})
	se = frappe.get_doc("Stock Entry", _phieu_may(w.tp)[0])
	se.cancel()
	kq = M.chay(chi_hd=[], dem={w.tp: 1}, commit=False)
	la("không ghi lại", kq.get("da"), {})


@ca("v1134 bánh quản lý theo mẻ: máy tạo mẻ có hạn dùng, hoá đơn trừ đúng mẻ đó")
@_sach_may
def _theo_lo():
	w = _dung(theo_lo=1)
	hd = _ban(w, 1)
	_bat(M.O_TU)
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False)
	la("ghi được: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 1.0})
	me = frappe.get_all("Batch", filters={"item": w.tp}, fields=["name", "expiry_date"])
	la("một mẻ, hạn 3 ngày", [str(m.expiry_date) for m in me], [str(add_days(today(), 3))])
	hd.reload()
	la("hoá đơn đủ, tồn 0", (hd.vgb_chua_tru_kho, _ton(w.tp, w.kho_tp)), (0, 0.0))


@ca("v1134 món nước đã trừ nguyên liệu theo công thức: bản tin thôi nhắc; tờ còn chờ nguyên liệu vẫn nhắc")
def _mon_nuoc():
	from vagabond import tin_hao_hut as th
	from vagabond.khung.kiem_that.thu_tru_nvl_cong_thuc_877 import _dung_mon, _ghi_so, _sach_ct

	@_sach_ct
	def chay():
		ct, kho, tk621, tk154, tk632 = _nen("KT1134-")
		_bat(hk.O_CT_TU)
		ly, cacao, kem, nuoc, foam = _dung_mon(ct, kho)
		_nhap(ct, kho, cacao, 20)
		_nhap(ct, kho, kem, 50)
		du = _ghi_so(_hoa_don(ct, ly, 2))
		cho = _ghi_so(_hoa_don(ct, ly, 1))
		la("tờ đầu đủ, tờ sau chờ", (du.vgb_chua_tru_kho, cho.vgb_chua_tru_kho), (0, 1))
		d = th._doc_du_lieu(today(), today())
		la("từng dòng bán", sorted((x["hd"], bool(x.get("da_ct"))) for x in d["ban"] if x["ma"] == ly),
			sorted([(du.name, True), (cho.name, False)]))
	chay()


# Mọi ca đọc, ghi Cài đặt RIÊNG, không chạm Cài đặt của site thử (Codex #1117, loại 15).
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
