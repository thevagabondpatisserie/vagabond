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

Chỉ lượt đêm của may_ghi_sx gọi tệp này. Bếp tự bấm Hoàn tất vẫn theo v655: thiếu thì gửi phiếu
xin, máy không lấy hộ. Đường ghi phiếu dùng chung xuat_kho.lap_phieu_chuyen.
"""

import math

import frappe
from frappe.utils import flt

LI = 0.0005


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
	con_ton, ra = dict(ton or {}), {}
	du = {}  # nguyên chai chuyển cho dòng trước còn dư ở kho nhận: dòng sau dùng tiếp
	for x in xin or []:
		can = flt(x["thieu"])
		cac = (ma_cung or {}).get(x["ma"], [x["ma"]])
		for m in cac:
			lay = min(can, du.get((m, x["kho"]), 0.0))
			if lay > 0:
				du[(m, x["kho"])] -= lay
				can -= lay
		for kho in nguon:
			if kho == x["kho"]:
				continue
			for m in cac:
				if can <= LI:
					break
				co = max(0.0, flt(con_ton.get((m, kho))))
				so = so_nguyen_goi(can, co, goi.get(m)) if kho == kho_goc else min(co, can)
				if so <= LI:
					continue
				con_ton[(m, kho)] = co - so
				o = ra.setdefault((kho, x["kho"]), {})
				o[m] = round(o.get(m, 0.0) + so, 6)
				if so > can:
					du[(m, x["kho"])] = du.get((m, x["kho"]), 0.0) + so - can
				can -= so
		if can > LI:
			return None
	return ra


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
	"""Dòng phiếu yêu cầu chuyển về kho nhận còn chờ giao: nối vào thì kho không giao lần hai.

	Phiếu xin Kho tổng mà hàng thật lấy từ Lab, bếp kia thì phần xin đó cũng đã có hàng: vẫn đối trừ,
	phiếu xin đúng kho xuất được trừ trước."""
	return [{"ten": r.name, "ma": r.item_code, "con": flt(r.stock_qty) - flt(r.ordered_qty), "phieu": r.parent}
		for r in frappe.db.sql("""select i.name, i.parent, i.item_code, i.stock_qty, i.ordered_qty
			from `tabMaterial Request Item` i join `tabMaterial Request` m on m.name = i.parent
			where m.docstatus = 1 and m.material_request_type = 'Material Transfer'
				and m.status in ('Pending', 'Partially Ordered', 'Partially Received')
				and i.warehouse = %(den)s and i.item_code in %(ma)s and i.stock_qty > i.ordered_qty
			order by (m.set_from_warehouse = %(tu)s) desc, m.creation, i.idx for update""",
			{"tu": kho_xuat, "den": kho_nhan, "ma": tuple(sorted(cac_ma))}, as_dict=True)]


def bu(phieu, ghi_chu=""):
	"""Chuyển phần nguyên liệu, bao bì phiếu hoàn tất còn thiếu về đúng kho phiếu trừ. Trả [tên phiếu chuyển].

	Không đủ thì không chuyển gì; bước hoàn tất sau đó tự báo thiếu món nào như cũ. Không commit."""
	from vagabond import kho_san_xuat as ksx
	from vagabond import xuat_kho
	from vagabond.may_ghi_sx import O_MAY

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
	chia = chia_nguon(xin, nguon, _ton_khoa(hoi, nguon), _quy_cach_cua(hoi), ksx.KHO_GOC, ma_cung)
	vuong = sorted({x["ma"] for x in xin if set(ma_cung[x["ma"]]) != {x["ma"], *(hang.get(x["ma"]) or [])}})
	if chia is None and vuong:
		frappe.throw("Kho bếp chưa đủ nguyên liệu: %s đang có phiếu xin chờ giao, kho giao xong thì đêm sau máy ghi tiếp." % ", ".join(
			frappe.get_cached_value("Item", m, "item_name") or m for m in vuong))
	ra = []
	for (tu, den), mon in sorted((chia or {}).items()):
		ra.append(xuat_kho.lap_phieu_chuyen(tu, den, [{"ma": m, "sl": s} for m, s in sorted(mon.items())],
			"%s Chuyển nguyên liệu kho nhận còn thiếu." % ghi_chu, _dong_yeu_cau(mon, tu, den),
			cong_ty=frappe.db.get_value("Warehouse", tu, "company"), them=dict({O_MAY: 1}, **(
				dict(frappe.flags[ksx.CO_LUI], set_posting_time=1) if frappe.flags.get(ksx.CO_LUI) else {}))))
	return ra
