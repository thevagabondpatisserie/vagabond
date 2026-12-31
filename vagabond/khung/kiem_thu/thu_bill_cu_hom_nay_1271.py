# -*- coding: utf-8 -*-
"""v1271 (anh Việt 31/12/2026): bill ngày cũ ghi sổ bù không nằm trong Hoá đơn hôm nay, Chốt ca của quầy; khoản
người đã gắn tay cho bill khác thì máy không gạch theo mã QR nữa, bill đang giữ dư thì nhả đúng khoản đó.

Bẫy: khách sau quét mã QR của bill trước nên một mã nhận hai lần tiền. Bản thật: kiem_that/thu_bill_cu_hom_nay_1271.py."""
import os
import re
import subprocess
from types import SimpleNamespace as NS
from unittest.mock import patch

import frappe
from vagabond import chiem_sao_ke
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_su_co_290 import D, nap

GOC = os.path.join(os.path.dirname(__file__), "..", "..", "..")
NAY, CU, TRUOC = "2026-12-31", "2026-10-03", "2026-12-30"


def _khop(v, dk):
	if isinstance(dk, (list, tuple)):
		op, x = dk
		return {"between": lambda: v is not None and x[0] <= v <= x[1], "<": lambda: v < x, ">=": lambda: v >= x, "!=": lambda: v != x, "in": lambda: v in x,
			"like": lambda: x.strip("%") in str(v or "")}[op]()
	return v == dk


def _bang(kho):
	"""frappe.get_all đủ dùng: filters, or_filters, trả đúng cột được hỏi."""
	def get_all(dt, filters=None, fields=None, or_filters=None, **k):
		ra = [r for r in kho.get(dt, []) if all(_khop(r.get(c), v) for c, v in (filters or {}).items())
			and (not or_filters or any(_khop(r.get(c), v) for c, v in or_filters.items()))]
		return [D({c: r.get(c) for c in fields}) for r in ra]
	return get_all


def _bill(ten, ngay=NAY, ban=None, quay="QKT", ds=1, **kw):
	return dict(dict(name=ten, creation=(ban or ngay) + " 09:00:00", posting_date=ngay, vgb_ngay_ban=ban, vgb_quay=quay, docstatus=ds, vgb_huy=0, grand_total=100000,
		vgb_ma_tham_chieu="", vgb_gd_sepay="", custom_nguon="Tại chỗ"), **kw)


@ca("v1271 quầy: Hôm nay chỉ có bill bán hôm nay; bill cũ ghi sổ bù nằm ở ngày bán; điểm không quầy vẫn theo ngày hoá đơn")
def _ngay():
	kho = {"Sales Invoice": [_bill("MOI"), _bill("CU", ban=CU), _bill("CUNG", ban=NAY), _bill("QUA", ngay=TRUOC), _bill("HUY", ds=2),
		_bill("KHAC", quay="Q2"), _bill("SALES", quay="", ban=CU), _bill("LUI", ngay=TRUOC, ban=NAY, creation=NAY + " 10:00:00")]}
	g = dict(frappe=NS(get_all=_bang(kho)))
	xem = nap("ban_hang.py", "_bill_cua_ngay", g)

	def ten(ngay, loc=None):
		with patch.object(frappe, "get_all", _bang(kho), create=True):
			return [r.name for r in xem(loc or {"vgb_quay": "QKT"}, ngay, ["name"])]
	la("hôm nay, bill mới trước, có bill bị đổi lùi ngày hoá đơn (Codex #1321)", ten(NAY), ["LUI", "MOI", "CUNG"])
	la("ngày bán gốc", ten(CU), ["CU"])
	la("hôm qua", ten(TRUOC), ["QUA"])
	la("Sales Online theo ngày hoá đơn", (ten(NAY, {"vgb_quay": ["in", ["", None]]}), ten(CU, {"vgb_quay": ["in", ["", None]]})), (["SALES"], []))


@ca("v1271 một nguồn: danh sách hoá đơn và Chốt ca của quầy cùng đọc _bill_cua_ngay, không tự lọc posting_date")
def _mot_nguon():
	s = open(os.path.join(GOC, "vagabond", "ban_hang.py"), encoding="utf-8").read()
	for ham in ("pos_ds_bill", "pos_chot_ca"):
		than = re.split(r"\n(?:def |@frappe)", s.split("\ndef %s(" % ham)[1])[0]
		dung(ham, "_bill_cua_ngay(" in than and '"posting_date"' not in than)


@ca("v1271 nhả khoản dư: chỉ khi phần còn lại vẫn đủ tiền; thiếu số liệu thì không nhả")
def _phep_nha():
	f = chiem_sao_ke.nha_duoc
	for nhan, giu, tien, ma, can, mong in (
		("hai khoản bằng nhau", ["A", "B"], {"A": 370000, "B": 370000}, "B", 370000, True),
		("hai khoản khác nhau, nhả khoản nhỏ", ["A", "B"], {"A": 275000, "B": 220000}, "B", 275000, True),
		("nhả khoản lớn thì thiếu", ["A", "B"], {"A": 275000, "B": 220000}, "A", 275000, False),
		("lệch 1 đồng như cửa ghi sổ", ["A", "B"], {"A": 369999, "B": 1}, "B", 370000, True),
		("thiếu 2 đồng", ["A", "B"], {"A": 369998, "B": 2}, "B", 370000, False),
		("khoản duy nhất", ["A"], {"A": 370000}, "A", 100, False),
		("không giữ khoản đó", ["A", "C"], {"A": 370000, "C": 1}, "B", 1, False),
		("không đọc được số tiền", ["A", "B"], {"B": 370000}, "B", 370000, False),
		("bill không đồng", ["A", "B"], {"A": 1, "B": 1}, "B", 0, False),
	):
		la(nhan, f(giu, tien, ma, can), mong)


def _he(bill, gd, hoan=()):
	"""Chạy THẬT _bo_khoan_gan_noi_khac, _nha_khoan_du, _chiem_gd_bill trên bảng trong bộ nhớ."""
	kho = {"Sales Invoice": bill, "Bank Transaction": [dict(dict(withdrawal=0, allocated_amount=0, docstatus=1), **x) for x in gd]}
	vet = NS(khoa=[], ghi=[], cau=[])

	def lay(dt, ten, cot, as_dict=False, for_update=False):
		if for_update:
			vet.khoa.append(ten)
		r = next((x for x in kho[dt] if x["name"] == ten), None)
		return D({c: r.get(c) for c in cot}) if r else None

	def dat(dt, ten, gt, update_modified=True):
		vet.ghi.append(ten)
		next(x for x in kho[dt] if x["name"] == ten).update(gt)

	def nem(cau, *a):
		raise ValueError(cau)

	g = dict(frappe=NS(get_all=_bang(kho), throw=nem, db=NS(get_value=lay, set_value=dat,
			exists=lambda dt, f: f["hoa_don"] in hoan)), re=re, cint=lambda x: int(x or 0), flt=lambda x: float(x or 0),
		_tien=lambda x: str(int(x or 0)), RE_MA_NGAN_HANG=re.compile(r"[A-Z0-9]{6,40}"), now_datetime=lambda: NAY + " 08:00:00",
		_ghi_vet=lambda ten, viec, cach: vet.cau.append((ten, viec)), chiem_sao_ke=chiem_sao_ke, _can_ck=lambda r: r.get("grand_total"))
	for h in ("_tc_gon", "_bo_khoan_gan_noi_khac", "_nha_khoan_du", "_chiem_gd_bill"):
		nap("ban_hang.py", h, g)
	return g, vet, {r["name"]: r for r in bill}


def _chay(g, fn, *a):
	"""Hàm thật nạp `doi_soat_sepay` trong thân: thay đúng phép hỏi chủ."""
	import sys
	import vagabond

	mo = NS(chu_cua_giao_dich=g["chu_cua"])
	with patch.dict(sys.modules, {"vagabond.doi_soat_sepay": mo}), patch.object(vagabond, "doi_soat_sepay", mo, create=True):
		return g[fn](*a)


GD = [dict(name="G1", deposit=370000, reference_number="FTKT000001"), dict(name="G2", deposit=370000, reference_number="FTKT000002")]


def _cap(**kw):
	"""Bill TRUOC giữ cả hai khoản theo mã QR; bill SAU được quản lý gắn khoản thứ hai."""
	truoc = _bill("TRUOC", grand_total=370000, vgb_ma_tham_chieu="QKTAAAAA", vgb_gd_sepay="G1\nG2", **kw)
	return truoc, _bill("SAU", ds=0, grand_total=320000, vgb_ma_tham_chieu="FTKT000002")


@ca("v1271 người gắn thì máy theo: khoản đã gắn tay cho bill khác không tính cho bill mang mã QR, nói rõ khoản đang ở bill nào")
def _gan_noi_khac():
	truoc, sau = _cap()
	g, _v, _b = _he([truoc, sau], GD)
	f, tien = g["_bo_khoan_gan_noi_khac"], {"nhan": 740000, "gd": ["G1", "G2"], "duong": "ma_bill"}
	kq, cau = f(D(truoc), dict(tien))
	la("còn khoản của mình", (kq["gd"], kq["nhan"], kq["so_gd"], kq["duong"]), (["G1"], 370000, 1, "ma_bill"))
	dung("nêu bill đang nhận", "SAU" in cau and "370000" in cau)
	la("bill được gắn vẫn thấy khoản của mình", f(D(sau), {"nhan": 370000, "gd": ["G2"]}), ({"nhan": 370000, "gd": ["G2"]}, ""))
	sau["vgb_huy"] = 1
	la("bill kia đã huỷ thì trả lại", f(D(truoc), dict(tien)), (tien, ""))
	la("chưa có khoản nào", f(D(truoc), {}), ({}, ""))
	# Hai bill cùng mang một số tham chiếu: không tự bỏ khoản của mình, cửa _chiem_gd_bill mới là nơi báo.
	doi = _bill("DOI", ds=0, grand_total=320000, vgb_ma_tham_chieu="FTKT000002")
	g, _v, _b = _he([_cap()[1], doi], GD)
	la("khoản mang đúng số của mình thì giữ", g["_bo_khoan_gan_noi_khac"](D(doi), {"nhan": 370000, "gd": ["G2"]}),
		({"nhan": 370000, "gd": ["G2"]}, ""))


@ca("v1271 bill giữ dư nhả đúng khoản đã gắn cho bill kia, khoá trước khi ghi, để lại vết; sai một điều kiện thì vẫn báo như cũ")
def _nha():
	def lam(doi=None, **kw):
		truoc, sau = _cap()
		bill, gd = [truoc, sau], [dict(x) for x in GD]
		if doi:
			doi(truoc, sau, gd, bill)
		chu = kw.pop("chu", None)
		g, vet, b = _he(bill, gd, **kw)

		def chu_cua(ds, bo_qua_hoa_don=None, **k):
			ra = dict(chu or {})
			for r in bill:
				if r["name"] != bo_qua_hoa_don:
					for m in chiem_sao_ke.tach_gd(r["vgb_gd_sepay"]):
						ra.setdefault(m, "hoá đơn bán " + r["name"])
			return {m: v for m, v in ra.items() if m in ds}
		g["chu_cua"] = chu_cua
		si = D(sau)
		try:
			_chay(g, "_chiem_gd_bill", si, ["G2"])
			return "", si, vet, b
		except ValueError as e:
			return str(e), si, vet, b
	loi, si, vet, b = lam()
	la("chuyển được", (loi, si.vgb_gd_sepay, b["TRUOC"]["vgb_gd_sepay"], vet.khoa), ("", "G2", "G1", ["TRUOC"]))
	dung("vết trên bill cũ", len(vet.cau) == 1 and vet.cau[0][0] == "TRUOC" and "SAU" in vet.cau[0][1] and "FTKT000002" in vet.cau[0][1])
	for nhan, doi, kw in (
		("bill cũ cần cả hai khoản", lambda t, s, g, b: t.update(grand_total=740000), {}),
		("không ai gắn tay, chỉ trùng mã QR", lambda t, s, g, b: s.update(vgb_ma_tham_chieu="QKTAAAAA"), {}),
		("bill cũ có phiếu hoàn tiền", None, {"hoan": ("TRUOC",)}),
		("khoản đã khớp chứng từ trong Đối chiếu ngân hàng", lambda t, s, g, b: g[1].update(allocated_amount=370000), {}),
		("chứng từ khác cũng đang giữ", None, {"chu": {"G2": "phiếu công nợ PCN-1"}}),
		("khoản còn lại của bill cũ đã huỷ trên sao kê (Codex #1321)", lambda t, s, g, b: g[0].update(docstatus=2), {}),
		("chính khoản đang chuyển đã huỷ", lambda t, s, g, b: g[1].update(docstatus=2), {}),
		("hai bill cùng giữ", lambda t, s, g, b: b.append(_bill("BA", vgb_gd_sepay="G2")), {}),
	):
		loi, si, vet, b = lam(doi, **kw)
		dung(nhan + ": vẫn báo", "Một lần chuyển khoản chỉ được tính" in loi)
		la(nhan + ": không đổi gì", (vet.ghi, b["TRUOC"]["vgb_gd_sepay"]), ([], "G1\nG2"))


@ca("v1271 màn quầy chạy thật trong node: nhắc mã đã nhận tiền, cất mã QR khi đủ tiền, chip Ngày hoá đơn")
def _man():
	js = os.path.join(os.path.dirname(__file__), "hanh_vi", "bill_cu_1271.js")
	r = subprocess.run(["node", js], capture_output=True, text=True, timeout=60, cwd=GOC)
	la(r.stdout + r.stderr, r.returncode, 0)
	dung("đủ ca", "PASS 1271" in r.stdout)
