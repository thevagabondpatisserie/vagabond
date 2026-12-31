# -*- coding: utf-8 -*-
"""v1294, trên ERPNext thật: đồng ý bản soạn thì mở mã; hàng về ra đúng dòng thiết bị nối đơn mua.

Mã, nhà cung cấp, đơn, phiếu nhập đều do ca tự tạo. dong_bo, quet chỉ chạy trên phiếu của ca.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_months, cint, flt, getdate, today

from vagabond import bao_gia_mua as bg, bao_tri as bt, danh_muc, soan_ma as sm, thiet_bi_mua as tbm, thue_don_mua as tm
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_1013 import _mon, _the_gioi
from vagabond.khung.kiem_that.thu_ccdc_dung_ngay_524 import _tk_242
from vagabond.khung.kiem_that.thu_bao_tri_838 import DIEM, bo_phan_ca
from vagabond.khung.kiem_that.thu_don_mua_1056 import _loi
from vagabond.khung.kiem_that.thu_ma_trung_992 import _nhom
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu
from vagabond.khung.kiem_that.thu_thue_ky_hieu_1020 import _nam_tai_chinh

GIA = 2300000


def _may(phieu):
	return frappe.get_all(bt.DT_MAY, filters={"phieu_nhap": phieu}, fields=["*"], order_by="name")


def _dau(ten=None):
	"""Ảnh chụp mọi dòng thiết bị không phải của ca."""
	return sorted((r.name, str(r.modified)) for r in frappe.get_all(bt.DT_MAY, fields=["name", "modified"], limit_page_length=0) if r.name not in (ten or ()))


def _hang(sl=3, hai_dong=0):
	"""Đơn mua một máy, một khuôn, một đồ rẻ đã xác nhận."""
	w = _the_gioi()
	_nam_tai_chinh()
	_tk_242()  # mã công cụ tự tick Đi 242
	w.nhom = _nhom("Công cụ Dụng cụ")
	w.can = _mon(w, "Cân đếm thử " + w.chu, custom_thuong_hieu="Hãng Giả", custom_quy_cach="vạch 1 g")
	khuon, re = _mon(w, "Khuôn tròn thử %s 20 cm" % w.chu), _mon(w, "Cân tay thử " + w.chu)
	d = {"ncc": w.ncc, "ngay_can": today(), "thue": tm.KCT, "gom": 0, "tep": [], "so": "", "mon": [
		{"viet": "Cân Hãng Giả GG-30X", "ma": w.can, "dvt": w.dvt, "sl": sl, "gia": GIA, "bh": 12},
		{"viet": "Khuôn", "ma": khuon, "dvt": w.dvt, "sl": 2, "gia": 900000}, {"viet": "Cân tay", "ma": re, "dvt": w.dvt, "sl": 2, "gia": 90000}]}
	if hai_dong:
		d["mon"] = [d["mon"][0], {"viet": "Cân Hãng Giả GG-60X", "ma": w.can, "dvt": w.dvt, "sl": 1, "gia": GIA + 700000, "bh": 24}]
	b, loi = bg.kiem_nhap(d)
	la("bản nhập hợp lệ", loi, "")
	po = bg._dung_don(b)
	po.transaction_date = add_days(today(), -2)
	po.flags.ignore_permissions = True
	_luu(po)
	bg.xac_nhan(po.name)
	w.po = frappe.get_doc("Purchase Order", po.name)
	return w


def _nhap(w):
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	pr = make_purchase_receipt(w.po.name)
	pr.flags.ignore_permissions = True
	_luu(pr)
	pr.submit()
	return pr


def _tra(pr, sl):
	from erpnext.controllers.sales_and_purchase_return import make_return_doc

	tra = make_return_doc("Purchase Receipt", pr.name)
	tra.items = [d for d in tra.items if d.idx == 1]
	tra.items[0].qty = tra.items[0].received_qty = -sl
	tra.items[0].stock_qty = -sl
	tra.flags.ignore_permissions = True
	_luu(tra)
	tra.submit()
	return tra


@ca("v1294 thật: hàng về ba cái cân ra ba dòng thiết bị đúng mã, đơn mua, nhà cung cấp, giá, thuế, bảo hành; đồ rẻ và khuôn không ra dòng; chạy lại không thêm; sổ kho và sổ cái đứng yên")
def _hang_ve():
	truoc = _dau()
	w = _hang()
	la("bảo hành nằm trên đơn", [cint(d.vgb_bao_hanh_thang) for d in w.po.items], [12, 0, 0])
	pr = _nhap(w)
	la("ghi sổ xong chưa có dòng nào, chỉ xếp việc", len(_may(pr.name)), 0)
	for sk in ("on_submit", "on_cancel"):
		dung("hook " + sk, "vagabond.thiet_bi_mua.khi_phieu_nhap" in frappe.get_doc_hooks()["Purchase Receipt"][sk])
	so = lambda: [(frappe.db.count(t, {"voucher_no": pr.name})) for t in ("GL Entry", "Stock Ledger Entry")]  # noqa: E731
	co = so()
	with patch.object(tbm, "TU_NGAY", str(add_days(pr.posting_date, 1))):
		la("phiếu trước ngày áp dụng, lượt đêm gặp lại cũng không sinh dòng", (tbm.quet([pr.name]), len(_may(pr.name))), (None, 0))
	la("lần đầu", len(tbm.dong_bo(pr.name)["them"]), 3)
	la("chạy lại, lượt đêm", (tbm.dong_bo(pr.name), tbm.quet([pr.name])), ({"them": [], "ngung": [], "dung_lai": []}, None))
	ds = _may(pr.name)
	la("ba dòng", len(ds), 3)
	for m in ds:
		la("nối mã và chứng từ", (m.ma_hang, m.don_mua, m.nha_cung_cap, flt(m.gia_tri), m.thue_suat, str(m.ngay_mua)), (w.can, w.po.name, w.ncc, flt(GIA), "KCT", str(pr.posting_date)))
		la("hãng, model, loại", (m.hang, m.model, m.loai), ("Hãng Giả", "GG-30X", "Cân điện tử"))
		la("bảo hành", getdate(m.bao_hanh_toi), getdate(add_months(getdate(pr.posting_date), 12)))
	la("sổ đứng yên", so(), co)
	ten = [m.name for m in ds]
	la("chờ chụp tem", {d["tt"] for d in bt.tinh_ca_so(ten_may=ten)}, {bt.TT_CHO_TEM})
	mua = bt.chi_tiet(ten[0])["mua"]
	la("khối Mua lại", (mua["ma_hang"], mua["don_mua"], mua["ncc"], mua["phieu_nhap"], mua["gan_nhat"]), (w.can, w.po.name, w.ncc, pr.name, 0))
	la("máy thật giữ nguyên", _dau(ten), truoc)


def _xep(doc):
	goi = []
	with patch.object(frappe, "enqueue", lambda ham, **k: goi.append((ham, k.get("enqueue_after_commit"), k.get("phieu")))):
		tbm.khi_phieu_nhap(doc)
	return [g[2] for g in goi if g[0].endswith("dong_bo") and g[1]]


@ca("v1294 thật: xếp việc nền hỏng cũng không chặn nhận hàng; phiếu trả xếp việc cho phiếu gốc")
def _khong_chan():
	def hong(*_a, **_k):
		raise RuntimeError("hàng đợi hỏng")
	w = _hang(1)
	with patch.object(frappe, "enqueue", hong), patch.object(frappe, "log_error", lambda *a, **k: None):
		la("không ném lỗi", tbm.khi_phieu_nhap(frappe._dict(name="X", is_return=0)), None)
	pr = _nhap(w)
	la("phiếu nhập", _xep(pr), [pr.name])
	la("phiếu trả", _xep(frappe._dict(name="T", is_return=1, return_against=pr.name)), [pr.name])


@ca("v1294 thật: trả nhà cung cấp một chiếc thì ngưng một chiếc chưa có tem; huỷ phiếu trả thì dùng lại; huỷ phiếu nhập thì ngưng hết; phiếu lập lại dùng tiếp dòng cũ, giữ tem")
def _tra_huy():
	w = _hang()
	pr = _nhap(w)
	tbm.dong_bo(pr.name)
	ten = [m.name for m in _may(pr.name)]
	tbm._ghi(ten[2], so_seri="SR-GIA-3")
	tra = _tra(pr, 1)
	la("trả một", tbm.dong_bo(pr.name)["ngung"], [ten[1]])
	la("theo phiếu trả", frappe.db.get_value(bt.DT_MAY, ten[1], ["ngung", "ngung_theo"]), (1, tra.name))
	la("chạy lại", tbm.dong_bo(pr.name)["ngung"], [])
	tra.reload()
	tra.flags.ignore_permissions = True
	tra.cancel()
	la("huỷ phiếu trả", tbm.dong_bo(pr.name)["dung_lai"], [ten[1]])
	pr.reload()
	pr.flags.ignore_permissions = True
	pr.cancel()
	la("huỷ phiếu nhập", len(tbm.dong_bo(pr.name)["ngung"]), 3)
	tbm._ghi(ten[0], bao_hanh_toi="2030-01-01")  # Kho đã sửa theo tem
	moi = frappe.copy_doc(pr)
	moi.set_posting_time = 1
	moi.posting_date = add_days(pr.posting_date, -1)
	for d in moi.items:
		d.schedule_date = None
	moi.amended_from = pr.name
	moi.docstatus = 0
	moi.flags.ignore_permissions = True
	_luu(moi)
	moi.submit()
	la("phiếu lập lại không thêm dòng", tbm.dong_bo(moi.name), {"them": [], "ngung": [], "dung_lai": []})
	la("vẫn ba dòng cũ, đang dùng", [(m.name, cint(m.ngung), m.ngung_theo or "", m.so_seri or "") for m in _may(moi.name)],
		[(t, 0, "", "SR-GIA-3" if i == 2 else "") for i, t in enumerate(ten)])
	la("ngày theo phiếu mới; bảo hành Kho sửa thì giữ, chưa sửa thì theo phiếu mới",
		[(str(m.ngay_mua), getdate(m.bao_hanh_toi)) for m in _may(moi.name)],
		[(str(moi.posting_date), getdate("2030-01-01") if not i else getdate(add_months(getdate(moi.posting_date), 12))) for i in range(3)])
	la("phiếu cũ chạy lại không đụng dòng đã chuyển", (tbm.dong_bo(pr.name)["ngung"], len(_may(pr.name))), ([], 0))


@ca("v1294 thật: phiếu có hai dòng cùng mã, lập lại đảo thứ tự dòng thì từng chiếc vẫn giữ đúng seri, giá, bảo hành của dòng đơn mua mình")
def _dao_dong():
	w = _hang(1, 1)
	pr = _nhap(w)
	tbm.dong_bo(pr.name)
	doc = lambda p: sorted((m.so_seri, flt(m.gia_tri), str(m.bao_hanh_toi), cint(m.ngung)) for m in _may(p))  # noqa: E731
	for m in _may(pr.name):
		tbm._ghi(m.name, so_seri="SR-GIA-%d" % flt(m.gia_tri))
	truoc = doc(pr.name)
	la("hai chiếc hai giá", [(x[0], x[1]) for x in truoc], [("SR-GIA-%d" % g, flt(g)) for g in (GIA, GIA + 700000)])
	pr.reload()
	pr.flags.ignore_permissions = True
	pr.cancel()
	tbm.dong_bo(pr.name)
	moi = frappe.copy_doc(pr)
	moi.items = moi.items[::-1]
	for i, d in enumerate(moi.items, 1):
		d.idx = i
	moi.amended_from = pr.name
	moi.docstatus = 0
	moi.flags.ignore_permissions = True
	_luu(moi)
	moi.submit()
	la("dòng đã đảo", [flt(d.rate) for d in moi.items], [flt(GIA + 700000), flt(GIA)])
	la("không thêm dòng", tbm.dong_bo(moi.name)["them"], [])
	la("từng chiếc giữ đúng nguồn", doc(moi.name), truoc)


@ca("v1294 thật: Kho chụp tem, chọn chỗ đặt thì hết chờ mà mã, đơn mua còn nguyên; máy từ phiếu nhập không đổi mã được; máy khai tay nối mã thì thấy lần mua gần nhất")
def _chup_tem():
	w = _hang(1)
	pr = _nhap(w)
	tbm.dong_bo(pr.name)
	m = _may(pr.name)[0]
	bp = bo_phan_ca()
	with patch.object(bt, "_diem", lambda: DIEM), patch.object(bt, "_kiem_anh_co", lambda u: None):
		diem = list(DIEM)[0]
		du = {k: m.get(k) for k in ("ten_may", "loai", "nhom", "hang", "model", "cong_suat", "chu_ky_ngay", "gia_tri")}
		d = bt.luu_may(json.dumps(dict(du, diem=diem, bo_phan_dung=bp["kho"], anh_tem="/files/tem-gia.jpg", bao_hanh_toi=str(m.bao_hanh_toi))), m.name)
		la("hết chờ tem", d["tt"], bt.TT_DUNG)
		la("mã còn nguyên", (d["mua"]["ma_hang"], d["mua"]["don_mua"]), (w.can, w.po.name))
		dung("không đổi mã máy từ phiếu nhập", "theo phiếu nhập" in _loi(lambda: tbm.noi_ma(m.name, w.can)))
		tay = bt.luu_may(json.dumps(dict(du, diem=diem, bo_phan_dung=bp["kho"], anh_tem="/files/tem-gia.jpg")))
		dung("mã không phải thiết bị bị chặn", "loại thiết bị" in _loi(lambda: tbm.noi_ma(tay["name"], w.po.items[1].item_code)))
		x = tbm.noi_ma(tay["name"], w.can)["mua"]
		la("lần mua gần nhất", (x["ma_hang"], x["don_mua"], x["ncc"], x["gan_nhat"]), (w.can, w.po.name, w.ncc, 1))
		dung("mã nằm trong danh sách nối", w.can in [i["ma"] for i in tbm.ds_ma_hang()])


@ca("v1294 thật: đồng ý bản soạn thì mở đúng một mã, hãng và model về đúng ô; bấm lại trả mã cũ; bản nháp không tự sinh mã; tài sản và người không có quyền bị chặn")
def _tao_ma():
	chu = chu_thu()
	_tk_242()
	_nhom("Công cụ Dụng cụ")
	if not frappe.db.exists("UOM", "Cái"):
		_luu(frappe.get_doc({"doctype": "UOM", "uom_name": "Cái", "enabled": 1}))
	dong = [{"viet": "Cân đếm %s Hãng Giả GG-30X" % chu, "goi": "Cân đếm " + chu, "hang": "Hãng Giả", "model": "GG-30X", "quy_cach": "", "loai": "thiet_bi", "dvt_viet": "", "gia": GIA, "bh": 12}]
	dem = frappe.db.count("Item")
	m = sm.gan([{"ma": "", "chon": []}], dong)[0]
	la("chỉ soạn, chưa mở", (frappe.db.count("Item"), m["bh"], m["tb"]), (dem, 12, 1))
	s = dict(m["soan"], ly_do="Loại hàng khác hẳn")
	la("nháp", (s["ten"], s["quy_cach"], s["thuong_hieu"]), ("Cân đếm " + chu, "GG-30X", "Hãng Giả"))
	dung("tài sản cố định", "Kế toán" in _loi(lambda: sm.tao(json.dumps(s), "", 30000000)))
	with patch.object(danh_muc, "_duoc_tao", lambda: False):
		dung("không có quyền tạo mã", "mới mở được" in _loi(lambda: sm.tao(json.dumps(s))))

	def cam(*_a, **_k):
		raise frappe.PermissionError("không có quyền")
	with patch.object(bg, "chan_neu_khong_thu_mua", cam):
		la("không thuộc Thu mua", _loi(lambda: sm.tao(json.dumps(s))), "không có quyền")
	la("bị chặn thì không có mã", frappe.db.count("Item"), dem)
	with patch.object(danh_muc, "_tien_to_khai", lambda nhom: "KTMS"):  # site thử chưa khai tiền tố nhóm
		mot = sm.tao(json.dumps(s))
	nen._DA_TAO.append(("Item", mot["ma"]))
	hai = sm.tao(json.dumps(s))
	la("bấm hai lần một mã", (hai["ma"], mot["da_co"], hai["da_co"], frappe.db.count("Item")), (mot["ma"], 0, 1, dem + 1))
	i = frappe.get_doc("Item", mot["ma"])
	la("đúng ô", (i.item_name, i.custom_thuong_hieu, i.custom_quy_cach, i.item_group), ("Cân đếm " + chu, "Hãng Giả", "GG-30X", "Công cụ Dụng cụ"))
	dung("dòng đơn mua có đơn vị và là thiết bị", bool(mot["dvt"]) and mot["tb"] == 1)
	m = sm.gan([{"ma": "", "chon": []}], dong)[0]
	la("đọc lại báo giá: chỉ việc chọn mã cũ", (m.get("soan"), m["chon"][0]["ma"]), (None, mot["ma"]))
