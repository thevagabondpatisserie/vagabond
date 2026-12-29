# -*- coding: utf-8 -*-
"""v1171: xác nhận nhận hàng đếm theo TỔNG của món, trả phần thiếu theo đơn vị kho.

Trên site 17/12 tới 25/12/2026, kho giao dư số xin nên một món thành hai dòng. Số nhận gom theo mã,
dòng sau đè dòng trước: cửa hàng bấm nhận đủ vẫn ra Nhận thiếu và máy tự lập phiếu trả nhầm.
Ca chạy thật cửa `xac_nhan` trên chứng từ giả; ca ghi sổ thật ở kiem_that/thu_tra_thieu_639.py.
"""
import json
import types
from unittest.mock import patch

import frappe

from vagabond import nhan_dieu_chuyen as ndc
from vagabond.khung.kiem_thu.nen import ca, dung, la


class _Dong(dict):
	def __getattr__(self, k):
		return self.get(k)


class _Phieu:
	def __init__(self, **o):
		self.items, self.flags = [], types.SimpleNamespace()
		self.__dict__.update(o)

	def get(self, k, mac_dinh=None):
		return self.__dict__.get(k, mac_dinh)

	def __getattr__(self, k):
		return None if k.startswith("vgb_") else object.__getattribute__(self, k)

	def append(self, bang, d):
		self.items.append(d)

	def insert(self, **k):
		self.name = "PTRA-1"

	def submit(self):
		self.da_ghi_so = 1


def _d(ten, ma, qty, noi="", uom="Cái", he_so=1, kho="Cái"):
	return _Dong(name=ten, item_code=ma, item_name="Món " + ma, qty=qty, uom=uom, conversion_factor=he_so,
		transfer_qty=qty * he_so, stock_uom=kho, material_request_item=noi)


def _chay(dong_phieu, dong_gui):
	"""Gọi cửa xac_nhan thật. Trả (kết quả, dòng phiếu trả, số nhận ghi trên từng dòng, tin Zalo)."""
	from vagabond import tin_kho, xuat_kho

	goc = _Phieu(name="PGOC-1", posting_date="2026-12-28", purpose="Material Transfer", docstatus=1, company="CT", from_warehouse="Kho Bếp", to_warehouse="Kho D1", items=dong_phieu)
	tra, ghi, tin = _Phieu(), {}, []

	def set_value(dt, ten, truong, gt=None, **k):
		if dt == "Stock Entry Detail" and truong == "vgb_sl_nhan":
			ghi[ten] = gt
	with patch.object(xuat_kho, "LOAI", {"chuyen": "Material Transfer"}), patch.object(xuat_kho, "_duoc_xuat", lambda: True), \
			patch.object(xuat_kho, "_kho_phu_trach", lambda *a, **k: ["Kho D1"]), patch.object(xuat_kho, "_phieu_moi", lambda *a: tra), \
			patch.object(xuat_kho, "_tk_chi_phi", lambda ct: "632"), \
			patch.object(frappe, "get_doc", lambda dt, ten=None, *a, **k: goc if dt == "Stock Entry" else _Dong(insert=lambda **kk: None)), \
			patch.object(frappe.db, "exists", lambda *a, **k: True), patch.object(frappe.db, "set_value", set_value), \
			patch.object(frappe.db, "get_value", lambda dt, *a, **k: 10 ** 9 if dt == "Bin" else None), \
			patch.object(frappe.db, "sql", lambda cau, *a, **k: [[1]] if "lock(" in cau else []), \
			patch.object(tin_kho.kenh_zalo, "bao", lambda *a, **k: tin.append((k.get("ma_tin"), a[3]))):
		man = ndc.dong_de_nhan("PGOC-1")["dong"]
		gui = dong_gui(man) if callable(dong_gui) else dong_gui
		r = ndc.xac_nhan("PGOC-1", json.dumps(gui), "")
	return r, [(x["item_code"], x["qty"]) for x in tra.items], ghi, tin


def _giu_nguyen(man):
	return [{"ma": x["ma"], "nhan": x["giao"]} for x in man]


@ca("v1171 kho giao dư, một món hai dòng, cửa hàng bấm nhận đủ: Đã nhận đủ, KHÔNG có phiếu trả")
def _nhan_du():
	r, tra, ghi, _ = _chay([_d("r1", "A", 16, "mr1"), _d("r2", "A", 3)], _giu_nguyen)
	la("trạng thái, phiếu trả", (r["trang_thai"], r["phieu_tra"], tra), (ndc.DU, "", []))
	la("số nhận từng dòng", ghi, {"r1": 16.0, "r2": 3.0})


@ca("v1171 màn đếm hiện mỗi món một dòng, số giao là tổng")
def _man_mot_dong():
	n = ndc.gom_theo_ma([ndc._dong_phieu(x) for x in (_d("r1", "A", 16, "mr1"), _d("r2", "A", 3), _d("r3", "B", 5))])
	la("hai món", [(x["ma"], x["giao"], x["dvt"]) for x in n], [("A", 19.0, "Cái"), ("B", 5.0, "Cái")])


@ca("v1171 tab mở từ bản cũ gửi hai số cho hai dòng: cộng lại, không đè nhau")
def _tab_cu():
	r, tra, ghi, _ = _chay([_d("r1", "A", 16, "mr1"), _d("r2", "A", 3)], [{"ma": "A", "nhan": 16}, {"ma": "A", "nhan": 3}])
	la("nhận đủ", (r["trang_thai"], tra, ghi), (ndc.DU, [], {"r1": 16.0, "r2": 3.0}))
	r, tra, ghi, _ = _chay([_d("r1", "A", 16, "mr1"), _d("r2", "A", 3)], [{"ma": "A", "nhan": 14}, {"ma": "A", "nhan": 3}])
	la("thiếu 2", (r["trang_thai"], tra, ghi), (ndc.THIEU, [("A", 2.0)], {"r1": 16.0, "r2": 1.0}))
	r, tra, ghi, _ = _chay([_d("r1", "A", 1, uom="Kg", he_so=1000, kho="Gram"), _d("r2", "A", 500, uom="Gram", kho="Gram")],
		[{"ma": "A", "nhan": 1}, {"ma": "A", "nhan": 500}])
	la("hai dòng khác đơn vị, mỗi số theo đơn vị của dòng nó", (r["trang_thai"], tra, ghi), (ndc.DU, [], {"r1": 1.0, "r2": 500.0}))


@ca("v1171 nhận thiếu và nhận thừa món hai dòng: tính trên tổng, phần dư chịu thiếu trước dòng nối phiếu xin")
def _thieu_thua():
	hai = lambda: [_d("r1", "A", 50), _d("r2", "A", 200, "mr1")]
	r, tra, ghi, _ = _chay(hai(), [{"ma": "A", "nhan": 220}])
	la("giao 250 nhận 220: trả 30, phần xin 200 vẫn đủ", (tra, ghi), ([("A", 30.0)], {"r1": 20.0, "r2": 200.0}))
	r, tra, ghi, _ = _chay(hai(), [{"ma": "A", "nhan": 260}])
	la("nhận thừa 10: không trả, tổng dòng bằng số khai", (r["trang_thai"], tra, sum(ghi.values())), (ndc.THIEU, [], 260.0))
	r, tra, ghi, _ = _chay(hai(), [{"ma": "A", "nhan": 0}])
	la("không nhận gì: trả đủ 250", (tra, sum(ghi.values())), ([("A", 250.0)], 0.0))


@ca("v1171 phiếu ghi ký, kho tính gram: giao 2 ký nhận 1 ký thì trả 1.000 gram, câu báo và tin Zalo ghi rõ đơn vị")
def _don_vi():
	r, tra, ghi, tin = _chay([_d("r1", "A", 2, uom="Kg", he_so=1000, kho="Gram")], [{"ma": "A", "nhan": 1}])
	la("phiếu trả theo đơn vị kho", (tra, ghi), ([("A", 1000.0)], {"r1": 1.0}))
	dung("câu trên màn có đơn vị", "thiếu 1000 Gram A" == r["cau_lech"] and "trả 1000 Gram Món A" in r["cau_tra"])
	dung("hai tin Zalo có đơn vị", len(tin) == 2 and all(any("Gram" in x for x in dong) for _, dong in tin))


@ca("v1171 đọc lại phiếu đã khai: tổng theo món, chênh do làm tròn ba số lẻ không thành lệch")
def _doc_lai():
	a = _d("r1", "A", 1.23456, uom="Kg", he_so=1000, kho="Gram")
	a["vgb_sl_nhan"] = 1.235
	n = ndc.gom_theo_ma([ndc._dong_phieu(a)])[0]
	la("không lệch", ndc.cac_dong_lech([ndc._so_dem(n, ndc._nhan_da_khai(n))]), [])
	a["vgb_sl_nhan"] = 0
	n = ndc.gom_theo_ma([ndc._dong_phieu(a)])[0]
	la("khai 0 là không nhận gì, không phải chưa khai", ndc._nhan_da_khai(n), 0.0)


@ca("v1171 số nhận âm vẫn bị chặn, mã lạ vẫn bỏ qua sau khi quy đổi đơn vị")
def _chan_am():
	n = ndc.gom_theo_ma([ndc._dong_phieu(_d("r1", "A", 2, uom="Kg", he_so=1000, kho="Gram"))])
	giao = {"A": 2000.0}
	la("âm", len(ndc.doc_so_nhan(ndc.quy_ve_kho([{"ma": "A", "nhan": -1}], n), giao)[1]), 1)
	la("mã lạ", ndc.doc_so_nhan(ndc.quy_ve_kho([{"ma": "Z", "nhan": 1}], n), giao), ({}, []))


def _loc(ds, dk, hoac=None, tran=0, xep="creation desc"):
	"""Đủ phép lọc của get_all để hai ca dưới chạy trên dữ liệu thật dạng: lọc, xếp, rồi mới cắt."""
	def khop(d, k, v):
		if isinstance(v, list):
			return (d.get(k) or "") in [x or "" for x in v[1]] if v[0] == "in" else (d.get(k) or 0) < v[1]
		return (d.get(k) or 0 if isinstance(v, int) else d.get(k)) == v
	ra = [d for d in ds if all(khop(d, k, v) for k, v in dk.items())
		and (not hoac or any(d.get(c) == g if pp == "=" else d.get(c) in g for c, pp, g in hoac))]
	ra.sort(key=lambda d: d["creation"], reverse=xep.endswith("desc"))
	return [_Dong(d) for d in (ra[:tran] if tran else ra)]


@ca("v1171 màn Xuất huỷ: đủ mọi phiếu chờ ghi sổ, không lẫn phiếu trừ kho bù của hoá đơn, phiếu đã ghi sổ vẫn cắt")
def _ds_huy():
	from vagabond import xuat_kho

	chung = {"purpose": "Material Issue", "vgb_huy": 0, "owner": "a", "vgb_muc_dich_xuat": ""}
	ds = [dict(chung, name="CHO-%d" % i, docstatus=0, creation=i) for i in range(70)]
	ds += [dict(chung, name="XONG-%d" % i, docstatus=1, creation=100 + i) for i in range(50)]
	ds += [dict(chung, name="BU-%d" % i, docstatus=1, creation=1000 + i, vgb_hd_tru_bu="HD-%d" % i) for i in range(300)]
	ds += [dict(chung, name="BO", docstatus=0, creation=5000, vgb_huy=1), dict(chung, name="DUNG", docstatus=0, creation=5001, vgb_muc_dich_xuat="ccdc")]
	with patch.object(xuat_kho, "_duoc_xuat", lambda: True), patch.object(frappe.db, "count", lambda *a, **k: 1, create=True), \
			patch.object(frappe.db, "get_value", lambda *a, **k: "A", create=True), \
			patch.object(frappe, "get_all", lambda dt, filters=None, order_by="", limit_page_length=0, **k: _loc(ds, filters, None, limit_page_length, order_by), create=True):
		ra = [x["name"] for x in xuat_kho.ds_phieu("huy", 40)]
	la("70 phiếu chờ có đủ", len([x for x in ra if x.startswith("CHO")]), 70)
	la("phiếu đã ghi sổ lấy 40 tờ mới nhất", ra[70:], ["XONG-%d" % i for i in range(49, 9, -1)])


@ca("v1171 Việc cần làm: phiếu xuất chờ lâu của kho mình vẫn hiện khi kho khác có hơn 60 phiếu mới hơn")
def _viec_xuat():
	from vagabond import viec_can_lam

	ds = [dict(name="CU", docstatus=0, vgb_huy=0, purpose="Material Issue", owner="x", from_warehouse="Kho D1", creation=1, posting_date="2026-10-01"),
		dict(name="BO", docstatus=0, vgb_huy=1, purpose="Material Issue", owner="x", from_warehouse="Kho D1", creation=2, posting_date="2026-10-01"),
		dict(name="TOI", docstatus=0, vgb_huy=0, purpose="Material Transfer", owner="toi", from_warehouse="Kho khác", creation=3, posting_date="2026-10-01")]
	ds += [dict(name="K-%d" % i, docstatus=0, vgb_huy=0, purpose="Material Issue", owner="y", from_warehouse="Kho khác", creation=10 + i, posting_date="2026-12-01") for i in range(61)]
	doc = lambda dt, filters=None, or_filters=None, order_by="", limit_page_length=0, **k: _loc(ds, filters, or_filters, limit_page_length, order_by)
	with patch.object(frappe, "get_all", doc, create=True):
		la("người giữ Kho D1", [x["ma"] for x in viec_can_lam._viec_xuat_kho(set(), ["Kho D1"], "toi")], ["CU", "TOI"])
		la("chưa giữ kho nào: chỉ phiếu mình lập", [x["ma"] for x in viec_can_lam._viec_xuat_kho(set(), [], "toi")], ["TOI"])
		la("kho có hơn 60 phiếu chờ: hiện đủ", len(viec_can_lam._viec_xuat_kho(set(), ["Kho khác"], "z")), 62)
