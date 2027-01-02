# -*- coding: utf-8 -*-
"""v1170: máy tự chuyển nguyên liệu bếp còn thiếu trong lượt tự ghi sản xuất mỗi đêm.

VÌ SAO CÓ TỆP NÀY
-----------------
Chạy thử số ngày 28/12/2026: khoảng một nửa số bánh máy không ghi được chỉ vì sổ kho bếp thiếu
vài gram một món, trong khi Kho tổng hay Lab còn. Bếp đã lấy hàng mà không ai lập phiếu chuyển.

LUẬT (anh Việt 28/12/2026): "Khi chuyển từ kho tổng thì có những cái như kiểu là rượu là một chai
750ml thì phải chuyển cả chai, đừng làm cho kho tổng bị lẻ."
  - Kho tổng 307: chỉ đi nguyên chai, bao, hộp theo quy cách khai trên món. Sổ Kho tổng đang có
    phần lẻ đủ dùng thì chuyển hết phần lẻ đó trước. Món chưa khai quy cách thì KHÔNG tự chuyển.
  - Lab và kho nguyên liệu của bếp kia: hàng đã mở, chuyển đúng số thiếu.
  - Chỉ chuyển khi các kho cộng lại ĐỦ cho cả lệnh; không đủ thì không chuyển gì.
  - Phiếu nằm chung điểm lưu với lệnh sản xuất: lệnh hỏng thì phiếu chuyển cũng lùi.

v1230 (anh Việt chọn "Máy tự ghi cho quầy D1" 30/12/2026): món pha tại quầy cũng vậy. Quầy đã dùng nguyên
liệu, túi sốt của Lab mà không ai lập phiếu chuyển nên hoá đơn treo "Chưa trừ kho". Lượt đêm chuyển phần các
hoá đơn còn thiếu về kho quầy, sau khi các bếp lấy xong phần của mình (chuyen_ve_quay). Khác với bếp: món nào
có thì chuyển món đó, vì hoá đơn trừ được từng món.

Chỉ lượt đêm của may_ghi_sx gọi tệp này. Bếp tự bấm Hoàn tất vẫn theo v655: thiếu thì gửi phiếu
xin, máy không lấy hộ. Đường ghi phiếu dùng chung xuat_kho.lap_phieu_chuyen.
"""

import math

import frappe
from frappe.utils import flt

LI = 0.0005
LD_KHOP = "ở kho xuất đã kiểm kê khớp sổ sau lúc lấy hàng, kế toán xem lại hàng lấy từ đâu"
# Điểm bán được máy chuyển nguyên liệu về. Anh Việt mới duyệt District 1 (30/12/2026); thêm điểm phải hỏi anh.
DIEM_DUOC_CHUYEN = ("TCV",)
CO_PHAN = "vgb_phan_ban"  # [(lúc bán, số bánh)] của lệnh đang ghi, may_ghi_sx đặt


# ------------------------------------------------------------ phần thuần

def quy_cach(goi_y, dvt_kho, quy_doi=None):
	"""THUẦN: một chai, bao, hộp là bao nhiêu đơn vị kho. 0 là chưa khai quy cách.

	goi_y: {"dvt", "he_so"} của don_vi_mua.cua_mon. Mua theo thùng mà có khai túi, chai bên trong
	thì tính theo túi, chai: kho mở thùng giao túi được, không ai xẻ túi. Mua theo Gram, Kg, Lít (kể cả
	trùng đơn vị kho) thì đó không phải bao gói: tìm bao, túi khai trên món, không có thì coi là chưa khai."""
	from vagabond.ten_hang_ncc import _DON_VI_DO, khoa
	dvt, hs = (goi_y or {}).get("dvt") or dvt_kho, flt((goi_y or {}).get("he_so"))
	do, thung = khoa(dvt) in _DON_VI_DO, ("thùng", "thung")
	if do or khoa(dvt) in thung:
		goi = {khoa(k): flt(v) for k, v in (quy_doi or {}).items() if khoa(k) not in _DON_VI_DO and flt(v) > 0}
		trong = [v for k, v in goi.items() if k not in thung and (do or v < hs)]
		return max(trong or [v for k, v in goi.items() if do] or [0.0 if do else hs])
	if hs > 0 and khoa(dvt) != khoa(dvt_kho):
		return hs
	return 1.0 if dvt_kho and khoa(dvt_kho) not in _DON_VI_DO else 0.0


def ma_duoc_lay(ma, cung, dang_xin):
	"""THUẦN: được chuyển những mã nào cho món `ma`, khi kho nhận đang có phiếu xin chờ giao.

	cung: mã theo hãng thay được; dang_xin: {mã đang chờ giao}. ERPNext chỉ đối trừ phiếu xin ĐÚNG mã,
	nên đang xin mã nào thì chỉ chuyển mã đó: chuyển mã khác thì phiếu xin treo, Kho tổng giao thêm lần
	nữa. Đang xin từ hai mã trở lên thì để kho giao. Trả [mã], rỗng là chưa chuyển được (Codex #1167)."""
	nhom = [ma] + [c for c in cung or [] if c != ma]
	xin = [m for m in nhom if m in (dang_xin or ())]
	return nhom if not xin else xin if len(xin) == 1 else []


def so_nguyen_goi(thieu, ton, goi):
	"""THUẦN: số rời Kho tổng để bù `thieu`, luôn để lại nguyên gói. Có thể ít hơn `thieu` khi kho không đủ."""
	thieu, ton, goi = flt(thieu), flt(ton), flt(goi)
	if thieu <= LI or ton <= LI or goi <= 0:
		return 0.0
	le = round(ton - math.floor(ton / goi + 1e-6) * goi, 6)
	if le > LI and le + LI >= thieu:
		return le
	so = round(math.ceil(thieu / goi - 1e-6) * goi, 6)
	return so if so <= ton + LI else ton


def chia_nguon(xin, nguon, ton, goi, kho_goc, ma_cung=None):
	"""THUẦN: lấy phần thiếu ở đâu, bao nhiêu. Trả {(kho xuất, kho nhận): {mã: số}}, hoặc None khi các
	kho cộng lại vẫn không đủ một món nào đó.

	xin: [{ma, kho, thieu}]; nguon: các kho xuất theo thứ tự ưu tiên; ton: {(mã, kho): tồn};
	goi: {mã: quy cách}; ma_cung: {mã chung: [các mã được lấy, kể cả chính nó]}, không khai là chỉ chính nó."""
	xin = [dict(x, phan=[((None,), flt(x["thieu"]))]) for x in xin or []]
	ra, het = chia_theo_dem(xin, nguon, lambda m, kho, moc: (ton or {}).get((m, kho)), goi, kho_goc, None, ma_cung)
	return None if het else {k[:2]: v for k, v in ra.items()}


def phan_thieu(thieu, can, phan):
	"""THUẦN: phần nguyên liệu bếp thiếu thuộc bánh của lần bán nào. Trả [((lúc bán,), số)] cũ trước.

	can: số cả phiếu cần; phan: [(lúc bán, số bánh)] của phiếu, không có là không rõ lúc bán. Tồn bếp đang
	có dùng cho bánh bán trước, phần thiếu là của bánh bán sau, như chia_ngay."""
	from vagabond.may_ghi_sx import chia_ngay
	tong = sum(so for _, so in phan or [])
	if tong <= 0:
		return [((None,), thieu)]
	can, theo = max(flt(can), flt(thieu)), {}
	for luc, so in phan:
		theo[(luc,)] = theo.get((luc,), 0.0) + can * so / tong
	return chia_ngay(thieu, theo, (None,))


def theo_thu_tu(chia):
	"""THUẦN: các nhóm phiếu, giờ ghi sớm trước, giờ của lượt sau cùng."""
	return sorted((chia or {}).items(), key=lambda x: (x[0][2] is not None and (0, x[0][2]) or (1,), x[0][:2]))


def con_thieu_o_quay(can, ton):
	"""THUẦN: phần kho quầy còn thiếu, thuộc lần bán nào. Trả [{ma, kho, phan: [(khoá, số)]}] cũ trước.

	can: {(mã, kho quầy): {(lúc bán, hoá đơn): số còn phải trừ}}; ton: {(mã, kho quầy): tồn}. Tồn đang có
	trừ cho hoá đơn cũ trước (như lượt trừ bù), nên phần thiếu là của hoá đơn mới nhất ngược lại."""
	from vagabond.may_ghi_sx import chia_ngay
	ra = []
	for k in sorted(can or {}):
		thieu = round(sum(can[k].values()) - max(0.0, flt((ton or {}).get(k))), 6)
		if thieu > LI:
			ra.append({"ma": k[0], "kho": k[1], "phan": chia_ngay(thieu, can[k], None)})
	return ra


def chia_theo_dem(xin, nguon, ton, goi, kho_goc, dem=None, ma_cung=None, khop=()):
	"""THUẦN: chuyển gì, từ kho nào, ghi vào lúc nào. MỘT phép cho cả bếp lẫn quầy.
	Trả ({(kho xuất, kho nhận, mốc): {mã: số}}, {(mã, kho nhận): còn thiếu}).

	xin: [{ma, kho, phan: [((lúc bán, ...), số)]}] cũ trước; ton(mã, kho, mốc) -> tồn dùng được;
	dem: {(mã, kho xuất): [lần kiểm kê, cũ trước]}; ma_cung: như chia_nguon.
	mốc None là giờ ghi của lượt. Kho xuất đã kiểm kê SAU lúc bán thì hàng đã rời kho trước lần đếm,
	số đếm không còn nó: ghi ngay trước lần đếm đó, ghi sau là trừ kho xuất hai lần.
	khop: {(mã, kho xuất, lần đếm)} đếm KHỚP sổ: hàng đã dùng không phải lấy từ sổ kho đó, và ERPNext không có
	dòng điều chỉnh để giữ số đếm, nên không lấy ở kho đó cho phần bán trước lần đếm (Codex #1257)."""
	ra, het = {}, {}
	du = {}  # nguyên chai chuyển cho phần trước còn dư ở kho nhận: phần sau, dòng sau dùng tiếp

	def dung_du(phan, o):
		for p in phan:
			lay = min(p[1], du.get(o, 0.0))
			if lay > 0:
				p[1] -= lay
				du[o] -= lay
	for x in xin or []:
		den, con = x["kho"], [[k[0], flt(so)] for k, so in x["phan"]]
		cac = (ma_cung or {}).get(x["ma"], [x["ma"]])
		for m in cac:
			dung_du(con, (m, den))
		for kho in nguon:
			for m in cac if kho != den else []:
				nhom = {}
				for p in con:
					moc = next((d for d in (dem or {}).get((m, kho), []) if d > p[0]), None)
					if p[1] > LI and (m, kho, moc) not in khop:
						nhom.setdefault(moc, []).append(p)
				for moc in sorted(nhom, key=lambda t: (t is None, t)):
					dung_du(nhom[moc], (m, den))
					can = sum(p[1] for p in nhom[moc])
					co = max(0.0, flt(ton(m, kho, moc)) - sum(v.get(m, 0.0) for k, v in ra.items() if k[0] == kho and k[2] == moc))
					so = so_nguyen_goi(can, co, goi.get(m)) if kho == kho_goc else min(co, can)
					if can <= LI or so <= LI:
						continue
					o = ra.setdefault((kho, den, moc), {})
					o[m] = round(o.get(m, 0.0) + so, 6)
					du[(m, den)] = du.get((m, den), 0.0) + so
					dung_du(nhom[moc], (m, den))
		for m in cac:
			dung_du(con, (m, den))
		thieu = round(sum(p[1] for p in con), 6)
		if thieu > LI:
			het[(x["ma"], den)] = round(het.get((x["ma"], den), 0.0) + thieu, 6)
	return ra, het


# ------------------------------------------------------------ phần chạm hệ

def _kho_nguon():
	"""Kho được lấy bù, theo thứ tự: Kho tổng, Lab, kho nguyên liệu từng bếp."""
	from vagabond import kho_san_xuat as ksx
	from vagabond.ten_btp import KHO_LAB
	ds = [ksx.KHO_GOC, KHO_LAB] + [ksx.ten_kho_cua(b, ksx.NGUYEN_LIEU) for b in ksx.BEP]
	co = set(frappe.get_all("Warehouse", filters={"name": ["in", ds], "disabled": 0, "is_group": 0}, pluck="name"))
	return [k for k in ds if k in co]


def _quy_cach_cua(cac_ma):
	from vagabond import don_vi_mua
	goi_y, quy_doi = don_vi_mua.cua_mon(cac_ma), {}
	for r in frappe.get_all("UOM Conversion Detail", filters={"parent": ["in", sorted(cac_ma)], "parenttype": "Item"},
			fields=["parent", "uom", "conversion_factor"], limit_page_length=0):
		quy_doi.setdefault(r.parent, {})[r.uom] = r.conversion_factor
	return {m: quy_cach(goi_y.get(m), frappe.get_cached_value("Item", m, "stock_uom"), quy_doi.get(m)) for m in cac_ma}


def _ton_khoa(cac_ma, kho):
	"""{(mã, kho): tồn}, khoá dòng tồn: hai phiếu cùng lấy một chai thì phiếu sau đọc số còn lại."""
	from vagabond import kho_san_xuat as ksx
	ton = {(r[0], r[1]): flt(r[2]) for r in frappe.db.sql("""select item_code, warehouse, actual_qty from `tabBin`
		where item_code in %(ma)s and warehouse in %(kho)s order by item_code, warehouse for update""",
		{"ma": tuple(sorted(cac_ma)), "kho": tuple(kho)})}
	# Phiếu ghi trước mốc kiểm kê: tồn tính tại mốc đó, không phải tồn hiện tại.
	return {k: ksx.ton_luc_ghi(*k) for k in ton} if frappe.flags.get(ksx.CO_LUI) else ton


def _dang_xin(cac_ma, kho_nhan):
	"""{mã} còn phần chờ giao về kho nhận trên phiếu yêu cầu chuyển."""
	return {r["ma"] for r in _dong_yeu_cau(cac_ma, "", kho_nhan)}


def _dong_yeu_cau(cac_ma, kho_xuat, kho_nhan):
	"""Dòng phiếu yêu cầu chuyển về kho nhận còn chờ giao: nối vào thì kho không giao lần hai."""
	from vagabond import phieu_xin

	return phieu_xin.dong_moi_kho_xuat(cac_ma, kho_xuat, kho_nhan)


def bu(phieu, ghi_chu=""):
	"""Chuyển phần nguyên liệu, bao bì phiếu hoàn tất còn thiếu về đúng kho phiếu trừ. Trả [tên phiếu chuyển].

	Không đủ thì không chuyển gì; bước hoàn tất sau đó tự báo thiếu món nào như cũ. Không commit."""
	from vagabond import kho_san_xuat as ksx

	xin = ksx._phan_con_thieu([{"ma": d["ma"], "kho": d["kho"], "can": d["can"]} for d in ksx._dong_nguyen_lieu(phieu)])
	if not xin:
		return []
	# Món có công thức là bán thành phẩm: phải làm ra, không kéo từ kho khác.
	if frappe.get_all("BOM", filters={"item": ["in", [x["ma"] for x in xin]], "is_active": 1, "docstatus": 1}, limit_page_length=1):
		return []
	nguon = _kho_nguon()
	if not nguon:
		return []
	hang = ksx._ma_theo_hang({x["ma"] for x in xin})
	hoi = {x["ma"] for x in xin} | {c for cac in hang.values() for c in cac}
	dang_xin, ma_cung = {k: _dang_xin(hoi, k) for k in {x["kho"] for x in xin}}, {}
	for x in xin:
		# Một mã thiếu ở hai kho nhận (hiếm): lấy phần được phép ở cả hai.
		duoc = ma_duoc_lay(x["ma"], hang.get(x["ma"]), dang_xin[x["kho"]])
		ma_cung[x["ma"]] = [m for m in ma_cung.get(x["ma"], duoc) if m in duoc]
	hoi = {m for m in hoi if not ksx._ma_het_han(m)}
	if not hoi:
		return []
	can = {}
	for d in ksx._dong_nguyen_lieu(phieu):
		can[(d["ma"], d["kho"])] = can.get((d["ma"], d["kho"]), 0.0) + flt(d["can"])
	xin = [dict(x, phan=phan_thieu(x["thieu"], can.get((x["ma"], x["kho"])), frappe.flags.get(CO_PHAN))) for x in xin]
	lui = frappe.flags.get(ksx.CO_LUI)
	dem, khop = _dem_kho_xuat(hoi, nguon, xin, lui)
	chia, het = chia_theo_dem(xin, nguon, _ton_theo_moc(_ton_khoa(hoi, nguon)), _quy_cach_cua(hoi), ksx.KHO_GOC, dem, ma_cung, khop)
	if het:
		chia = None
	vuong = sorted({x["ma"] for x in xin if set(ma_cung[x["ma"]]) != {x["ma"], *(hang.get(x["ma"]) or [])}})
	if chia is None and vuong:
		frappe.throw("Kho bếp chưa đủ nguyên liệu: %s đang có phiếu xin chờ giao, kho giao xong thì đêm sau máy ghi tiếp." % ", ".join(
			frappe.get_cached_value("Item", m, "item_name") or m for m in vuong))
	khop = sorted({ma for ma, _ in het if any(m in ma_cung[ma] for m, _, _ in khop)})
	if khop:
		frappe.throw("Kho bếp chưa đủ nguyên liệu: %s %s." % (", ".join(frappe.get_cached_value("Item", m, "item_name") or m for m in khop), LD_KHOP))
	ra = []
	for (tu, den, moc), mon in theo_thu_tu(chia):
		ra.append(_lap(tu, den, mon, "%s Chuyển nguyên liệu kho nhận còn thiếu." % ghi_chu, _truoc(moc) or lui))
	return ra


def _truoc(moc):
	from vagabond.may_ghi_sx import _so_mot_giay_truoc
	return _so_mot_giay_truoc(moc) if moc else None


def _ton_theo_moc(ton):
	"""ton(mã, kho, mốc) cho chia_theo_dem: mốc None đọc số vừa khoá, có mốc thì tồn ngay trước lần đếm."""
	from vagabond.lo_hang import _ton_khong_lo
	return lambda m, kho, moc: _ton_khong_lo(m, kho, _truoc(moc)) if moc else ton.get((m, kho))


def _dem_kho_xuat(cac_ma, nguon, xin, lui=None):
	"""({(mã, kho xuất): [lần kiểm kê]}, {(mã, kho, lần đếm khớp sổ)}) từ lúc bán sớm nhất. Đọc cả Phiếu kiểm
	kê vì món đếm khớp không có dòng sổ kho. Phiếu đang ghi lùi thì lần đếm sau giờ ghi bỏ qua: phiếu đã nằm
	trước lần đếm đó rồi."""
	from vagabond import moc_dem
	from vagabond.may_ghi_sx import _cac_lan_dem, _luc
	cac_luc = [k[0] for x in xin for k, _ in x["phan"] if k[0]]
	if not cac_luc:
		return {}, set()
	toi = _luc(lui["posting_date"], lui["posting_time"]) if lui else None
	theo_so = {}
	for luc, dong in _cac_lan_dem(set(cac_ma), nguon, min(cac_luc)).items():
		for k in dong:
			theo_so.setdefault(k, set()).add(luc.replace(microsecond=0))
	dem, khop = {}, set()
	for k, ds in moc_dem.cac_lan_dem({(m, kho) for m in cac_ma for kho in nguon}, min(cac_luc)).items():
		for luc in sorted({x.replace(microsecond=0) for x in ds}):
			if toi and luc > toi:
				continue
			dem.setdefault(k, []).append(luc)
			if luc not in theo_so.get(k, ()):
				khop.add((*k, luc))
	return dem, khop


def _lap(kho, den, mon, ghi_chu, lui, them=None):
	"""Ghi sổ một phiếu chuyển của máy, vào giờ `lui` nếu có."""
	from vagabond import kho_san_xuat as ksx
	from vagabond import xuat_kho
	from vagabond.may_ghi_sx import O_MAY
	cu = frappe.flags.get(ksx.CO_LUI)
	frappe.flags[ksx.CO_LUI] = lui
	try:
		return xuat_kho.lap_phieu_chuyen(kho, den, [{"ma": m, "sl": s} for m, s in sorted(mon.items())], ghi_chu,
			_dong_yeu_cau(mon, kho, den), cong_ty=frappe.db.get_value("Warehouse", kho, "company"),
			them=dict({O_MAY: 1}, **(them or {}), **(dict(lui, set_posting_time=1) if lui else {})))
	finally:
		frappe.flags[ksx.CO_LUI] = cu


def _can_cua_quay(hd):
	"""{(mã, kho quầy): {(lúc bán, hoá đơn): số}} nguyên liệu theo công thức các hoá đơn còn chờ trừ.

	hd: may_ghi_sx._hoa_don. Chỉ đọc phần nguyên liệu đã chốt lúc ghi sổ (vgb_nvl_ct). Bỏ bánh thành phẩm (bếp
	làm, có đường riêng) và món quầy đã kiểm kê sau lúc bán: số đếm đã gồm, trừ bù cũng bỏ qua phần đó."""
	from vagabond import moc_dem
	from vagabond.may_ghi_sx import _la_banh
	from vagabond.ngay_ban import TRUONG
	from vagabond.tru_nvl_cong_thuc import doc_luu
	from vagabond import diem_ban
	duoc = {(diem_ban.theo_ma(d) or {}).get("kho_tang") for d in DIEM_DUOC_CHUYEN} - {None, ""}
	dong = []
	for o in hd:
		if o["kho"] not in duoc:
			continue
		ct = doc_luu(o.get("vgb_nvl_ct")) or {}
		for d in o["dong"]:
			so = flt(d["can"]) - flt(d["da_tru"])
			if so > LI and (d.get("kho") or o["kho"]) == o["kho"] and (d["ma"], o["kho"]) in ct:
				dong.append((o["name"], (d["ma"], o["kho"]), so))
	if not dong:
		return {}
	banh = _la_banh({k[0] for _, k, _ in dong})
	luc = {r.name: moc_dem.luc_ban(r) for r in frappe.get_all("Sales Invoice", filters={"name": ["in", sorted({d[0] for d in dong})]},
		fields=["name", "posting_date", "posting_time", "creation", TRUONG], limit_page_length=0)}
	dem = moc_dem.cac_lan_dem({k for _, k, _ in dong}, min(luc.values()))
	ra = {}
	for ten, k, so in dong:
		if k[0] in banh or moc_dem.da_nam_trong_dem(luc[ten], dem.get(k)):
			continue
		o = ra.setdefault(k, {})
		o[(luc[ten], ten)] = o.get((luc[ten], ten), 0.0) + so
	return ra


def chuyen_ve_quay(doc_hd, ghi_chu="", commit=True):
	"""Chuyển nguyên liệu món pha tại quầy còn thiếu về kho quầy. Trả {"phieu": [...], "hd": {hoá đơn chờ
	món vừa chuyển}, "chua": {(mã, kho): (số, lý do)}}. Không ném, một món hỏng không kéo món khác.

	doc_hd(): đọc các hoá đơn đang chờ. Đọc hai lần: lần đầu để biết khoá món nào, lần sau đọc lại SAU khoá,
	vì nhịp trừ bù mỗi giờ có thể vừa trừ xong một phần."""
	from vagabond import kho_san_xuat as ksx
	from vagabond.lo_hang import lui_diem_luu
	from vagabond.loi_csdl import chet_giao_dich
	from vagabond import hach_toan_kho as hk
	from vagabond.may_ghi_sx import O_DUNG_QUAY
	kq = {"phieu": [], "hd": set(), "chua": {}}
	if flt(hk._moc(O_DUNG_QUAY)):
		return kq
	nguon = _kho_nguon()
	khoa = set(_can_cua_quay(doc_hd()))
	if not khoa or not nguon:
		return kq
	if commit:
		frappe.db.commit()
	try:
		cac_ma, quay = {m for m, _ in khoa}, {k for _, k in khoa}
		ton = _ton_khoa(cac_ma, sorted(set(nguon) | quay))
		can = {k: v for k, v in _can_cua_quay(doc_hd()).items() if k in khoa}
		xin, hang = [], ksx._ma_theo_hang(cac_ma)
		dang_xin = {k: _dang_xin(cac_ma | {c for ds in hang.values() for c in ds}, k) for k in quay}
		for x in con_thieu_o_quay(can, ton):
			if x["ma"] not in ma_duoc_lay(x["ma"], hang.get(x["ma"]), dang_xin[x["kho"]]):
				ly_do = "đang có phiếu xin mã khác cùng loại chờ giao"
			elif ksx._ma_het_han(x["ma"]):
				ly_do = "mã đã ngừng dùng"
			else:
				xin.append(x)
				continue
			kq["chua"][(x["ma"], x["kho"])] = (round(sum(s for _, s in x["phan"]), 6), ly_do)
		if xin:
			mon_xin = {x["ma"] for x in xin}
			dem, khop = _dem_kho_xuat(mon_xin, nguon, xin)
			chia, het = chia_theo_dem(xin, nguon, _ton_theo_moc(ton), _quy_cach_cua(mon_xin), ksx.KHO_GOC, dem, None, khop)
			for k, so in het.items():
				kq["chua"][k] = (so, LD_KHOP if any(m == k[0] for m, _, _ in khop) else "các kho không còn, hoặc Kho tổng còn mà món chưa khai chai, bao")
			thieu = {(x["ma"], x["kho"]): round(sum(so for _, so in x["phan"]), 6) for x in xin}
			for (kho, den, moc), mon in theo_thu_tu(chia):
				ten, hong = _lap_tung_phan(kho, den, mon, ghi_chu, _truoc(moc))
				kq["phieu"] += ten
				for m in mon:
					if m in hong:
						kq["chua"][(m, den)] = (min(mon[m], thieu[(m, den)]), hong[m])  # số quầy thiếu, không phải số cả chai
					else:
						kq["hd"].update(hd for _, hd in can[(m, den)])
		if commit:
			frappe.db.commit()
	except Exception as e:
		if not commit:
			raise
		tb = frappe.get_traceback()
		lui_diem_luu()
		if not chet_giao_dich(e):
			frappe.log_error(tb, "tu_chuyen_nvl: chuyển về quầy")
			frappe.db.commit()
		return {"phieu": [], "hd": set(), "chua": {}}
	return kq


def _lap_tung_phan(kho, den, mon, ghi_chu, lui, duoi="Chuyển nguyên liệu quầy đã dùng theo số bán.", them=None):
	"""Một phiếu cho cả nhóm; ERPNext từ chối thì thử từng món. Trả ([tên phiếu], {mã hỏng: lý do})."""
	from vagabond.lo_hang import lui_diem_luu
	from vagabond.loi_csdl import chet_giao_dich
	from vagabond.may_ghi_sx import gon_ly_do

	def mot_lan(phan):
		diem = "vgb_quay_" + frappe.generate_hash(length=10)
		frappe.db.savepoint(diem)
		try:
			return _lap(kho, den, phan, "%s %s" % (ghi_chu, duoi), lui, them), ""
		except Exception as e:
			if chet_giao_dich(e):
				raise
			tb = frappe.get_traceback()
			lui_diem_luu(diem)
			frappe.local.message_log = []
			if not isinstance(e, frappe.ValidationError):
				frappe.log_error(tb, "tu_chuyen_nvl: %s sang %s" % (kho, den))
			return None, gon_ly_do(e)
	ten, loi = mot_lan(mon)
	if ten:
		return [ten], {}
	if len(mon) == 1:
		return [], {m: loi for m in mon}
	ra, hong = [], {}
	for m in sorted(mon):
		ten, loi = mot_lan({m: mon[m]})
		if ten:
			ra.append(ten)
		else:
			hong[m] = loi
	return ra, hong
