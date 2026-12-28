# -*- coding: utf-8 -*-
"""v1134: máy tự ghi sản xuất bánh mỗi đêm (anh Việt chọn 28/12/2026).

VÌ SAO CÓ TỆP NÀY
-----------------
Bếp làm bánh, quầy bán, nhưng lệnh sản xuất không ai hoàn tất: bánh bán ra không có
phiếu làm, hoá đơn treo "Chưa trừ kho", kho bếp không trừ nguyên liệu. Anh Việt chọn
"Từ nay máy tự ghi, không ai bấm": đêm nào máy cũng ghi sổ kho theo số bán và Kiểm
bánh, bếp chỉ báo khi lệch. Đây là chính sách tự động đã duyệt (cổng kế toán H10.5).

CÁCH LÀM
--------
Mỗi đêm, sau chuỗi ghi sổ hoá đơn cuối ngày:
  1. Đọc hoá đơn ĐÃ ghi sổ từ ngày bật còn chờ trừ kho. Số thiếu của từng bánh ở từng
     kho điểm bán, bớt tồn ở kho đó, bớt tồn còn ở kho khác không phải điểm bán (bánh đã
     làm, đã ghi, chỉ thiếu phiếu chuyển thì không được làm thêm).
  2. Cộng phần bếp làm dư chưa bán theo Kiểm bánh: (Bếp làm - Huỷ) cộng dồn 7 ngày, trừ số
     đã vào kho trong 7 ngày đó và số vừa tính ở bước 1.
  3. Mỗi bánh một lệnh sản xuất, tự làm phần bán thành phẩm cấp dưới còn thiếu, hoàn tất
     qua ĐÚNG cửa của nút Hoàn tất trên app (kho_san_xuat.hoan_tat_phieu), nên kho,
     bao bì, lô, mã thay thế, tài khoản 621/154 theo cùng một luật.
  4. Trừ kho cho chính các hoá đơn đó bằng đường trừ bù có sẵn (tru_kho_bu.tru_bu).
Kho bếp thiếu nguyên liệu mà Kho tổng, Lab hay bếp kia còn thì máy chuyển về trước, Kho tổng
đi nguyên chai, nguyên bao (tu_chuyen_nvl.py, v1170). Bếp đếm kho sau khi làm bánh thì cả chuỗi
phiếu ghi ngay trước lần đếm đó (moc_lui), để không trừ nguyên liệu hai lần. Vẫn thiếu thì ghi phần làm được, phần còn lại
ghi lý do vào nhật ký, bản tin thứ Hai và báo cáo Dữ liệu hao hụt (BC18) đọc ra.

CHỖ DỪNG
--------
- Ô "Máy tự ghi sản xuất từ ngày" (Vagabond Settings) trống là TẮT. Hoá đơn trước ngày đó
  không bao giờ được máy làm bánh bù, và bánh máy ghi cũng không bị chúng lấy mất
  (tru_kho_bu._hd_cho đọc cùng mốc; nút Trừ bù bấm tay vẫn dùng được cho mọi tờ).
- Chỉ bánh thành phẩm giữ tồn, có công thức mặc định đã duyệt. Món có lệnh đang mở thì
  để bếp hoàn tất lệnh đó.
- Không bao giờ ghi lùi ngày. Qua nửa đêm thì dừng, đêm sau làm tiếp.

Ghi theo công thức nên KHÔNG đo được hao hụt; hao hụt chỉ thấy khi kiểm kê kho bếp.
"""

import math

O_TU = "vgb_may_ghi_sx_tu"
O_MAY = "vgb_may_ghi_sx"
NHIP = "may_ghi_sx"
KHOA = "vgb_may_ghi_sx"
CO = "vgb_dang_may_ghi_sx"
SO_NGAY_DEM = 7
CAP_TOI_DA = 3
LI = 0.0005

LD_KHONG_CT = "chưa có công thức đang dùng"
LD_LENH_MO = "đang có lệnh sản xuất mở, hoàn tất lệnh đó"
LD_KHO_NGUON = "chưa khai bếp phụ trách hoặc kho nguyên liệu"
LD_CHUYEN = "bánh còn tồn ở kho khác, thiếu phiếu chuyển kho"
LD_DEM_BANH = "điểm bán đã kiểm kê bánh này sau khi bếp đếm nguyên liệu, kế toán xem lại"
LD_TRUOC_DEM = "ghi trước lần đếm kho ngày %s: "
LD_HET_GIO = "chưa kịp ghi trong đêm, đêm sau ghi tiếp"


# ------------------------------------------------------------ phần thuần

def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def tinh_can_lam(thieu, ton, kho_diem, dem=None, da_vao=None, kho_dem=None):
	"""THUẦN: đêm nay mỗi bánh ở mỗi kho điểm bán phải ghi làm bao nhiêu.

	thieu: {(mã, kho): số hoá đơn còn phải trừ}. ton: {(mã, kho): tồn hiện tại} ở MỌI kho.
	kho_diem: tập kho điểm bán; tồn ở điểm bán khác là bánh của điểm đó, không bớt sang.
	dem: {mã: Bếp làm - Huỷ cộng dồn theo Kiểm bánh}; da_vao: {mã: số đã vào kho cùng khoảng
	ngày}; kho_dem: kho nhận phần dư. Trả (làm, chờ chuyển):
	  làm {(mã, kho): số}; chờ chuyển {(mã, kho): số thiếu mà kho khác đang còn}.
	"""
	con_khac = {}
	for (ma, k), sl in (ton or {}).items():
		if k not in kho_diem and _so(sl) > 0:
			con_khac[ma] = con_khac.get(ma, 0) + _so(sl)
	lam, cho, tong = {}, {}, {}
	for (ma, k) in sorted(thieu or {}):
		t = _so(thieu[(ma, k)]) - max(0.0, _so((ton or {}).get((ma, k))))
		if t <= LI:
			continue
		lay = min(t, con_khac.get(ma, 0))
		if lay > LI:
			con_khac[ma] -= lay
			cho[(ma, k)] = round(lay, 6)
			tong[ma] = tong.get(ma, 0) + lay  # đã có bánh ở kho khác: phần dư cũng không đếm lại
			t -= lay
		if t > LI:
			lam[(ma, k)] = round(t, 6)
			tong[ma] = tong.get(ma, 0) + t
	if kho_dem:
		for ma in sorted(dem or {}):
			du = _so(dem[ma]) - max(0.0, _so((da_vao or {}).get(ma))) - tong.get(ma, 0)
			if du > LI:
				lam[(ma, kho_dem)] = round(lam.get((ma, kho_dem), 0) + du, 6)
	return lam, cho


def chia_ngay(so, theo_ngay, hom_nay):
	"""THUẦN: số phải làm thuộc bánh của ngày nào. Trả [(ngày, số)] cũ trước.

	theo_ngay: {ngày: số hoá đơn chờ hoặc số Kiểm bánh ngày đó}. Bánh đã có trong kho phục vụ ngày cũ
	trước, nên phần còn phải làm tính từ ngày mới nhất ngược lại."""
	con, ra = _so(so), []
	for ngay in sorted(theo_ngay or {}, reverse=True):
		lay = min(con, _so(theo_ngay[ngay]))
		if lay > LI:
			ra.append([ngay, lay])
			con -= lay
	if con > LI:
		if ra:
			ra[-1][1] += con
		else:
			ra = [[hom_nay, con]]
	return [(n, round(s, 6)) for n, s in reversed(ra)]


def gop_moc(phan, moc_cua):
	"""THUẦN: gộp các ngày cùng mốc ghi sổ. moc_cua(ngày) trả None (ghi giờ hiện tại) hoặc mốc. Trả [(mốc, số)]."""
	ra = []
	for ngay, so in phan:
		m = moc_cua(ngay)
		if ra and ra[-1][0] == m:
			ra[-1] = (m, round(ra[-1][1] + so, 6))
		else:
			ra.append((m, so))
	return ra


def lam_tron(so, so_nguyen):
	"""THUẦN: đơn vị đếm cái thì tròn LÊN số nguyên, đơn vị khác giữ 3 số lẻ."""
	so = round(_so(so), 6)
	return float(math.ceil(so - LI)) if so_nguyen else round(so, 3)


def cac_lan_thu(so, so_nguyen, toi_da=30):
	"""THUẦN: các số thử lần lượt khi kho bếp thiếu nguyên liệu: cả số, một nửa, một phần tư...

	Phải xuống tới số nhỏ nhất ghi được (1 cái, 0,001 đơn vị khác): dừng sớm thì nhu cầu lớn mà
	kho chỉ đủ vài cái sẽ không ghi được gì, đêm nào cũng vậy (Codex #1117)."""
	ra, s = [], _so(so)
	while s > LI and len(ra) < toi_da:
		v = float(math.floor(s + LI)) if so_nguyen else round(s, 3)
		if v <= LI:
			break
		if v not in ra:
			ra.append(v)
		s = v / 2.0
	return ra


def giu_cua_lenh(vat_tu, ti_le, giu):
	"""THUẦN: tồn giữ cho lệnh cấp trên cộng nhu cầu của lệnh này (như mfgGiuCuaLenh)."""
	ra = dict(giu or {})
	for m in vat_tu:
		ra[m["ma"]] = round(ra.get(m["ma"], 0) + _so(m["can"]) * ti_le, 3)
	return ra


def ke_hoach_con(vat_tu, ti_le, ton, tu_lam, giu=None):
	"""THUẦN: bán thành phẩm máy phải làm thêm cho một lệnh (như mfgFreshPlan trên app).

	vat_tu: [{"ma","can"}] nguyên liệu của cả lệnh; ti_le: phần của lệnh làm lúc này;
	ton: {mã: tồn ở kho nguồn}; tu_lam: tập mã máy được tự làm; giu: tồn đã giữ cho lệnh cấp trên.
	"""
	ra = []
	for m in vat_tu:
		ma = m["ma"]
		if ma not in tu_lam:
			continue
		co = max(0.0, _so((ton or {}).get(ma)) - _so((giu or {}).get(ma)))
		thieu = round(_so(m["can"]) * ti_le - co, 3)
		if thieu > 0.0001:
			ra.append((ma, thieu))
	return ra


def gon_ly_do(loi, toi_da=300):
	"""THUẦN: câu lỗi thành lý do ngắn cho bản tin, bỏ thẻ HTML và câu hướng dẫn bấm nút của bếp."""
	import re
	t = re.sub(r"<[^>]+>", " ", str(loi or ""))
	t = re.sub(r"\s+", " ", t).strip()
	t = re.sub(r"^Chưa hoàn tất được lệnh \S*\s*:\s*", "", t)
	return t.split(" Lệnh này chưa ghi sổ.")[0].strip()[:toi_da] or "lỗi chưa rõ"


import frappe
from frappe.utils import cint, flt, getdate, now_datetime, nowdate

TRUONG_MOI = {
	"Vagabond Settings": [
		dict(fieldname=O_TU, label="Máy tự ghi sản xuất từ ngày", fieldtype="Date", insert_after="vgb_tru_nvl_ct_tu",
			description=("Mỗi đêm máy ghi lệnh sản xuất cho bánh đã bán từ ngày này theo số bán và Kiểm bánh, trừ nguyên "
				"liệu ở kho bếp theo công thức rồi trừ kho cho hoá đơn. Hoá đơn trước ngày này chỉ trừ bù khi bấm tay. "
				"Để trống là tắt.")),
	],
	"Stock Entry": [
		dict(fieldname=O_MAY, label="Máy tự ghi mỗi đêm", fieldtype="Check", read_only=1, no_copy=1,
			in_standard_filter=1, insert_after="vgb_hd_tru_bu",
			description="Phiếu sản xuất, phiếu chuyển nguyên liệu máy lập theo số bán và Kiểm bánh, không phải số bếp cân."),
	],
}

# Ai được xem trước số máy sẽ ghi.
QUYEN_XEM = frozenset({"System Manager", "Giám đốc", "Accounts Manager", "Manufacturing Manager"})


def moc():
	"""Ngày bật, None là tắt. Đọc thẳng Singles: xoá ô là tắt ngay."""
	from vagabond import hach_toan_kho as hk
	return hk._ngay(hk._moc(O_TU))


def moc_hieu_luc():
	"""Ngày bật nếu đã tới, để tru_kho_bu lọc hoá đơn cũ. None là chưa bật."""
	m = moc()
	return m if m and m <= getdate(nowdate()) else None


# ------------------------------------------------------------ đọc số

def _hoa_don(tu, chi_hd=None):
	"""Hoá đơn còn chờ trừ kho từ ngày `tu`, cũ trước. chi_hd: ca kiểm giới hạn đúng tờ của ca."""
	from vagabond import tru_kho_bu as tb
	loc = {"docstatus": 1, "vgb_tru_kho_ban": 1, "vgb_chua_tru_kho": 1, "posting_date": [">=", tu]}
	if chi_hd is not None:
		loc["name"] = ["in", list(chi_hd) or [""]]
	ds = frappe.get_all("Sales Invoice", filters=loc, fields=tb._O_DS,
		order_by="posting_date asc, posting_time asc, name asc", limit_page_length=0)
	return tb._dung([r for r in ds if (r.vgb_tru_bu or "") != tb.BU_GO_TAY])


def _la_banh(cac_ma):
	"""Tập mã là thành phẩm giữ tồn (không nguyên liệu, bán thành phẩm, bao bì)."""
	from vagabond.de_xuat_cong_thuc import ngoai_nhom
	cac_ma = sorted({m for m in cac_ma if m})
	if not cac_ma:
		return set()
	ngoai = {m for m, _ in ngoai_nhom(cac_ma, bao_bi=True)}
	return {m for m in frappe.get_all("Item", filters={"name": ["in", cac_ma], "is_stock_item": 1}, pluck="name",
		limit_page_length=0) if m in ngoai}


def _ton_moi_kho(cac_ma):
	if not cac_ma:
		return {}
	return {(r.item_code, r.warehouse): flt(r.actual_qty) for r in frappe.get_all("Bin",
		filters={"item_code": ["in", sorted(cac_ma)], "actual_qty": ["!=", 0]},
		fields=["item_code", "warehouse", "actual_qty"], limit_page_length=0)}


def _dem_kiem_banh(tu, den):
	"""{mã: Bếp làm - Huỷ} cộng dồn các phiếu Kiểm bánh trong khoảng ngày."""
	return {r[0]: flt(r[1]) for r in frappe.db.sql("""select d.ma_hang, sum(ifnull(d.sx, 0) - ifnull(d.huy, 0))
		from `tabKiem Banh Dong` d join `tabKiem Banh Ngay` k on k.name = d.parent
		where k.ngay between %s and %s and ifnull(d.ma_hang, '') != '' group by d.ma_hang""", (tu, den))}


def _dem_theo_ngay(cac_ma, tu, den):
	"""{mã: {ngày: Bếp làm - Huỷ}} của các phiếu Kiểm bánh."""
	ra = {}
	for ma, ngay, sl in frappe.db.sql("""select d.ma_hang, k.ngay, sum(ifnull(d.sx, 0) - ifnull(d.huy, 0))
			from `tabKiem Banh Dong` d join `tabKiem Banh Ngay` k on k.name = d.parent
			where k.ngay between %s and %s and d.ma_hang in %s group by d.ma_hang, k.ngay""",
			(tu, den, tuple(sorted(cac_ma)))) if cac_ma else []:
		if flt(sl) > 0:
			ra.setdefault(ma, {})[str(ngay)] = flt(sl)
	return ra


def _da_vao(cac_ma, tu, den):
	"""{mã: số đã vào kho} trong khoảng ngày, cả công ty: phiếu sản xuất, nhập kho, kiểm kê.

	Kiểm kê thêm bánh vào sổ cũng là bánh bếp đã làm: không tính thì máy ghi lần hai. Kiểm kê
	GIẢM thì không trừ bớt (không thì máy làm bù đúng số vừa đếm thiếu), nên cộng theo từng
	phiếu và chỉ lấy phiếu làm tăng. Phiếu máy ghi mà kế toán đã huỷ vẫn tính là đã vào: huỷ
	là có người thấy lệch, máy không ghi lại."""
	if not cac_ma:
		return {}
	ts = {"ma": tuple(sorted(cac_ma)), "tu": tu, "den": den}
	ra = {}
	for r in list(frappe.db.sql("""select s.item_code, sum(s.actual_qty)
		from `tabStock Ledger Entry` s left join `tabStock Entry` e
			on s.voucher_type = 'Stock Entry' and e.name = s.voucher_no
		where s.is_cancelled = 0 and s.item_code in %(ma)s and s.posting_date between %(tu)s and %(den)s
			and (s.voucher_type in ('Stock Reconciliation', 'Purchase Receipt', 'Purchase Invoice')
				or (s.voucher_type = 'Stock Entry' and s.actual_qty > 0
					and e.purpose in ('Manufacture', 'Repack', 'Material Receipt')))
		group by s.item_code, s.voucher_type, s.voucher_no""", ts)) + list(frappe.db.sql("""select d.item_code, sum(d.transfer_qty)
		from `tabStock Entry Detail` d join `tabStock Entry` e on e.name = d.parent
		where e.docstatus = 2 and e.vgb_may_ghi_sx = 1 and d.is_finished_item = 1 and d.item_code in %(ma)s
			and e.posting_date between %(tu)s and %(den)s group by d.item_code""", ts)):
		ra[r[0]] = ra.get(r[0], 0) + max(0.0, flt(r[1]))
	return ra


def _kho_kiem_banh():
	"""Kho của điểm bán Sales Online: màn Kiểm bánh đếm bánh ổ của điểm này."""
	from vagabond import diem_ban
	return (diem_ban.theo_ma("SALES") or {}).get("kho_tang") or ""


def ke_hoach(tu, chi_hd=None, dem=None):
	"""Số máy sẽ ghi đêm nay. CHỈ ĐỌC. Trả {"lam","cho","hd": {(mã, kho): [hoá đơn]}, "tat_ca_hd",
	"san": các (mã, kho) còn tồn sẵn ở điểm bán để trừ cho hoá đơn mà không phải làm thêm,
	"ngay": {(mã, kho): [(ngày bán hoặc ngày Kiểm bánh, số)]} của phần phải làm}.

	dem: ca kiểm truyền số Kiểm bánh của ca; None là đọc phiếu thật."""
	from frappe.utils import add_days
	from vagabond import tru_kho_bu as tb
	hd = _hoa_don(tu, chi_hd)
	thieu, cua, ngay_so = {}, {}, {}
	for o in hd:
		for d in o["dong"]:
			c = flt(d["can"]) - flt(d["da_tru"])
			if c > LI:
				k = (d["ma"], o["kho"])
				thieu[k] = thieu.get(k, 0) + c
				cua.setdefault(k, []).append(o["name"])
				n = ngay_so.setdefault(k, {})
				n[str(o["posting_date"])] = n.get(str(o["posting_date"]), 0) + c
	den = nowdate()
	tu_dem = max(getdate(tu), getdate(add_days(den, -(SO_NGAY_DEM - 1))))
	that = dem is None and chi_hd is None
	if dem is None:
		dem = _dem_kiem_banh(tu_dem, den) if chi_hd is None else {}
	dem = {m: v for m, v in dem.items() if v > 0}
	banh = _la_banh({m for m, _ in thieu} | set(dem))
	thieu = {k: v for k, v in thieu.items() if k[0] in banh}
	dem = {m: v for m, v in dem.items() if m in banh}
	ton = _ton_moi_kho(banh)
	kho_dem = _kho_kiem_banh()
	lam, cho = tinh_can_lam(thieu, ton, tb.tat_ca_kho_diem(), dem, _da_vao(set(dem), tu_dem, den), kho_dem)
	for ma, theo in (_dem_theo_ngay(set(dem), tu_dem, den) if that else {}).items():
		n = ngay_so.setdefault((ma, kho_dem), {})
		for ngay, sl in theo.items():
			n[ngay] = max(n.get(ngay, 0), sl)
	return {"lam": lam, "cho": cho, "hd": {k: v for k, v in cua.items() if k[0] in banh}, "tat_ca_hd": [o["name"] for o in hd],
		"san": {k for k in thieu if _so(ton.get(k)) > LI},
		"ngay": {k: chia_ngay(so, ngay_so.get(k), den) for k, so in lam.items()}}


def _cong_thuc(ma):
	"""Công thức mặc định đã duyệt, đang dùng của một mã."""
	return frappe.db.get_value("BOM", {"item": ma, "is_active": 1, "is_default": 1, "docstatus": 1}, "name")


def _kho_nguon(ma, bom, cong_ty):
	"""Kho nguyên liệu của bánh: kho khai trên món, kho nguồn của công thức, rồi kho bếp phụ trách."""
	from vagabond import kho_san_xuat as ksx
	from vagabond.san_xuat_desktop import kho_tren_mon
	hau_to = " - " + (frappe.get_cached_value("Company", cong_ty, "abbr") or "")
	# Đọc lần lượt, thấy kho dùng được là dừng: ô Bếp phụ trách của món chỉ có trên site.
	for doc in (lambda: kho_tren_mon(ma), lambda: frappe.db.get_value("BOM", bom, "default_source_warehouse"),
			lambda: ksx.ten_kho_cua(ksx._bep_cua_mon(ma), ksx.NGUYEN_LIEU, hau_to)):
		k = doc()
		if k and frappe.db.exists("Warehouse", {"name": k, "company": cong_ty, "is_group": 0, "disabled": 0}):
			return k
	return None


def _con_lai(w):
	return flt(w.qty) - flt(w.produced_qty) - flt(w.process_loss_qty)


def _lenh_mo(ma, them=None):
	"""Lệnh đã nộp, chưa xong của một mã, cũ trước."""
	loc = {"production_item": ma, "docstatus": 1, "status": ["in", ["Not Started", "In Process"]]}
	loc.update(them or {})
	return [w for w in frappe.get_all("Work Order", filters=loc, fields=["name", "qty", "produced_qty", "process_loss_qty"],
		order_by="creation asc", limit_page_length=0) if _con_lai(w) > LI]


def _ma_trong_cay(bom, da=None, cap=0):
	"""Mọi mã nguyên liệu, bán thành phẩm trong cây công thức, kèm mã thay thế đã khai."""
	from vagabond import lo_hang
	da = set() if da is None else da
	for ma, con in frappe.db.sql("select item_code, bom_no from `tabBOM Item` where parent = %s", (bom,)):
		if ma in da:
			continue
		da.add(ma)
		da.update(lo_hang._cac_ma_thay_the(ma))
		con = con or _cong_thuc(ma)
		if con and cap <= CAP_TOI_DA:
			_ma_trong_cay(con, da, cap + 1)
	return da


def _lan_dem(cac_ma, cac_kho, tu, sau=None):
	"""Lần kiểm kê đầu tiên đặt lại tồn của một trong các mã, từ đầu ngày `tu` hoặc sau thời điểm `sau`."""
	r = frappe.db.sql("""select min(posting_datetime) from `tabStock Ledger Entry`
		where voucher_type = 'Stock Reconciliation' and is_cancelled = 0 and item_code in %s and warehouse in %s
			and posting_datetime > %s""", (tuple(sorted(cac_ma)), tuple(cac_kho), sau or "%s 00:00:01" % tu)) if cac_ma else None
	return r[0][0] if r and r[0][0] else None


def moc_lui(ma, bom, nguon, kho, ngay):
	"""Bánh của ngày `ngay` phải ghi sổ vào lúc nào. Trả {} là giờ hiện tại, hoặc {posting_date, posting_time}.

	Bếp đếm kho SAU khi làm bánh thì số đếm đã trừ nguyên liệu rồi. Ghi sản xuất sau lần đếm là trừ hai
	lần, nên ghi vào ngay trước lần đếm đầu tiên kể từ ngày bán: ERPNext giữ nguyên số đếm, phần chênh
	lệch kiểm kê tự co lại. Điểm bán đã kiểm kê chính bánh này sau mốc đó thì không ghi được: bánh nhập
	trước lần kiểm sẽ mất khỏi sổ. Khi đó ném lỗi để nêu lý do."""
	from datetime import timedelta
	from frappe.utils import get_datetime
	dem = _lan_dem(_ma_trong_cay(bom), (nguon, kho), ngay)
	if not dem:
		return {}
	luc = get_datetime(dem) - timedelta(seconds=1)
	if _lan_dem({ma}, (kho,), ngay, luc):
		frappe.throw(LD_DEM_BANH)
	return {"posting_date": luc.strftime("%Y-%m-%d"), "posting_time": luc.strftime("%H:%M:%S")}


# ------------------------------------------------------------ ghi sổ

def _tao_lenh(ma, bom, sl, nguon, dich, cong_ty):
	"""Lệnh sản xuất đúng các ô app gửi (05-san-xuat.js mfgCreateWO)."""
	wo = frappe.get_doc({"doctype": "Work Order", "company": cong_ty, "production_item": ma, "bom_no": bom, "qty": sl,
		"fg_warehouse": dich, "source_warehouse": nguon, "skip_transfer": 1, "use_multi_level_bom": 1,
		"planned_start_date": now_datetime()})
	wo.insert()
	wo.submit()
	wo.reload()
	return wo


def _tao_me(ma, sl, ten_lenh):
	"""Mẻ của thành phẩm theo lô, cùng các ô app ghi (mfgMakeBatch). Món không theo lô trả None."""
	from frappe.utils import add_days, add_to_date, get_datetime
	from vagabond.kho_san_xuat import CO_LUI
	it = frappe.get_cached_doc("Item", ma)
	if not cint(it.has_batch_no):
		return None
	lui = frappe.flags.get(CO_LUI)
	luc = get_datetime("%(posting_date)s %(posting_time)s" % lui) if lui else now_datetime()
	d = {"doctype": "Batch", "item": ma, "manufacturing_date": str(luc.date()), "custom_gio_san_xuat": luc.strftime("%H:%M"),
		"custom_dieu_kien_bao_quan": it.get("custom_dieu_kien_bao_quan") or None, "custom_trang_thai_qc": "Chờ kiểm",
		"custom_so_tem": max(1, int(math.ceil(sl or 1))), "custom_lenh_san_xuat": ten_lenh}
	gio = flt(it.get("custom_han_dung_gio"))
	if gio > 0:
		het = add_to_date(luc, hours=gio)
		d.update(expiry_date=str(het.date()), custom_gio_het_han=het.strftime("%H:%M"))
	elif cint(it.shelf_life_in_days) > 0:
		d.update(expiry_date=str(add_days(luc.date(), cint(it.shelf_life_in_days))), custom_gio_het_han=luc.strftime("%H:%M"))
	b = frappe.get_doc(d)
	b.insert()
	return b.name


def _hoan_tat(wo, sl, ghi_chu):
	"""Hoàn tất một lệnh qua đúng cửa của nút Hoàn tất trên app."""
	from vagabond.bao_bi_sx import phieu_tu_lenh
	from vagabond.kho_san_xuat import hoan_tat_phieu
	from vagabond.tu_chuyen_nvl import bu
	se = phieu_tu_lenh(wo.name, sl)
	# v1170: kho bếp còn thiếu mà Kho tổng, Lab, bếp kia có thì chuyển về trước, rồi dựng lại phiếu theo giá kho mới.
	if bu(se, ghi_chu.split(",")[0] + "."):
		se = phieu_tu_lenh(wo.name, sl)
	me = _tao_me(wo.production_item, sl, wo.name)
	for d in se.get("items") or []:
		if me and cint(d.get("is_finished_item")):
			d["use_serial_batch_fields"] = 1
			d["batch_no"] = me
	se["remarks"] = ghi_chu
	se[O_MAY] = 1
	return hoan_tat_phieu(se, q=sl, can=sl)["name"]


def _lam(ma, bom, sl, nguon, dich, cong_ty, ghi_chu, giu=None, cap=1, dung_lenh_mo=False):
	"""Lệnh của một món: làm bán thành phẩm còn thiếu trước, rồi hoàn tất. Trả [tên phiếu]."""
	import json
	from vagabond.kho_san_xuat import mon_tu_lam, ton_luc_ghi
	wo = None
	if dung_lenh_mo:
		# v649: bán thành phẩm đang có lệnh mở đủ số thì dùng lệnh đó, không đẻ lệnh trùng.
		for w in _lenh_mo(ma, {"fg_warehouse": dich, "source_warehouse": nguon, "bom_no": bom}):
			if _con_lai(w) + 0.0001 >= sl:
				wo = frappe.get_doc("Work Order", w.name)
				break
	wo = wo or _tao_lenh(ma, bom, sl, nguon, dich, cong_ty)
	phieu = []
	if cap <= CAP_TOI_DA:
		ti_le = sl / flt(wo.qty) if flt(wo.qty) > sl else 1
		vat_tu = [{"ma": d.item_code, "can": d.required_qty} for d in wo.required_items]
		tu_lam = set(mon_tu_lam(json.dumps([m["ma"] for m in vat_tu])))
		ton = {m: ton_luc_ghi(m, nguon) for m in tu_lam}
		giu_con = giu_cua_lenh(vat_tu, ti_le, giu)
		for con, so in ke_hoach_con(vat_tu, ti_le, ton, tu_lam, giu):
			ct = _cong_thuc(con)
			if ct:
				phieu += _lam(con, ct, so, nguon, nguon, cong_ty, ghi_chu, giu_con, cap + 1, True)
	return phieu + [_hoan_tat(wo, sl, ghi_chu)]


def _lam_mot_banh(ma, kho, so, ngay, commit, cac_ngay=None):
	"""Ghi một bánh vào một kho điểm bán. Trả (số đã ghi, lý do phần chưa ghi). Không ném.

	cac_ngay: [(ngày bán, số)]; mỗi phần ghi vào đúng mốc của nó (moc_lui)."""
	bom = _cong_thuc(ma)
	if not bom:
		return 0, LD_KHONG_CT
	if _lenh_mo(ma):
		return 0, LD_LENH_MO
	cong_ty = frappe.db.get_value("Warehouse", kho, "company")
	nguon = _kho_nguon(ma, bom, cong_ty)
	if not nguon:
		return 0, LD_KHO_NGUON
	dvt = frappe.get_cached_value("Item", ma, "stock_uom")
	nguyen = bool(cint(frappe.get_cached_value("UOM", dvt, "must_be_whole_number"))) if dvt else False
	ghi_chu = "Máy tự ghi đêm %s theo số bán và Kiểm bánh, trừ nguyên liệu theo công thức." % ngay
	try:
		phan = gop_moc(cac_ngay or [(ngay, so)], lambda n: moc_lui(ma, bom, nguon, kho, n))
	except frappe.ValidationError as e:
		frappe.local.message_log = []
		return 0, gon_ly_do(e)
	dat, ly_do = 0, []
	for luc, sl in phan:
		d, l = _lam_mot_moc(ma, bom, lam_tron(sl, nguyen), nguyen, nguon, kho, cong_ty, ghi_chu, commit, luc)
		dat += d
		if l and l not in ly_do:
			ly_do.append(l)
	return dat, "; ".join(ly_do)


def _lam_mot_moc(ma, bom, so, nguyen, nguon, kho, cong_ty, ghi_chu, commit, luc):
	"""Ghi `so` bánh vào một mốc sổ (luc rỗng là giờ hiện tại). Trả (số đã ghi, lý do phần chưa ghi)."""
	from vagabond.kho_san_xuat import CO_LUI
	frappe.flags[CO_LUI] = luc or None
	try:
		dat, ly_do = _thu_lam(ma, bom, so, nguyen, nguon, kho, cong_ty, ghi_chu, commit)
	finally:
		frappe.flags[CO_LUI] = None
	return dat, "%s%s" % (LD_TRUOC_DEM % getdate(luc["posting_date"]).strftime("%d/%m"), ly_do) if ly_do and luc else ly_do


def _thu_lam(ma, bom, so, nguyen, nguon, kho, cong_ty, ghi_chu, commit):
	from vagabond.loi_csdl import chet_giao_dich
	loi = ""
	for sl in cac_lan_thu(so, nguyen):
		diem = "vgb_mgsx_" + frappe.generate_hash(length=10)
		frappe.db.savepoint(diem)
		try:
			_lam(ma, bom, sl, nguon, kho, cong_ty, ghi_chu)
			if commit:
				frappe.db.commit()
			return sl, (loi if sl + LI < so else "")
		except Exception as e:
			if chet_giao_dich(e):
				# Giao dịch đã mất, điểm lưu cũng mất: lùi hẳn, món này để đêm sau.
				if not commit:
					raise
				frappe.db.rollback()
				return 0, "cơ sở dữ liệu bận, đêm sau ghi lại"
			tb = frappe.get_traceback()
			frappe.db.rollback(save_point=diem)
			frappe.local.message_log = []
			loi = loi or gon_ly_do(e)
			if not _la_thieu(e):
				if not isinstance(e, frappe.ValidationError):
					frappe.log_error(tb, "may_ghi_sx: %s" % ma)
				return 0, gon_ly_do(e)
	return 0, loi


def _la_thieu(e):
	"""Lỗi vì kho không đủ nguyên liệu: thử số nhỏ hơn. Lỗi khác thì thử lại cũng hỏng như vậy."""
	from vagabond import tin_kho
	return bool(tin_kho.la_loi_ton_loi(e)) or "chưa đủ nguyên liệu" in str(e)


def _ghi_nhat_ky(ngay, ket_qua):
	"""Mỗi lượt một mã riêng (ngày giờ), dòng lỗi và dòng tổng cùng mã: chạy lại trong ngày thì báo cáo
	chỉ đọc lượt cuối, không cộng lỗi của lượt trước (Codex #1117)."""
	from vagabond import nhat_ky_dong_bo as nk
	luot = "%s %s" % (ngay, now_datetime().strftime("%H:%M:%S.%f"))
	for (ma, kho), r in sorted(ket_qua["chua"].items()):
		nk.ghi(NHIP, luot, "Item", ma, "Máy chưa ghi được sản xuất", kho, "", r["so"], 0, r["ly_do"])
	# Dòng tổng mỗi đêm: đêm nào ghi đủ thì bản tin không đọc nhầm lỗi của đêm trước.
	nk.ghi(NHIP, luot, "Luot", ngay, "Xong lượt máy tự ghi sản xuất", "", "", len(ket_qua["da"]), 0,
		"%d món đã ghi, %d món chưa ghi đủ, %d hoá đơn trừ kho" % (len(ket_qua["da"]), len(ket_qua["chua"]), ket_qua["hd"]))


def chay(chi_hd=None, dem=None, commit=True):
	"""Một lượt ghi. chi_hd, dem, commit=False: ca kiểm chạy đúng dữ liệu của ca, không commit."""
	from vagabond import tru_kho_bu as tb
	tu = moc_hieu_luc()
	if not tu:
		return {"tat": 1}
	r = frappe.db.sql("select get_lock(%s, 0)", (KHOA,))
	if not r or r[0][0] != 1:
		return {"dang_chay": 1}
	ngay = nowdate()
	da, chua = {}, {}
	try:
		frappe.flags[CO] = True
		kh = ke_hoach(tu, chi_hd, dem)
		for k, so in kh["cho"].items():
			chua[k] = {"so": so, "ly_do": LD_CHUYEN}
		for k, so in sorted(kh["lam"].items(), key=lambda x: (-x[1], x[0])):
			if nowdate() != ngay:
				dat, ly_do = 0, LD_HET_GIO
			else:
				dat, ly_do = _lam_mot_banh(k[0], k[1], so, ngay, commit, kh["ngay"].get(k))
			if dat:
				da[k] = dat
			if ly_do:
				cu = chua.get(k)
				chua[k] = {"so": round(so - dat, 3) + (cu["so"] if cu else 0),
					"ly_do": "; ".join(x for x in (ly_do, cu and cu["ly_do"]) if x)}
		# Trừ kho cho các hoá đơn có bánh vừa ghi hoặc còn tồn sẵn ở điểm bán, cũ trước.
		can = {h for k in set(da) | kh["san"] for h in kh["hd"].get(k, [])}
		so_hd = 0
		for ten in kh["tat_ca_hd"]:
			if ten in can:
				if tb.tru_bu(ten, nguon="máy: ghi sản xuất mỗi đêm").get("phieu"):
					so_hd += 1
				if commit:
					frappe.db.commit()
		kq = {"da": da, "chua": chua, "hd": so_hd}
		_ghi_nhat_ky(ngay, kq)
		if commit:
			frappe.db.commit()
		return kq
	finally:
		frappe.flags[CO] = False
		frappe.db.sql("select release_lock(%s)", (KHOA,))


def xep():
	"""Lịch 23:35: chỉ xếp vào hàng đợi dài, sau chuỗi ghi sổ hoá đơn cuối ngày (23:00)."""
	if moc_hieu_luc():
		frappe.enqueue("vagabond.may_ghi_sx.chay_nen", queue="long", timeout=5400, job_id=KHOA, deduplicate=True)


def chay_nen():
	try:
		chay()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "may_ghi_sx: lượt đêm hỏng")
		frappe.db.commit()


# ------------------------------------------------------------ đọc cho báo cáo

def cho_bao_cao(tu, den):
	"""Phần máy đã ghi và chưa ghi được cho bản tin hao hụt, BC18. None khi chưa bật trong kỳ."""
	from vagabond import tru_kho_bu as tb
	m = moc()
	if not m or m > getdate(den):
		return None
	kho = sorted(tb.tat_ca_kho_diem()) or [""]
	da = frappe.db.sql("""select d.item_code ma, max(d.item_name) ten, sum(d.transfer_qty) sl, max(d.stock_uom) dvt
		from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
		where s.docstatus = 1 and s.vgb_may_ghi_sx = 1 and d.is_finished_item = 1 and d.t_warehouse in %(kho)s
			and s.posting_date between %(tu)s and %(den)s group by d.item_code""",
		{"kho": tuple(kho), "tu": tu, "den": den}, as_dict=True)
	from vagabond.nhat_ky_dong_bo import DT
	cuoi = frappe.get_all(DT, filters={"nhip": NHIP, "doi_tuong": "Luot", "ten_doi_tuong": ["between", [str(tu), str(den)]]},
		fields=["ma_don"], order_by="ma_don desc", limit_page_length=1)
	chua = {}
	if cuoi:
		for r in frappe.get_all(DT, filters={"nhip": NHIP, "doi_tuong": "Item", "ma_don": cuoi[0].ma_don},
				fields=["ten_doi_tuong", "gia_tri_moi", "ghi_chu"], order_by="creation asc", limit_page_length=0):
			# Một mã thiếu ở hai điểm bán: cộng số, giữ mọi lý do.
			o = chua.setdefault(r.ten_doi_tuong, {"ma": r.ten_doi_tuong, "sl": 0.0, "ly_do": [],
				"ten": frappe.get_cached_value("Item", r.ten_doi_tuong, "item_name") or r.ten_doi_tuong,
				"dvt": frappe.get_cached_value("Item", r.ten_doi_tuong, "stock_uom") or ""})
			o["sl"] += _so(r.gia_tri_moi)
			if r.ghi_chu and r.ghi_chu not in o["ly_do"]:
				o["ly_do"].append(r.ghi_chu)
	chuyen = frappe.db.sql("""select d.item_code ma, max(d.item_name) ten, sum(d.transfer_qty) sl, max(d.stock_uom) dvt,
			d.s_warehouse tu, d.t_warehouse den, count(distinct s.name) phieu
		from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
		where s.docstatus = 1 and s.vgb_may_ghi_sx = 1 and s.purpose = 'Material Transfer'
			and s.posting_date between %(tu)s and %(den)s
		group by d.item_code, d.s_warehouse, d.t_warehouse order by d.s_warehouse, max(d.item_name)""",
		{"tu": tu, "den": den}, as_dict=True)
	return {"da": [dict(x) for x in da], "chuyen": [dict(x) for x in chuyen], "chua": [dict(v, ly_do="; ".join(v["ly_do"])) for v in chua.values()]}


@frappe.whitelist()
def xem_truoc(tu=None):
	"""Số máy sẽ ghi nếu bật từ ngày `tu` (trống là ngày đang đặt, chưa đặt thì hôm nay). CHỈ ĐỌC."""
	if not set(frappe.get_roles()) & QUYEN_XEM:
		frappe.throw("Chỉ giám đốc, kế toán trưởng hoặc quản lý sản xuất xem được.", frappe.PermissionError)
	tu = getdate(tu) if tu else (moc() or getdate(nowdate()))
	kh = ke_hoach(tu)
	ra = []
	for (ma, kho), so in sorted(kh["lam"].items(), key=lambda x: (-x[1], x[0])):
		bom = _cong_thuc(ma)
		vuong = (LD_KHONG_CT if not bom else LD_LENH_MO if _lenh_mo(ma)
			else "" if _kho_nguon(ma, bom, frappe.db.get_value("Warehouse", kho, "company")) else LD_KHO_NGUON)
		ra.append({"ma": ma, "ten": frappe.get_cached_value("Item", ma, "item_name") or ma, "kho": kho, "so": so, "vuong": vuong})
	return {"tu": str(tu), "lam": ra, "cho_chuyen": [{"ma": m, "kho": k, "so": s} for (m, k), s in sorted(kh["cho"].items())],
		"so_hd": len(kh["tat_ca_hd"])}
