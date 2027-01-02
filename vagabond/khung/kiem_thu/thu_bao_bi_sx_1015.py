# -*- coding: utf-8 -*-
"""Ca kiểm v1015, sửa v1183: bao bì trong công thức thành phẩm trừ ở kho nào (QT-41).

Khải báo: hộp, túi Bûche bị trừ ở kho Pastry khi hoàn tất lệnh, trong khi hàng ở Kho Sales.
Dữ liệu giả cùng dạng (MON0000x, BAOBI0000x, kho "... - TV").
v1183 (Zalo 29/12/2026): đế bánh nằm ở kho Pastry mà máy kéo dòng về Kho Sales, bếp chọn lại kho thì lần
lưu sau máy kéo đi tiếp. Mặc định trong các ca: hộp chỉ có ở Kho Sales (TON_HOP).
"""

import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()
# tin_kho kéo theo kenh_zalo cần frappe.utils.get_url (như thu_thieu_nvl_650).
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import bao_bi_sx as B  # noqa: E402

SALES = "Kho Sales Thử - TV"
PASTRY_NL = "Pastry - Nguyên liệu - TV"
PASTRY_TP = "Pastry - Thành phẩm - TV"
WIP = "Pastry - BTP sẵn sàng - TV"
BAO = {"BAOBI00001", "BAOBI00002"}


KHAC = "Kho Khác Thử - TV"
TON_HOP = {("BAOBI00001", SALES): 99, ("BAOBI00002", SALES): 99}


def _la(m):
	return m in BAO


def _gia(ton=None):
	"""Bao bì giả và tồn giả; đếm trên tồn thật nằm ở ca bench."""
	ton = TON_HOP if ton is None else ton
	return um.patch.multiple(B, _bo_loc_bao_bi=lambda ma: _la, _banh_con=lambda ma: set(),
		_doc_ton=lambda cac_ma, cac_kho, luc=None: lambda m, k: ton.get((m, k), 0))


@ca("v1015 kho_bao_bi: bánh nhập kho không phải kho bếp thì bao bì lấy ở đó; nhập kho bếp hay trống thì giữ")
def _kho():
	la("Kho Sales", B.kho_bao_bi(SALES), SALES)
	la("kho bếp thành phẩm", B.kho_bao_bi(PASTRY_TP), None)
	la("trống", B.kho_bao_bi(""), None)
	la("None", B.kho_bao_bi(None), None)


@ca("v1015 lệnh sản xuất: dòng bao bì đổi sang kho nhận bánh, nguyên liệu khác giữ kho bếp")
def _lenh():
	doc = Doi(docstatus=0, fg_warehouse=SALES, skip_transfer=1, required_items=[
		Doi(item_code="MON00001", required_qty=1, source_warehouse=PASTRY_NL),
		Doi(item_code="BAOBI00001", required_qty=1, source_warehouse=PASTRY_NL),
		Doi(item_code="BAOBI00002", required_qty=1, source_warehouse=None)])
	with _gia():
		B.lenh_dat_kho(doc)
	la("kho từng dòng", [d.source_warehouse for d in doc.required_items], [PASTRY_NL, SALES, SALES])
	doc2 = Doi(docstatus=0, fg_warehouse=PASTRY_TP, skip_transfer=1, required_items=[Doi(item_code="BAOBI00001", required_qty=1, source_warehouse=PASTRY_NL)])
	with _gia():
		B.lenh_dat_kho(doc2)
	la("bánh nhập kho bếp: giữ", doc2.required_items[0].source_warehouse, PASTRY_NL)
	doc3 = Doi(docstatus=1, fg_warehouse=SALES, skip_transfer=1, required_items=[Doi(item_code="BAOBI00001", required_qty=1, source_warehouse=PASTRY_NL)])
	with _gia():
		B.lenh_dat_kho(doc3)
	la("lệnh đã ghi sổ: không đụng", doc3.required_items[0].source_warehouse, PASTRY_NL)
	for skip, wip in ((0, 0), (1, 1), (0, 1)):
		doc4 = Doi(docstatus=0, fg_warehouse=SALES, skip_transfer=skip, from_wip_warehouse=wip,
			required_items=[Doi(item_code="BAOBI00001", required_qty=1, source_warehouse=PASTRY_NL)])
		with _gia():
			B.lenh_dat_kho(doc4)
		la("lệnh qua kho dở dang (skip %d, wip %d): giữ" % (skip, wip), doc4.required_items[0].source_warehouse, PASTRY_NL)
	la("một nguồn với màn lệnh", [B.qua_kho_do_dang(a, b) for a, b in ((1, 0), (0, 0), (1, 1), (None, None))], [False, True, True, True])


def _phieu(tp=SALES, lenh="LSX-THU-1", **k):
	d = Doi(docstatus=0, purpose="Manufacture", work_order=lenh, items=[
		Doi(item_code="MON00001", qty=1, s_warehouse=PASTRY_NL, is_finished_item=0),
		Doi(item_code="BAOBI00001", qty=1, s_warehouse=PASTRY_NL, is_finished_item=0),
		Doi(item_code="BAOBI00002", qty=1, s_warehouse="Kho Khác Thử - TV", is_finished_item=0),
		Doi(item_code="MON00009", qty=1, s_warehouse=None, t_warehouse=tp, is_finished_item=1)])
	d.update(k)
	return d


def _chay(doc, skip=1, wip=0, ton=None):
	lenh = {"skip_transfer": skip, "from_wip_warehouse": wip, "source_warehouse": PASTRY_NL}
	with _gia(ton), um.patch.object(B, "_thieu_cua_phieu", lambda *a: []), \
			um.patch.object(frappe.db, "get_value", lambda dt, ten, cot, **k: {c: lenh[c] for c in cot}, create=True), \
			um.patch.object(frappe, "msgprint", lambda *a, **k: None, create=True):
		B.phieu_dat_kho(doc)
	return [d.s_warehouse for d in doc["items"]]


@ca("v1015 phiếu hoàn tất: dòng bao bì ở kho bếp về kho nhận bánh; kho khác do người chọn thì giữ; thành phẩm không đổi")
def _phieu_ok():
	la("đổi đúng dòng", _chay(_phieu()), [PASTRY_NL, SALES, "Kho Khác Thử - TV", None])
	la("bánh nhập kho bếp: giữ hết", _chay(_phieu(tp=PASTRY_TP)), [PASTRY_NL, PASTRY_NL, "Kho Khác Thử - TV", None])
	la("lệnh chuyển qua kho dở dang: giữ", _chay(_phieu(), skip=0), [PASTRY_NL, PASTRY_NL, "Kho Khác Thử - TV", None])
	# Codex PR 990: skip_transfer = 1 mà bật from_wip_warehouse thì vẫn là luồng kho dở dang.
	la("lệnh lấy thẳng từ kho dở dang: giữ", _chay(_phieu(), skip=1, wip=1), [PASTRY_NL, PASTRY_NL, "Kho Khác Thử - TV", None])
	la("phiếu không theo lệnh vẫn đổi", _chay(_phieu(lenh=None)), [PASTRY_NL, SALES, "Kho Khác Thử - TV", None])
	la("không phải phiếu sản xuất: giữ", _chay(_phieu(purpose="Material Transfer")), [PASTRY_NL, PASTRY_NL, "Kho Khác Thử - TV", None])
	d = _phieu()
	_chay(d)
	la("lưu lần hai không đổi thêm", _chay(d), [PASTRY_NL, SALES, "Kho Khác Thử - TV", None])


@ca("v1183 chọn kho bao bì: bếp đủ thì trừ ở bếp, không đủ thì kho nhận bánh, kể cả khi không kho nào đủ (lời anh Việt 29/12/2026)")
def _chon():
	def chon(kho, bep, sales, can=5, giu=False, nhan=SALES):
		t = {("DE", PASTRY_NL): bep, ("DE", SALES): sales, ("DE", KHAC): 0}
		return B.chon_kho_bao_bi([{"ma": "DE", "kho": kho, "can": can, "giu": giu}], PASTRY_NL, nhan, lambda m, k: t.get((m, k), 0))[0]
	la("đế ở bếp đủ: giữ bếp", chon(PASTRY_NL, 9, 0), PASTRY_NL)
	la("cả hai kho đủ: trừ ở bếp", (chon(PASTRY_NL, 9, 9), chon(SALES, 9, 9)), (PASTRY_NL, PASTRY_NL))
	la("lệnh cũ mang Kho Sales, Sales hết: về bếp", chon(SALES, 9, 0), PASTRY_NL)
	la("hộp ở Sales: sang Sales", chon(PASTRY_NL, 0, 9), SALES)
	la("vừa khít là đủ", chon(PASTRY_NL, 5, 99), PASTRY_NL)
	la("không kho nào đủ: kho nhận bánh", (chon(PASTRY_NL, 1, 3), chon(SALES, 3, 1)), (SALES, SALES))
	la("bằng nhau, cả hai trống: kho nhận bánh", (chon(PASTRY_NL, 2, 2), chon(PASTRY_NL, 0, 0)), (SALES, SALES))
	la("tồn âm coi như trống", chon(PASTRY_NL, -3, 0), SALES)
	la("dòng trống kho: bếp trước", (chon("", 9, 9), chon(None, 0, 9)), (PASTRY_NL, SALES))
	la("kho ngoài hai kho: giữ dù thiếu", chon(KHAC, 9, 9), KHAC)
	la("đã chọn lô: giữ dù thiếu", chon(SALES, 9, 0, giu=True), SALES)
	la("bánh nhập kho bếp: giữ", chon(PASTRY_NL, 0, 9, nhan=None), PASTRY_NL)
	la("dòng ở kho bếp khác của cùng tiệm: tính đúng kho đang ghi", B.chon_kho_bao_bi(
		[{"ma": "DE", "kho": WIP, "can": 1}], PASTRY_NL, SALES, lambda m, k: {WIP: 2}.get(k, 9)), [WIP])


@ca("v1183 nhiều dòng cùng mã: dòng trước lấy trước, dòng sau xét trên phần còn lại, không hai dòng cùng tính một số tồn")
def _nhieu_dong():
	t = {("DE", PASTRY_NL): 5, ("DE", SALES): 4}
	d = lambda can, kho=PASTRY_NL, **k: dict({"ma": "DE", "kho": kho, "can": can}, **k)
	chon = lambda *ds: B.chon_kho_bao_bi(list(ds), PASTRY_NL, SALES, lambda m, k: t[(m, k)])
	la("dòng hai sang Sales", chon(d(4), d(3)), [PASTRY_NL, SALES])
	la("đủ cho cả hai thì ở lại", chon(d(2), d(3)), [PASTRY_NL, PASTRY_NL])
	la("dòng đã chọn lô vẫn trừ vào phần còn", chon(d(4, giu=True), d(3)), [PASTRY_NL, SALES])


@ca("v1183 phiếu: nhu cầu theo đơn vị kho (hộp 10 cái), tồn đọc tại giờ của phiếu, kho người chọn không bị kéo đi ở lần lưu sau")
def _phieu_ton():
	thung = _phieu()
	thung["items"][1].update(qty=1, conversion_factor=10)
	la("một hộp 10 cái, bếp có 9", _chay(thung, ton={("BAOBI00001", PASTRY_NL): 9, ("BAOBI00001", SALES): 20})[1], SALES)
	thung = _phieu()
	thung["items"][1].update(qty=1, conversion_factor=10)
	la("bếp có 10 thì giữ", _chay(thung, ton={("BAOBI00001", PASTRY_NL): 10, ("BAOBI00001", SALES): 20})[1], PASTRY_NL)
	ton = {("BAOBI00001", PASTRY_NL): 9}
	d = _phieu()
	d["items"][1].update(qty=1, s_warehouse=SALES)
	la("lệnh cũ mang Kho Sales, đế ở bếp", _chay(d, ton=ton)[1], PASTRY_NL)
	la("lưu lại không kéo đi", _chay(d, ton=ton)[1], PASTRY_NL)
	d = _phieu(posting_date="2020-02-28", posting_time="10:00:00", set_posting_time=1)
	luc = []
	import datetime
	from vagabond import lo_hang
	with _gia(), um.patch.object(lo_hang, "get_datetime", datetime.datetime.fromisoformat), um.patch.object(B, "_doc_ton", lambda ma, kho, gio=None: luc.append(gio) or (lambda m, k: 9)), \
			um.patch.object(frappe.db, "get_value", lambda dt, ten, cot, **k: {}, create=True):
		B._dat_kho_phieu(Doi(d, work_order=None))
	la("đọc tồn đúng giờ phiếu lùi ngày", str((luc[0] or {}).get("posting_date")), "2020-02-28")


@ca("v1183 phiếu đã ghi sổ, đang huỷ thì không đổi kho")
def _da_ghi():
	la("đã ghi sổ", _chay(_phieu(docstatus=1)), [PASTRY_NL, PASTRY_NL, "Kho Khác Thử - TV", None])


@ca("v1183 phiếu bị xoá dòng bao bì so với lệnh: nhắc người bấm, báo Kế toán sau ghi sổ, không chặn; mã thay thế tính là có")
def _thieu():
	la("thuần", B.thieu_bao_bi(["A", "B", "B", "", "C"], ["A", None]), ["B", "C"])
	tin, bao = [], []
	from vagabond import kenh_zalo
	d = _phieu(name="PSX-THU-1")
	can = ["MON00001", "BAOBI00001", "BAOBI00003"]
	la_bb = lambda ma: (lambda m: str(m).startswith("BAOBI"))
	lenh = {"skip_transfer": 1, "from_wip_warehouse": 0, "source_warehouse": PASTRY_NL}
	with _gia(), um.patch.object(B, "_bo_loc_bao_bi", la_bb), um.patch.object(B, "_ten_ma", lambda ds: ", ".join(ds)), \
			um.patch.object(frappe, "get_all", lambda dt, **k: can, create=True), \
			um.patch.object(frappe.db, "get_value", lambda dt, ten, cot, **k: {c: lenh[c] for c in cot}, create=True), \
			um.patch.object(frappe, "msgprint", lambda c, **k: tin.append(k.get("title")), create=True), \
			um.patch.object(kenh_zalo, "bao", lambda *a, **k: bao.append((a, k))):
		B.phieu_dat_kho(d)
		B.phieu_thieu_bao_bi(d)
		dung("nhắc người bấm", "Phiếu thiếu bao bì so với lệnh" in tin)
		la("báo Kế toán một tin", [(k["ma_tin"], "BAOBI00003" in str(a), "BAOBI00001" in str(a)) for a, k in bao], [("kt_sx_thieu_bao_bi", True, False)])
		d["items"][2].update(item_code="BAOBI00009", original_item="BAOBI00003")
		B.phieu_thieu_bao_bi(d)
		la("mã thay thế: đủ, không báo thêm", len(bao), 1)
	la("tin đã khai", kenh_zalo.TIN["kt_sx_thieu_bao_bi"][3:], ("viec", "kho"))


@ca("v1015 hook đăng ký đúng: lệnh validate sau gan_kho_nguon, phiếu before_validate sau gan_kho_thanh_pham và trước hook lô, không trên \"*\"")
def _hook():
	from vagabond import hooks
	wo = hooks.doc_events["Work Order"]["validate"]
	se = hooks.doc_events["Stock Entry"]["before_validate"]
	la("lệnh", wo.index("vagabond.bao_bi_sx.lenh_dat_kho") > wo.index("vagabond.kho_san_xuat.gan_kho_nguon"), True)
	la("phiếu", se.index("vagabond.bao_bi_sx.phieu_dat_kho") > se.index("vagabond.kho_san_xuat.gan_kho_thanh_pham"), True)
	# Codex PR 990: lô và mã thay thế phải đọc tồn ở kho bao bì đã đổi.
	la("phiếu trước hook lô, mã thay thế", se.index("vagabond.bao_bi_sx.phieu_dat_kho") < min(
		se.index("vagabond.lo_hang.thay_ma_khong_lo"), se.index("vagabond.lo_hang.gan_lo")), True)
	la("không trên *", "bao_bi_sx" in str(hooks.doc_events.get("*", "")), False)


@ca("v1015 thiếu hộp ở kho nhận bánh: câu báo nêu đúng kho đang thiếu, không đổ cho kho bếp")
def _cau_thieu():
	from vagabond import kho_san_xuat as ksx
	from vagabond import tin_kho as tk

	items = [{"ma": "MON00001", "ten": "Bột thử", "can": 2, "dvt": "Gram", "kho": PASTRY_NL},
		{"ma": "BAOBI00001", "ten": "Hộp thử", "can": 3, "dvt": "Cái", "kho": SALES}]
	ton = {("MON00001", PASTRY_NL): 10, ("BAOBI00001", SALES): 1}
	gia = {("MON00001", PASTRY_NL): 100, ("BAOBI00001", SALES): 100}
	t = tk.gom_thieu_ton(items, ton, gia)
	la("chỉ hộp thiếu, kèm kho", [(x["ten"], x["kho"]) for x in t], [("Hộp thử", SALES)])
	cau = ksx.cau_thieu_nvl("LSX-1", t, [x["kho"] for x in t])
	la("câu nêu kho Sales", "kho Kho Sales Thử chưa đủ" in cau, True)
	la("không nêu kho bếp", "Pastry" in cau, False)
	la("hai kho cùng thiếu", "Pastry - Nguyên liệu và Kho Sales Thử" in ksx.cau_thieu_nvl("LSX-1", t, [PASTRY_NL, SALES]), True)
	la("chuỗi một kho như cũ", "kho Pastry - Nguyên liệu chưa đủ" in ksx.cau_thieu_nvl("LSX-1", t, PASTRY_NL), True)


@ca("v1015 hoàn tất lệnh hỏng vì thiếu hộp ở kho Sales: câu ném ra nêu kho Sales dù dòng đầu phiếu ở kho bếp")
def _loi_thieu():
	from vagabond import kho_san_xuat as ksx
	from vagabond import loi_csdl
	from vagabond import tin_kho as tk

	thieu = [{"ten": "Hộp thử", "sl": 3, "dvt": "Cái", "ghi": "kho đang có 1", "kho": SALES}]
	doc = Doi(items=[Doi(s_warehouse=PASTRY_NL), Doi(s_warehouse=SALES)])
	loi = frappe.ValidationError("Insufficient Stock")
	with um.patch.object(tk, "la_loi_ton_loi", lambda e: True), \
			um.patch.object(tk, "kiem_thieu_ton", lambda d: thieu), \
			um.patch.object(loi_csdl, "chet_giao_dich", lambda e: False), \
			um.patch.object(frappe.db, "rollback", lambda *a, **k: None, create=True):
		try:
			ksx._loi_thieu_nvl(loi, doc, "LSX-1")
			cau = ""
		except Exception as e:
			cau = str(e)
	la("nêu kho Sales", "kho Kho Sales Thử chưa đủ" in cau, True)
	la("không đổ cho kho bếp", "Pastry" in cau, False)


@ca("v1023 Codex PR 990 vòng 2: app đọc lệnh đã nộp trước bản này qua doc_lenh, dòng hộp ở kho bếp trả về kho nhận bánh để kiểm tồn và xin kho đúng kho; không lưu")
def _doc_lenh():
	def lenh(docstatus=1, fg=SALES, skip=1, wip=0, kho_hop=PASTRY_NL):
		d = Doi(name="LSX-THU-9", docstatus=docstatus, fg_warehouse=fg, skip_transfer=skip, from_wip_warehouse=wip,
			required_items=[Doi(item_code="MON00001", required_qty=1, source_warehouse=PASTRY_NL),
				Doi(item_code="BAOBI00001", required_qty=1, source_warehouse=kho_hop)])
		d.source_warehouse = PASTRY_NL
		d.quyen, d.luu = [], []
		d.check_permission = lambda q: d.quyen.append(q)
		d.save = d.db_update = lambda *a, **k: d.luu.append(1)
		d.as_dict = lambda: {"name": d.name, "required_items": [dict(item_code=x.item_code,
			source_warehouse=x.source_warehouse) for x in d.required_items]}
		return d

	def doc(d):
		with _gia(), \
				um.patch.object(frappe, "get_doc", lambda dt, ten: d, create=True):
			return [x["source_warehouse"] for x in B.doc_lenh("LSX-THU-9")["required_items"]], d

	kho, d = doc(lenh())
	la("lệnh cũ: hộp về Kho Sales, bột giữ bếp", kho, [PASTRY_NL, SALES])
	la("kiểm quyền đọc, không lưu", (d.quyen, d.luu), (["read"], []))
	la("lệnh qua kho dở dang: giữ", doc(lenh(wip=1))[0], [PASTRY_NL, PASTRY_NL])
	la("bánh nhập kho bếp: giữ", doc(lenh(fg=PASTRY_TP))[0], [PASTRY_NL, PASTRY_NL])
	la("hộp người chọn kho khác: giữ", doc(lenh(kho_hop="Kho Khác Thử - TV"))[0], [PASTRY_NL, "Kho Khác Thử - TV"])
	la("lệnh nháp: trả nguyên (hook lưu đã đặt)", doc(lenh(docstatus=0))[0], [PASTRY_NL, PASTRY_NL])
	import os
	js = open(os.path.join(os.path.dirname(B.__file__), "public", "js", "bep", "05-san-xuat.js"), encoding="utf-8").read()
	la("màn sản xuất không còn đọc lệnh thẳng bằng frappe.client.get", "doctype: 'Work Order', name:" in js, False)
	la("đọc qua doc_lenh", js.count("mfgDocLenh(") >= 5, True)


@ca("v1183 Codex #1183: hoàn tất cả nhóm lệnh: lệnh sau xét trên phần tồn lệnh trước để lại, theo đúng số làm lần này; lệnh chưa tới lượt không đọc, không giữ tồn")
def _nhom():
	import json

	def lenh(ten, qty=4, docstatus=1, fg=SALES, da=0):
		d = Doi(name=ten, docstatus=docstatus, qty=qty, fg_warehouse=fg, skip_transfer=1, from_wip_warehouse=0, source_warehouse=PASTRY_NL,
			required_items=[Doi(item_code="BAOBI00001", required_qty=qty, consumed_qty=da, source_warehouse=PASTRY_NL)])
		d.check_permission = lambda q: quyen.append((ten, q))
		d.as_dict = lambda: d.required_items[0].source_warehouse
		return d

	def chay(ds, so, bep=5, sales=10):
		theo = {d.name: d for d in ds}
		with _gia({("BAOBI00001", PASTRY_NL): bep, ("BAOBI00001", SALES): sales}), \
				um.patch.object(frappe, "parse_json", json.loads, create=True), \
				um.patch.object(frappe, "get_doc", lambda dt, ten: theo[ten], create=True):
			return B.doc_lenh_nhom(json.dumps([{"ten": d.name, "so": s} for d, s in zip(ds, so)]))

	quyen = []
	la("bếp có 5, hai lệnh cùng cần 4: lệnh hai sang Sales", chay([lenh("L1"), lenh("L2")], [4, 4]), [PASTRY_NL, SALES])
	la("kiểm quyền đọc từng lệnh", quyen, [("L1", "read"), ("L2", "read")])
	la("lệnh nháp cũng vậy", chay([lenh("L1", docstatus=0), lenh("L2", docstatus=0)], [4, 4]), [PASTRY_NL, SALES])
	la("lần này làm 2 và 3 thì bếp đủ cả hai", chay([lenh("L1"), lenh("L2")], [2, 3]), [PASTRY_NL, PASTRY_NL])
	la("lệnh đã làm dở vẫn tính theo số lần này", chay([lenh("L1", da=3), lenh("L2")], [4, 4]), [PASTRY_NL, SALES])
	la("lệnh chưa tới lượt không giữ tồn", chay([lenh("L1"), lenh("L2")], [0, 4]), [None, PASTRY_NL])
	la("lệnh nhập kho bếp giữ kho và vẫn trừ vào phần còn", chay([lenh("L1", fg=PASTRY_TP), lenh("L2")], [4, 4]), [PASTRY_NL, SALES])


@ca("v1023 Codex PR 990 vòng 3: phiếu hoàn tất app dựng qua phieu_tu_lenh đã mang kho nhận bánh ở dòng hộp, nên dòng xin kho tổng sau lỗi thiếu hàng không xin hộp về bếp")
def _phieu_tu_lenh():
	import sys
	import types

	se = {"docstatus": 0, "purpose": "Manufacture", "work_order": "LSX-THU-9", "items": [
		{"item_code": "MON00001", "s_warehouse": PASTRY_NL, "is_finished_item": 0},
		{"item_code": "BAOBI00001", "qty": 1, "s_warehouse": PASTRY_NL, "is_finished_item": 0},
		{"item_code": "MON00009", "t_warehouse": SALES, "is_finished_item": 1}]}
	goi = []
	ten = "erpnext.manufacturing.doctype.work_order.work_order"
	mo = types.ModuleType(ten)
	mo.make_stock_entry = lambda wo, purpose, qty=None: goi.append((wo, purpose, qty)) or se
	cha = {}
	for i in range(1, ten.count(".") + 1):
		k = ".".join(ten.split(".")[:i])
		cha[k] = sys.modules.get(k)
		sys.modules.setdefault(k, types.ModuleType(k))
	cu = sys.modules.get(ten)
	sys.modules[ten] = mo
	try:
		lenh = {"skip_transfer": 1, "from_wip_warehouse": 0, "source_warehouse": PASTRY_NL}
		with _gia(), \
				um.patch.object(frappe.db, "get_value", lambda dt, t, cot, **k: {c: lenh[c] for c in cot}, create=True), \
				um.patch.object(frappe, "msgprint", lambda *a, **k: dung("không báo msgprint khi chỉ dựng phiếu", False), create=True):
			ra = B.phieu_tu_lenh("LSX-THU-9", 3)
	finally:
		if cu is None:
			sys.modules.pop(ten, None)
		else:
			sys.modules[ten] = cu
		for k, v in cha.items():
			if v is None and k != ten and k in sys.modules and not hasattr(sys.modules[k], "__file__"):
				sys.modules.pop(k, None)
	la("gọi make_stock_entry đúng lệnh, đúng số", goi, [("LSX-THU-9", "Manufacture", 3)])
	la("hộp về Kho Sales, bột giữ bếp", [d.get("s_warehouse") for d in ra["items"]], [PASTRY_NL, SALES, None])
	import os
	js = open(os.path.join(os.path.dirname(B.__file__), "public", "js", "bep", "05-san-xuat.js"), encoding="utf-8").read()
	la("app không còn gọi thẳng make_stock_entry", "work_order.make_stock_entry" in js, False)
