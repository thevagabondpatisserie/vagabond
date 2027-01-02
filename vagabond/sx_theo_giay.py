# -*- coding: utf-8 -*-
"""v1416 Ghi kho bánh bếp Pastry theo Sổ lệnh bếp chụp, phần chạm hệ. Luật và phép tính ở sx_theo_giay_thuan.py.

Chỉ lượt đêm của may_ghi_sx gọi `chay`, trong khoá và cờ của lượt đó. Giấy do giay_bep_zalo đọc sẵn từ nhóm Zalo bếp.

KHÔNG GHI HAI LẦN
-----------------
Số trên tờ là số CUỐI của ngày đó. Máy chỉ ghi phần sổ còn thiếu so với tờ:
  - nhập kho: bớt mọi phiếu sản xuất bánh đó trong ngày, dù Khải bấm tay hay máy ghi theo số bán;
  - chuyển: bớt bánh đã vào kho nơi nhận trong ngày, dù là phiếu chuyển tay hay bánh máy nhập thẳng vào đó.
Phiếu máy ghi muộn cho tờ hôm qua mang ô "Theo Sổ lệnh bếp ngày", để không bị tính vào số của hôm nay. Phiếu máy ghi mà
kế toán đã huỷ vẫn tính là đã ghi: có người đã xem, máy không ghi lại.

Bếp Baker không đi đường này: bếp đó tự bấm lệnh và lập phiếu chuyển hằng ngày."""

from datetime import timedelta

import frappe
from frappe.utils import add_days, flt, get_datetime, getdate

from vagabond import may_ghi_sx as M, sx_theo_giay_thuan as T

BEP = "pastry"
# Gửi muộn tối đa một ngày: lượt đêm đọc tờ của hôm nay và hôm qua.
NGAY_MUON = 1


def moc():
	"""Ngày bắt đầu GHI THẬT theo Sổ lệnh, None là chỉ chạy thử."""
	from vagabond import hach_toan_kho as hk
	return hk._ngay(hk._moc(M.O_GIAY_TU))


def _kho_noi():
	"""{nơi trên tờ: kho nhận}, cùng nguồn với ô Giao in trên tờ."""
	from vagabond import giay_bep
	return giay_bep.kho_cua_o_giao()


def _kho_bep():
	from vagabond import kho_san_xuat as ksx
	return ksx.ten_kho_cua(BEP, ksx.THANH_PHAM, ksx.KHO_GOC[ksx.KHO_GOC.rfind(" - "):])


def _cac_to(ngay):
	"""Các lượt giấy bếp đã đọc, cũ trước."""
	from vagabond import giay_bep_so_banh as G, giay_bep_zalo as Z
	return [{"luc": get_datetime(r.luc), "to": G._json(r.kq or "[]") or [], "banh": G._json(r.banh or "[]") or [], "khoa": G._json(r.khoa or "[]") or []}
		for r in frappe.get_all(Z.DT, filters={"luc": [">=", add_days(ngay, -NGAY_MUON - 1)], "trang_thai": Z.XONG},
			fields=["luc", "kq", "banh", "khoa"], order_by="luc asc, creation asc", limit_page_length=0)]


def _da_ghi(cac_ma, ngay, kho_bep):
	"""({mã: số đã nhập từ sản xuất}, {(mã, kho): số đã vào kho đó}) cho bánh của ngày làm `ngay`."""
	lam, vao = {}, {}
	if not cac_ma:
		return lam, vao
	for ma, kho, tu, la_tp, sl in frappe.db.sql("""select d.item_code, d.t_warehouse, d.s_warehouse, d.is_finished_item, sum(d.transfer_qty)
			from `tabStock Entry Detail` d join `tabStock Entry` e on e.name = d.parent
			where d.item_code in %(ma)s and ifnull(d.t_warehouse, '') != '' and ifnull(e.vgb_so_lenh_ngay, e.posting_date) = %(ngay)s
				and (e.docstatus = 1 or (e.docstatus = 2 and e.vgb_may_ghi_sx = 1))
				and ((e.purpose in ('Manufacture', 'Repack') and d.is_finished_item = 1) or (e.purpose = 'Material Transfer' and d.s_warehouse = %(bep)s))
			group by d.item_code, d.t_warehouse, d.s_warehouse, d.is_finished_item""",
			{"ma": tuple(sorted(cac_ma)), "ngay": ngay, "bep": kho_bep}):
		if la_tp:
			lam[ma] = lam.get(ma, 0) + flt(sl)
		vao[(ma, kho)] = vao.get((ma, kho), 0) + flt(sl)
	return lam, vao


def _ton(ma, kho):
	"""Đọc có khoá: số chuyển đi không được vượt bánh đang có ở kho bếp."""
	r = frappe.db.sql("select actual_qty from tabBin where item_code = %s and warehouse = %s for update", (ma, kho))
	return flt(r[0][0]) if r else 0.0


def _them(kq, ma, noi, so, cau):
	"""Mỗi món mỗi nơi một dòng lệch, nhiều lý do thì nối lại."""
	cu = kq["lech"].get((ma, noi))
	if cu and cau in cu[1]:
		return
	kq["lech"][(ma, noi)] = (max(so, cu[0]) if cu else so, "%s; %s" % (cu[1], cau) if cu else cau)


def chay_an_toan(ngay, commit=True, ca=None):
	"""Phần theo tờ hỏng thì đêm đó vẫn phải ghi theo số bán: lùi phần dở, ghi lỗi, đi tiếp."""
	try:
		return chay(ngay, commit, ca)
	except Exception:
		if not commit:
			raise
		from vagabond.lo_hang import lui_diem_luu
		tb = frappe.get_traceback()
		lui_diem_luu()
		frappe.log_error(tb, "sx_theo_giay: lượt đêm hỏng")
		frappe.db.commit()
		return {"lech": {("", ""): (1, "phần ghi theo Sổ lệnh bị lỗi, đêm nay ghi theo số bán")}}


def chay(ngay, commit=True, ca=None):
	"""Ghi phần sổ còn thiếu so với Sổ lệnh. Trả {"lam": {mã: số}, "phieu": [phiếu chuyển], "lech": {(mã, nơi): (số, câu)},
	"ro": {mã: {ngày làm}}} của các dòng đã ghi theo tờ, để phần Kiểm bánh ngày đó không ghi lại.

	ca: dữ liệu của ca kiểm {"cac", "kho_bep", "noi", "tu", "bep_cua"}; None là đọc thật.

	Ô ngày trống hay chưa tới thì chỉ chạy thử: báo số sẽ ghi, không ghi kho. Anh Việt chốt chạy thử ĐẠT mới ghi thật, nên không có
	đường tự chuyển từ thử sang thật: người đã so bản thử với ảnh mới điền ngày (QA #1509)."""
	ca = ca or {}
	kq = {"lam": {}, "phieu": [], "lech": {}, "ro": {}}
	tu = ca["tu"] if "tu" in ca else moc()
	from vagabond import kho_san_xuat as ksx
	nay, tu = getdate(ngay), getdate(tu) if tu else None
	kho_bep, noi = ca.get("kho_bep") or _kho_bep(), ca.get("noi") or _kho_noi()
	if not kho_bep or not frappe.db.exists("Warehouse", {"name": kho_bep, "is_group": 0, "disabled": 0}):
		return kq
	cac, bep_cua = ca["cac"] if "cac" in ca else _cac_to(nay), ca.get("bep_cua") or ksx._bep_cua_mon
	thu = not tu or tu > nay
	for i in range(NGAY_MUON, -1, -1):
		d = nay - timedelta(days=i)
		if not thu and d < tu:
			continue
		to = {ma: x for ma, x in T.gop(cac, d).items() if (bep_cua(ma) or "") == BEP}
		if to and thu and not any(x["giao"] for x in to.values()):
			_them(kq, "", "", len(to), "chạy thử: %s" % T.LD_CHUA_GIAO)
		elif to:
			_mot_ngay(kq, d, ngay, to, kho_bep, noi, commit, thu)
	for cau in T.to_hong(cac, nay, max(nay - timedelta(days=NGAY_MUON), tu) if not thu else nay - timedelta(days=NGAY_MUON)):
		_them(kq, "", "", 1, cau)
	return kq


def _chan_thu(ma, kho):
	"""Chạy thử không ghi sổ nên chỉ biết các chỗ chặn sẵn của _lam_mot_banh; nguyên liệu đủ hay thiếu thì chưa kiểm."""
	bom = M._cong_thuc(ma)
	if not bom:
		return M.LD_KHONG_CT
	if M._lenh_mo(ma):
		return M.LD_LENH_MO
	return "" if M._kho_nguon(ma, bom, frappe.db.get_value("Warehouse", kho, "company")) else M.LD_KHO_NGUON


def _mot_ngay(kq, d, ngay, to, kho_bep, noi, commit, thu):
	from vagabond import moc_dem, nhat_ky_dong_bo as nk
	da_lam, vao = _da_ghi(set(to), d, kho_bep)
	dem = moc_dem.cac_lan_dem({(ma, k) for ma in to for k in [kho_bep, *noi.values()]}, M._luc(d, "00:00:00"))
	chuyen, da_dau = {}, M._da_ghi_theo_to(set(to), d)
	for ma, x in sorted(to.items()):
		if x["nhac"]:
			_them(kq, ma, "", x["so"], "; ".join(x["nhac"]))
			continue
		da_giao = {k: vao.get((ma, kho), 0) for k, kho in noi.items()}
		for so, cau in T.lech_giay(x, da_lam.get(ma, 0), da_giao):
			_them(kq, ma, "", so, cau)
		lam, can = T.con_lam(x["so"], da_lam.get(ma, 0)), {k: T.con_lam(x["giao"].get(k) or 0, da_giao.get(k)) for k in T.NOI}
		la = [k for k in T.NOI if can[k] and k not in noi]
		if la:
			_them(kq, ma, la[0], can[la[0]], "chưa khai kho của %s" % T.TEN_NOI[la[0]])
		# Đã đếm bánh ở kho bếp hay kho nhận thì số đếm có thể đã gồm bánh này: ghi thêm là cộng hai lần.
		if (lam or any(can.values())) and any(dem.get((ma, kho)) for kho in [kho_bep, *(noi[k] for k in T.NOI if can[k] and k in noi)]):
			_them(kq, ma, "", x["so"], T.LD_DEM % T._vn(d))
			continue
		if thu:
			if lam or any(can.values()):
				_them(kq, ma, "", x["so"], T.cau_thu(lam, can, _chan_thu(ma, kho_bep) if lam else ""))
			continue
		# Dấu để các đêm sau không ghi lại ngày này theo Kiểm bánh. Lưu TRƯỚC khi ghi kho, cùng lần commit; không lưu được thì không ghi.
		if str(d) not in da_dau.get(ma, ()) and not nk.ghi(M.NHIP, str(d), M.DAU_GIAY, ma, "Ghi kho theo Sổ lệnh bếp"):
			_them(kq, ma, "", x["so"], "chưa lưu được dấu đã ghi, đêm sau ghi lại")
			continue
		kq["ro"].setdefault(ma, set()).add(str(d))
		if lam:
			frappe.flags[M.CO_GIAY] = str(d)
			try:
				# Tờ không ghi giờ làm: coi như xong trong ngày, so với lần đếm nguyên liệu như phần dư của Kiểm bánh.
				dat, ly_do, _hd = M._lam_mot_banh(ma, kho_bep, lam, ngay, commit, [((M._luc(d, "23:59:59"), ""), lam)])
			finally:
				frappe.flags[M.CO_GIAY] = None
			if dat:
				kq["lam"][ma] = kq["lam"].get(ma, 0) + dat
			if lam - dat > T.LI:
				_them(kq, ma, "", lam - dat, "chưa nhập đủ theo tờ: %s" % (ly_do or "chưa rõ lý do"))
		di, thieu = T.chia_giao({k: v for k, v in x["giao"].items() if k in noi}, da_giao, _ton(ma, kho_bep))
		for k, so in di.items():
			chuyen.setdefault(k, {})[ma] = so
		for k, so in thieu.items():
			_them(kq, ma, k, so, "chưa chuyển đủ sang %s vì kho bếp không còn bánh" % T.TEN_NOI[k])
	from vagabond.tu_chuyen_nvl import _lap_tung_phan
	for k in T.NOI:
		if k not in chuyen:
			continue
		ten, hong = _lap_tung_phan(kho_bep, noi[k], chuyen[k], "Máy tự ghi đêm %s theo Sổ lệnh bếp ngày %s." % (ngay, d), None,
			"Chuyển bánh theo số giao bếp ghi.", {M.O_GIAY_NGAY: str(d)})
		kq["phieu"] += ten
		for ma, loi in hong.items():
			_them(kq, ma, k, chuyen[k][ma], "chưa chuyển được sang %s: %s" % (T.TEN_NOI[k], loi))
		if commit:
			frappe.db.commit()


def them_lech_ban(kq, da_lam, phan):
	"""Bánh của ngày có tờ mà vẫn phải làm thêm cho HOÁ ĐƠN ngày đó: bán nhiều hơn số bếp ghi, người xem lại.

	da_lam: {(mã, kho): {hoá đơn: số}}, phan: {(mã, kho): [((giờ bán, hoá đơn), số)]}. Phần làm theo Kiểm bánh không có hoá đơn."""
	them = {}
	for (ma, kho), cac in (da_lam or {}).items():
		ngay = {hd: str(luc)[:10] for (luc, hd), _so in (phan or {}).get((ma, kho)) or ()}
		them[ma] = them.get(ma, 0) + sum(so for hd, so in cac.items() if hd and ngay.get(hd) in (((kq or {}).get("ro") or {}).get(ma) or ()))
	for ma, so in them.items():
		if so > T.LI:
			_them(kq, ma, "", so, "bán nhiều hơn số bếp ghi, máy nhập thêm %s theo số bán" % T._g(so))


def nhan_lech(tu, den):
	"""Dòng cho BC18: nơi nhận đếm khác số giao trên phiếu máy lập theo Sổ lệnh."""
	from vagabond import nhan_dieu_chuyen as N
	ra = []
	for p in frappe.get_all("Stock Entry", filters={"docstatus": 1, "purpose": "Material Transfer", M.O_GIAY_NGAY: ["between", [str(tu), str(den)]],
			"vgb_nhan_tt": ["is", "set"], "vgb_nhan_da_xu_ly": 0}, fields=["name", "to_warehouse"], order_by="creation asc", limit_page_length=0):
		dong = frappe.get_all("Stock Entry Detail", filters={"parent": p.name}, fields=["name", "item_code", "item_name", "qty", "uom", "stock_uom",
			"transfer_qty", "conversion_factor", "material_request_item", "vgb_sl_nhan"], order_by="idx asc", limit_page_length=0)
		for x in N.cac_dong_lech([N._so_dem(n, N._nhan_da_khai(n)) for n in N.gom_theo_ma([N._dong_phieu(d) for d in dong])]):
			ra.append({"ma": x["ma"], "ten": x["ten"] or x["ma"], "sl": abs(flt(x["lech"])), "dvt": x.get("dvt") or dong[0].stock_uom or "",
				"ly_do": "bếp giao %s, %s đếm %s (phiếu %s)" % (T._g(x["giao"]), str(p.to_warehouse).rsplit(" - ", 1)[0], T._g(x["nhan"]), p.name)})
	return ra
