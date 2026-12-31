# -*- coding: utf-8 -*-
"""v550: trừ kho từng món và trừ bù khi hàng về (anh Việt chốt 01/10/2026).

VÌ SAO CÓ TỆP NÀY
-----------------
v542 trừ kho theo cả tờ: một món thiếu là cả hoá đơn ghi sổ không trừ kho
("Chưa trừ kho"), kể cả những món còn đủ. Ngày 01/10 ở District 1 có 18 tờ
như vậy, phần lớn vì hoá đơn bán lúc 10:10 mà phiếu điều chuyển từ NVHTN tới
14:09 mới nhập. Kho ERP lệch kho thật cho tới khi kế toán xử lý tay.

Anh Việt chọn cách B: trừ kho ngay khi ghi sổ, món nào còn thì trừ món đó,
món nào chưa có thì trừ bù khi hàng về, kèm nút trừ bù bấm tay.

CÁCH LÀM
--------
Hoá đơn bán vẫn đi đúng đường v542 (đủ hàng thì chính hoá đơn trừ kho, giá
vốn 632). Thiếu hàng thì hoá đơn ghi sổ không trừ kho như cũ, rồi NGAY SAU
khi ghi sổ máy lập một Phiếu xuất dùng (Material Issue, mã PXD-) gắn với hoá đơn, xuất
từ kho điểm bán những món đang có, Nợ 632. Phần còn thiếu chờ hàng về:

  - Phiếu kho hay phiếu kiểm kê nhập vào kho điểm bán: máy xếp việc trừ bù
    cho kho đó sau khi phiếu ghi sổ xong (frappe.db.after_commit).
  - Nhịp mỗi giờ quét lại phòng khi hàng về bằng đường không có hook.
  - Nút "Trừ bù" trên từng hoá đơn và "Trừ bù cả điểm" trên màn
    Hoá đơn chưa trừ kho.

Số đã trừ của một hoá đơn = tổng các Phiếu xuất dùng còn hiệu lực gắn với nó.
Số cần trừ = nhu_cau_kho của chính hoá đơn. Không lưu số đã trừ ở chỗ thứ hai
(bài học #205: một nguồn, không phải thêm chỗ nhớ gọi).

KHÔNG BAO GIỜ CHẶN BÁN. Mọi lỗi của trừ bù chỉ ghi lý do lên hoá đơn và Error
Log, lùi điểm lưu, hoá đơn vẫn ghi sổ.

WEBSITE
-------
Tab "In store" và tab bánh của order.thevagabondpatisserie.com KHÔNG đọc tồn
ERP. Chúng đọc phiếu Kiểm kho / Kiểm bánh, đếm cả hoá đơn nháp vừa lưu, nên
đã giữ hàng tạm theo thời gian thực từ trước. Trừ bù ở đây không làm website
trừ thêm lần nữa (ca kiểm thu_tru_kho_bu_550 chốt điều này).
"""

# ------------------------------------------------------------ phần thuần

SAI_SO = 0.000001

# Ô vgb_tru_bu trên hoá đơn bán.
BU_MOT_PHAN = "Một phần"
BU_DU = "Đủ"
BU_GO_TAY = "Gỡ tay"
GIA_TRI_BU = ("", BU_MOT_PHAN, BU_DU, BU_GO_TAY)

# Một nguồn cho chip trạng thái trên mọi màn (POS, Doanh thu Sales, Hoá đơn
# bán ra, Hoá đơn chưa trừ kho). Màn hình chỉ đọc khoá, không tự suy.
TT_DA_TRU = "da_tru"
TT_CHUA_TRU = "chua_tru"
TT_MOT_PHAN = "mot_phan"
TT_DA_TRU_BU = "da_tru_bu"

# Tình trạng kho hiện tại của phần còn thiếu, cho màn Hoá đơn chưa trừ kho.
KHO_DU = "kho_du"
KHO_MOT_PHAN = "kho_mot_phan"
KHO_HET = "kho_het"


def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def trang_thai_kho(r):
	"""Khoá trạng thái kho của một hoá đơn bán. THUẦN.

	"" là không có chip: nháp, hoá đơn không qua luồng bán trừ kho, hoặc tờ
	không có món theo dõi tồn. Thứ tự xét: còn thiếu trước, rồi mới đến đã
	trừ bù, để tờ đã trừ một phần không bao giờ hiện như đã xong.
	"""
	if not r or int(_so(r.get("docstatus"))) != 1:
		return ""
	bu = (r.get("vgb_tru_bu") or "").strip()
	if int(_so(r.get("vgb_chua_tru_kho"))):
		return TT_MOT_PHAN if bu == BU_MOT_PHAN else TT_CHUA_TRU
	if bu == BU_DU:
		return TT_DA_TRU_BU
	if int(_so(r.get("vgb_tru_kho_ban"))) and int(_so(r.get("update_stock"))):
		return TT_DA_TRU
	return ""


def con_thieu(can, da):
	"""{(mã, kho): số còn phải trừ} sau khi bớt phần đã trừ. THUẦN."""
	ra = {}
	for k in sorted(can):
		c = _so(can[k]) - _so((da or {}).get(k))
		if c > SAI_SO:
			ra[k] = round(c, 6)
	return ra


def ke_hoach(thieu, ton):
	"""Món nào trừ được bao nhiêu ngay lúc này. THUẦN.

	Trừ min(còn thiếu, tồn hiện tại), không bao giờ trừ quá tồn: kho không
	cho âm (Stock Settings allow_negative_stock = 0) và không được làm âm.
	"""
	ra = {}
	for k in sorted(thieu):
		lay = min(_so(thieu[k]), max(0.0, _so((ton or {}).get(k))))
		if lay > SAI_SO:
			ra[k] = round(lay, 6)
	return ra


def gia_tri_bu(da_co_phieu, con_lai):
	"""Giá trị ô vgb_tru_bu sau một lượt trừ bù. THUẦN."""
	if not da_co_phieu:
		return ""
	return BU_MOT_PHAN if con_lai else BU_DU


def nhan_dong(can, da, ton):
	"""Nhãn một món trên màn Hoá đơn chưa trừ kho. THUẦN."""
	thieu = _so(can) - _so(da)
	if thieu <= SAI_SO:
		return "da_tru"
	t = _so(ton)
	if t + SAI_SO >= thieu:
		return "du"
	if t > SAI_SO:
		return "mot_phan"
	return "het"


def nhan_hoa_don(nhan_cac_dong):
	"""Tình trạng kho của cả tờ từ nhãn các món còn thiếu. THUẦN."""
	con = [n for n in nhan_cac_dong if n != "da_tru"]
	if not con:
		return ""
	if all(n == "du" for n in con):
		return KHO_DU
	if any(n in ("du", "mot_phan") for n in con):
		return KHO_MOT_PHAN
	return KHO_HET


def gan_trang_thai(ds):
	"""Gắn khoá tt_kho cho từng dòng danh sách hoá đơn. THUẦN."""
	for r in ds or []:
		r["tt_kho"] = trang_thai_kho(r)
	return ds


def kho_bi_cham(dong_ds, kho_diem):
	"""Kho điểm bán vừa có hàng NHẬP vào từ một phiếu. THUẦN.

	dong_ds: các dòng phiếu (t_warehouse cho Phiếu kho, warehouse cho Phiếu
	kiểm kê, Phiếu nhập kho). Chỉ lấy kho thuộc danh sách kho điểm bán.
	"""
	ra = set()
	for d in dong_ds or []:
		for o in ("t_warehouse", "warehouse"):
			k = d.get(o)
			if k and k in kho_diem:
				ra.add(k)
	return sorted(ra)


# Chip chặng của màn Hoá đơn chưa trừ kho. Hai họ tên khác hẳn nhau để không
# nhầm: "Đã/Chưa trừ" là việc đã xảy ra trên sổ kho của hoá đơn; "Kho ..." là
# tồn HIỆN TẠI của phần còn thiếu, tức bấm Trừ bù lúc này thì được tới đâu.
CHANG = (
	("cho", "Chưa trừ kho", "📦"),
	("kho_du", "Kho đủ để trừ bù", "✅"),
	("kho_mot_phan", "Kho đủ một phần", "🟠"),
	("kho_het", "Kho chưa có hàng", "⛔"),
	("mot_phan", "Đã trừ một phần", "📦"),
	("go_tay", "Phiếu bù bị gỡ tay", "✋"),
	("da_tru_bu", "Đã trừ bù", "🔁"),
)


def thuoc_chang(o, k):
	"""Một tờ (đã gắn tt_kho, kho_nay) có thuộc chip chặng k không. THUẦN."""
	cho = o.get("tt_kho") in (TT_CHUA_TRU, TT_MOT_PHAN)
	if not k:
		return True
	if k == "cho":
		return cho
	if k in (KHO_DU, KHO_MOT_PHAN, KHO_HET):
		return cho and o.get("kho_nay") == k
	if k == "mot_phan":
		return o.get("tt_kho") == TT_MOT_PHAN
	if k == "go_tay":
		return cho and (o.get("vgb_tru_bu") or "") == BU_GO_TAY
	if k == "da_tru_bu":
		return o.get("tt_kho") == TT_DA_TRU_BU
	return False


def dem_chang(ds):
	ra = {"": len(ds or [])}
	for k, _, _ in CHANG:
		ra[k] = len([o for o in ds or [] if thuoc_chang(o, k)])
	return ra


# Hai lớp quyền. Xem: ai làm việc với hoá đơn bán. Trừ bù: người chịu trách
# nhiệm kho và sổ (kế toán, quản lý cửa hàng, giám đốc). Thu ngân xem được
# danh sách của quầy mình nhưng không bấm trừ bù.
QUYEN_TRU = frozenset({"System Manager", "Giám đốc", "Accounts User", "Accounts Manager",
	"VGB - Quản lý cửa hàng"})
QUYEN_XEM = QUYEN_TRU | frozenset({"Sales User", "Sales Manager"})


def duoc(vai, tap):
	return bool(set(vai or ()) & set(tap))


# ------------------------------------------------------- phần cần Frappe

import frappe
from frappe.utils import cint, flt, now_datetime

TRUONG_MOI = {
	"Sales Invoice": [
		dict(fieldname="vgb_tru_bu", label="Trừ bù kho", fieldtype="Select",
			options="\n" + "\n".join(GIA_TRI_BU[1:]), read_only=1, no_copy=1,
			in_standard_filter=1, insert_after="vgb_ly_do_chua_tru_kho",
			description="Máy lập Phiếu xuất dùng bù cho món bán lúc kho chưa có hàng. "
				"Một phần: còn món chờ hàng về. Đủ: đã trừ hết. Gỡ tay: có người huỷ phiếu bù, máy không tự trừ lại."),
	],
	"Stock Entry": [
		dict(fieldname="vgb_hd_tru_bu", label="Hoá đơn được trừ bù", fieldtype="Link",
			options="Sales Invoice", read_only=1, no_copy=1, search_index=1,
			insert_after="remarks",
			description="Phiếu xuất dùng máy lập để trừ kho cho hoá đơn bán lúc kho chưa có hàng."),
	],
}


def _kho_diem_ban(si):
	from vagabond import hach_toan_kho as hk
	return hk._kho_diem_ban(si)


def tat_ca_kho_diem():
	from vagabond import diem_ban
	return {d.get("kho_tang") for d in diem_ban.ds() if d.get("kho_tang")}


def kho_cho_rieng(kho_ds):
	"""Trong các kho này, kho nào có hoá đơn đơn sỉ (kho người bán chọn, v1255) đang chờ hàng."""
	kho_ds = sorted({k for k in kho_ds or [] if k})
	if not kho_ds:
		return set()
	loc = {"docstatus": 1, "vgb_tru_kho_ban": 1, "vgb_chua_tru_kho": 1}
	ra = set(frappe.get_all("Sales Invoice", filters=dict(loc, vgb_kho_xuat=["in", kho_ds]), pluck="vgb_kho_xuat",
		limit_page_length=0))
	# v1287: mỗi món của đơn sỉ ở kho của nó, không chỉ kho ghi ở đầu hoá đơn.
	cho = frappe.get_all("Sales Invoice", filters=dict(loc, vgb_kho_xuat=["is", "set"]), pluck="name", limit_page_length=0)
	return ra | {k for ds in _kho_tren_dong(cho).values() for k in ds if k in kho_ds}


def _kho_tren_dong(ten_ds):
	"""{hoá đơn: tập kho trên các dòng hàng} của các hoá đơn sỉ."""
	ra = {}
	for lo in _lo(ten_ds):
		for r in frappe.db.sql("""select distinct parent, warehouse from `tabSales Invoice Item`
			where parenttype = 'Sales Invoice' and parent in %(ten)s and ifnull(warehouse, '') != ''""", {"ten": tuple(lo)}):
			ra.setdefault(r[0], set()).add(r[1])
	return ra


def _la_hang_ton(ma):
	return bool(ma and frappe.get_cached_value("Item", ma, "is_stock_item"))


def can_cua(si, kho):
	"""Lượng phải trừ theo (mã, kho), đúng đơn vị kho của lõi."""
	return can_tu_dong(si.get("items") or [], si.get("packed_items") or [], kho, si.get("posting_date"),
		si.get("vgb_nvl_ct"), si=si)


def can_tu_dong(items, packed, kho, ngay=None, ct_luu=None, moc=None, si=None):
	"""Một nguồn cho số cần trừ: dùng cho cả một tờ (can_cua) lẫn cả lô (_dung).

	items: dòng hàng có item_code, stock_qty; packed: thành phần bộ có
	item_code, qty. Món theo dõi tồn kho, cộng nguyên liệu theo công thức của
	món không theo dõi tồn (v877, tru_nvl_cong_thuc) khi hoá đơn ghi từ ngày bật.
	ct_luu: số nguyên liệu công thức đã chốt lúc ghi sổ (ô vgb_nvl_ct); có thì
	dùng đúng số đó, không đọc lại công thức mặc định hiện tại (Codex #833 P1).
	moc: ngày bật đã đọc sẵn khi tính cả lô; None thì tự đọc (nút Trừ bù).
	si: hoá đơn, để biết từng dòng trừ ở kho nào (hach_toan_kho.kho_cua_dong); thành phần bộ theo kho dòng bộ.
	"""
	from vagabond.hach_toan_kho import kho_cua_dong, nhu_cau_kho
	from vagabond.tru_nvl_cong_thuc import can_cong_thuc, doc_luu
	si = si or {}
	kho_bo = {d.get("name"): kho_cua_dong(si, d, kho) for d in items if d.get("name")}
	dong = [frappe._dict(item_code=d.get("item_code"), warehouse=kho_cua_dong(si, d, kho), stock_qty=d.get("stock_qty"))
		for d in items if _la_hang_ton(d.get("item_code"))]
	tp = [frappe._dict(item_code=p.get("item_code"), warehouse=kho_bo.get(p.get("parent_detail_docname")) or kho, qty=p.get("qty"))
		for p in packed if _la_hang_ton(p.get("item_code"))]
	chot = doc_luu(ct_luu)
	if chot is None:
		chot = can_cong_thuc(items, kho, ngay, moc)
	tp += [frappe._dict(item_code=ma, warehouse=k, qty=sl) for (ma, k), sl in sorted(chot.items())]
	return nhu_cau_kho(dong, tp)


def da_tru_cua(ten_si):
	"""{(mã, kho): số} đã trừ của hoá đơn, cộng HAI nguồn chứng từ.

	1. Sổ kho của chính hoá đơn (hoá đơn tự trừ kho, update_stock=1). Đọc
	   Stock Ledger Entry nên gồm cả thành phần bộ sản phẩm.
	2. Các Phiếu xuất dùng bù còn hiệu lực gắn hoá đơn.
	Codex 3c93e55 F3: trước đây chỉ đọc nguồn 2, tờ trừ trực tiếp hiện "Đã trừ
	0" cạnh chip "Đã trừ kho". Một hàm cho cả màn và tru_bu, không tính lại ở
	chỗ khác.
	"""
	return da_tru_nhieu([ten_si]).get(ten_si, {})


# Số tên mỗi câu "in (...)": một tháng có thể hơn nghìn hoá đơn (Khải 10/12/2026).
LO_TEN = 400


def _lo(ten):
	ten = list(ten or [])
	for i in range(0, len(ten), LO_TEN):
		yield ten[i:i + LO_TEN]


def da_tru_nhieu(ten_ds):
	"""{hoá đơn: {(mã, kho): số}} đã trừ của nhiều hoá đơn, đọc theo lô.

	Cùng HAI nguồn như da_tru_cua (hàm đó gọi hàm này với một tên), để màn
	danh sách, Xuất Excel và nút Trừ bù không bao giờ tính hai cách.
	"""
	ra = {}
	for lo in _lo(ten_ds):
		for r in frappe.db.sql("""select voucher_no, item_code, warehouse, -sum(actual_qty)
			from `tabStock Ledger Entry`
			where voucher_type = 'Sales Invoice' and voucher_no in %(ten)s and is_cancelled = 0
			group by voucher_no, item_code, warehouse""", {"ten": tuple(lo)}):
			if flt(r[3]) > 0:
				m = ra.setdefault(r[0], {})
				m[(r[1], r[2])] = m.get((r[1], r[2]), 0) + flt(r[3])
		for r in frappe.db.sql("""select s.vgb_hd_tru_bu, d.item_code, d.s_warehouse, sum(d.transfer_qty)
			from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
			where s.vgb_hd_tru_bu in %(ten)s and s.docstatus = 1 and ifnull(d.s_warehouse, '') != ''
			group by s.vgb_hd_tru_bu, d.item_code, d.s_warehouse""", {"ten": tuple(lo)}):
			m = ra.setdefault(r[0], {})
			m[(r[1], r[2])] = m.get((r[1], r[2]), 0) + flt(r[3])
	return ra


def _dong_hang_nhieu(ten_ds):
	"""({hoá đơn: [dòng hàng]}, {hoá đơn: [thành phần bộ]}) đọc theo lô."""
	items, packed = {}, {}
	for lo in _lo(ten_ds):
		for r in frappe.db.sql("""select parent, name, item_code, stock_qty, warehouse from `tabSales Invoice Item`
			where parenttype = 'Sales Invoice' and parent in %(ten)s order by parent, idx""",
				{"ten": tuple(lo)}, as_dict=True):
			items.setdefault(r.parent, []).append(r)
		for r in frappe.db.sql("""select parent, item_code, qty, parent_detail_docname from `tabPacked Item`
			where parenttype = 'Sales Invoice' and parent in %(ten)s order by parent, idx""",
				{"ten": tuple(lo)}, as_dict=True):
			packed.setdefault(r.parent, []).append(r)
	return items, packed


def _phieu_nhieu(ten_ds):
	"""{hoá đơn: [Phiếu xuất dùng bù còn hiệu lực]} đọc theo lô."""
	ra = {}
	for lo in _lo(ten_ds):
		for r in frappe.get_all("Stock Entry", filters={"vgb_hd_tru_bu": ["in", lo], "docstatus": 1},
				fields=["name", "vgb_hd_tru_bu"], order_by="name asc", limit_page_length=0):
			ra.setdefault(r.vgb_hd_tru_bu, []).append(r.name)
	return ra


def _ton(cap, khoa=False):
	from erpnext.stock.utils import get_stock_balance
	from vagabond.hach_toan_kho import ton_sau_khoa
	return {(ma, kho): ton_sau_khoa(ma, kho) if khoa else flt(get_stock_balance(ma, kho))
		for (ma, kho) in sorted(cap)}


O_TRU_BU = ("docstatus", "vgb_chua_tru_kho", "vgb_tru_bu", "vgb_ly_do_chua_tru_kho")


def luot_khac_vua_tru(khoa, si):
	"""Trong lúc chờ khoá hoá đơn đã có lượt khác trừ xong chưa. THUẦN.

	khoa: dòng đọc bằng câu khoá (số mới nhất); si: bản đọc theo ảnh chụp. Lệch nhau thì phiếu bù của
	lượt kia cũng không thấy được trong lượt này, tính tiếp là trừ kho hai lần.
	"""
	return any(str(khoa.get(o) or "") != str(si.get(o) or "") for o in O_TRU_BU)


def _ghi_hd(si, gia_tri):
	"""Ghi trạng thái lên hoá đơn đã ghi sổ, cả bản trong bộ nhớ nếu có."""
	if si.get("vgb_tang_so_cai") and "vgb_chua_tru_kho" in gia_tri:
		# Đơn tặng: dấu Chờ giá vốn đi cùng dấu Chưa trừ kho (v1262).
		gia_tri = dict(gia_tri, vgb_tang_cho_gia_von=cint(gia_tri["vgb_chua_tru_kho"]))
	frappe.db.set_value("Sales Invoice", si.name, gia_tri, update_modified=False)
	for k, v in gia_tri.items():
		si.set(k, v)


def _tt_chi_phi(si):
	for d in si.get("items") or []:
		if d.get("cost_center"):
			return d.cost_center
	return si.get("cost_center") or frappe.get_cached_value("Company", si.company, "cost_center")


def tk_gia_von(si, kho):
	"""Tài khoản nhận giá vốn của phiếu bù: đơn tặng 64181, hoá đơn bán 632. Chưa khai đúng thì ném."""
	if si.get("vgb_tang_so_cai"):
		from vagabond.hang_tang_kho import tk_gia_von as tk_tang
		return tk_tang(kho, si.company)
	from vagabond.hach_toan_kho import _kiem_cau_hinh
	return _kiem_cau_hinh(kho, si.company)


def _lap_phieu(si, kho, tk, lay, nguon):
	se = frappe.new_doc("Stock Entry")
	se.stock_entry_type = "Material Issue"
	se.purpose = "Material Issue"
	se.company = si.company
	cac_kho = {k for _ma, k in lay}
	se.from_warehouse = cac_kho.pop() if len(cac_kho) == 1 else kho
	se.vgb_hd_tru_bu = si.name
	se.remarks = ("Trừ kho bù cho hoá đơn %s (bán lúc kho chưa có hàng, hoặc nguyên liệu theo công thức món "
		"không theo dõi tồn). Lập bởi: %s." % (si.name, nguon))[:1000]
	tt = _tt_chi_phi(si)
	for (ma, k), sl in sorted(lay.items()):
		dvt = frappe.get_cached_value("Item", ma, "stock_uom")
		se.append("items", {"item_code": ma, "s_warehouse": k, "qty": sl, "uom": dvt, "stock_uom": dvt,
			"conversion_factor": 1, "transfer_qty": sl, "expense_account": tk, "cost_center": tt})
	se.flags.ignore_permissions = True
	se.flags.vgb_may_tru_bu = 1
	se.insert()
	se.submit()
	return se.name


def _lap_cac_phieu(si, kho, tk, lay, nguon):
	"""Lập phiếu bù cho cả nhóm món; lõi từ chối thì thử TỪNG MÓN một.

	Một món lỗi lô (lô tắt, lô không đủ) không được kéo các món khác về
	"chưa trừ" như v542. Trả về (danh sách phiếu, {(mã, kho): đã lấy}, lỗi).
	"""
	from vagabond.lo_hang import lui_diem_luu

	def mot_lan(phan):
		moc = "vgb_bp_" + frappe.generate_hash(length=10)
		frappe.db.savepoint(moc)
		try:
			return _lap_phieu(si, kho, tk, phan, nguon), None
		except Exception as loi:
			lui_diem_luu(moc)
			frappe.clear_last_message()
			if not isinstance(loi, frappe.ValidationError):
				raise
			return None, str(loi) or type(loi).__name__
	ten, loi = mot_lan(lay)
	if ten:
		return [ten], dict(lay), []
	if len(lay) == 1:
		return [], {}, [loi]
	phieu, da_lay, cac_loi = [], {}, []
	for k in sorted(lay):
		ten, loi = mot_lan({k: lay[k]})
		if ten:
			phieu.append(ten)
			da_lay[k] = lay[k]
		else:
			cac_loi.append("%s: %s" % (k[0], loi))
	return phieu, da_lay, cac_loi


def tru_bu(ten_si, nguon="máy", tay=False, tran=None, vua_lam=None):
	"""Trừ phần còn thiếu của một hoá đơn bằng tồn hiện có. Không bao giờ ném.

	tay=True: người bấm nút, được trừ lại cả tờ "Gỡ tay". Lượt tự động bỏ
	qua tờ đó để không lập lại phiếu kế toán vừa huỷ có chủ ý.
	tran: {(mã, kho): số tối đa} lượt tự ghi sản xuất dành cho tờ này (v1170), mã không có thì không giới hạn.
	vua_lam: {(mã, kho)} bánh lượt đó vừa nhập kho hôm nay: nhập sau lần đếm nên trừ cũng phải sau lần đếm.

	v1172: món đã kiểm kê sau lúc bán thì phần bán đó đã nằm trong số đếm, không trừ nữa.
	"""
	from vagabond import hach_toan_kho as hk
	from vagabond.lo_hang import lui_diem_luu
	if frappe.flags.get("vgb_dang_tru_bu"):
		return {"ok": 0, "loi": "Đang trừ bù trong cùng lượt."}
	moc = "vgb_bu_" + frappe.generate_hash(length=10)
	frappe.db.savepoint(moc)
	frappe.flags.vgb_dang_tru_bu = True
	try:
		khoa = frappe.db.sql("select %s from `tabSales Invoice` where name=%%s for update" % ", ".join(O_TRU_BU),
			(ten_si,), as_dict=True)
		si = frappe.get_doc("Sales Invoice", ten_si)
		if khoa and luot_khac_vua_tru(khoa[0], si):
			return {"ok": 1, "bo_qua": "Hoá đơn vừa được trừ kho ở lượt khác. Tải lại để xem."}
		if si.docstatus != 1 or not cint(si.get("vgb_tru_kho_ban")) or not cint(si.get("vgb_chua_tru_kho")):
			return {"ok": 1, "bo_qua": "Hoá đơn không còn chờ trừ kho."}
		bu_cu = si.get("vgb_tru_bu") or ""
		if bu_cu == BU_GO_TAY and not tay:
			return {"ok": 1, "bo_qua": "Phiếu bù đã bị gỡ tay, chờ người bấm Trừ bù."}
		kho = _kho_diem_ban(si)
		if not kho:
			return {"ok": 0, "loi": "Điểm bán chưa khai kho xuất (Cài đặt > Điểm bán)."}
		try:
			tk = tk_gia_von(si, kho)
		except Exception as loi:
			frappe.clear_last_message()
			return {"ok": 0, "loi": "Cấu hình kho hoặc tài khoản giá vốn chưa hợp lệ: %s" % loi}
		da = da_tru_cua(si.name)
		thieu = con_thieu(can_cua(si, kho), da)
		try:
			for k in sorted({k for _ma, k in thieu} - {kho}):
				tk_gia_von(si, k)
		except Exception as loi:
			frappe.clear_last_message()
			return {"ok": 0, "loi": "Cấu hình kho hoặc tài khoản giá vốn chưa hợp lệ: %s" % loi}
		from vagabond import moc_dem
		ban_luc = moc_dem.luc_ban(si)
		dem = {k: v for k, v in moc_dem.dem_sau(thieu, ban_luc).items() if k not in (vua_lam or ())}
		cho_dem = {}
		if dem and vua_lam is None and _cho_luot_dem(ban_luc):
			# Tối nay máy còn ghi phần bếp làm cho đúng các hoá đơn này: để nguyên, chưa kết luận.
			cho_dem = {k: thieu[k] for k in dem}
		thieu = {k: v for k, v in thieu.items() if k not in dem}
		ton = _ton(thieu, khoa=True)
		if tran:
			ton = {k: min(v, flt(tran[k])) if k in tran else v for k, v in ton.items()}
		lay = ke_hoach(thieu, ton)
		phieu, da_lay, cac_loi = _lap_cac_phieu(si, kho, tk, lay, nguon) if lay else ([], {}, [])
		con = con_thieu(thieu, da_lay)
		con.update(cho_dem)
		if phieu or not con:
			bu = gia_tri_bu(bool(da) or bool(phieu), con)
		else:
			bu = bu_cu
		gia_tri = {"vgb_tru_bu": bu}
		if con:
			cau = "Còn chờ hàng về: " + hk.ly_do_thieu(
				[(m, k, c, max(0.0, ton.get((m, k), 0) - da_lay.get((m, k), 0))) for (m, k), c in sorted(con.items())])
			if cac_loi:
				cau += ". Lỗi lúc trừ: " + "; ".join(cac_loi)
			gia_tri["vgb_ly_do_chua_tru_kho"] = cau[:1000]
		else:
			gia_tri["vgb_chua_tru_kho"] = 0
			gia_tri["vgb_ly_do_chua_tru_kho"] = ("Đã trừ bù đủ lúc %s." % str(now_datetime())[:16]
				if da or phieu or not dem else "")
		if dem and not cho_dem:
			# Giá trị phần này đã nằm ở bút toán chênh lệch của phiếu kiểm kê, không ghi thêm 632.
			gia_tri["vgb_ly_do_chua_tru_kho"] = ("%s Đã nằm trong kiểm kê, không trừ thêm: %s." % (
				gia_tri["vgb_ly_do_chua_tru_kho"], ", ".join("%s (đếm %s)" % (m, moc_dem.gio_vn(v))
				for (m, _k), v in sorted(dem.items())))).strip()[:1000]
		_ghi_hd(si, gia_tri)
		return {"ok": 1, "phieu": phieu, "da_tru": {"%s|%s" % k: v for k, v in da_lay.items()},
			"con_thieu": {"%s|%s" % k: v for k, v in con.items()}, "loi_mon": cac_loi}
	except Exception as loi:
		lui_diem_luu(moc)
		frappe.clear_last_message()
		cau = str(loi) or type(loi).__name__
		try:
			frappe.db.set_value("Sales Invoice", ten_si, "vgb_ly_do_chua_tru_kho",
				("Trừ bù chưa được: %s" % cau)[:1000], update_modified=False)
		except Exception:
			pass
		if not isinstance(loi, frappe.ValidationError):
			frappe.log_error(frappe.get_traceback(), "tru_kho_bu: %s" % ten_si)
		return {"ok": 0, "loi": cau}
	finally:
		frappe.flags.vgb_dang_tru_bu = False


def _cho_luot_dem(ban_luc):
	"""Hoá đơn hôm nay còn chờ lượt máy ghi sản xuất 23:35 (may_ghi_sx) hay không."""
	from frappe.utils import nowdate
	from vagabond.may_ghi_sx import moc_hieu_luc
	moc, ngay = moc_hieu_luc(), str(ban_luc)[:10]
	return bool(moc and ngay >= str(moc)[:10] and ngay >= nowdate())


def _hd_cho(kho=None, tu_dong=True, diem=None):
	"""Hoá đơn đã ghi sổ còn chờ trừ kho, cũ trước, tuỳ chọn theo một kho.

	Codex 3c93e55 F1: KHÔNG cắt số dòng trước khi lọc Gỡ tay và lọc kho. Cắt
	300 dòng đầu thì 300 tờ Gỡ tay, kho khác hay thiếu hàng đứng đầu sẽ chặn
	mãi tờ sau. Tập chờ chỉ gồm tờ còn Chưa trừ kho từ ngày bật, đọc ba cột
	nhẹ, nên đọc đủ rồi lọc bằng Python.
	"""
	from vagabond import hach_toan_kho as hk
	loc = {"docstatus": 1, "vgb_tru_kho_ban": 1, "vgb_chua_tru_kho": 1}
	moc = hk._moc(hk.O_BAN_TU)
	if tu_dong:
		# v1134: đã bật máy tự ghi sản xuất thì bánh máy ghi là của hoá đơn từ ngày bật; tờ
		# cũ hơn không tự lấy phần đó, chỉ trừ khi người bấm Trừ bù (may_ghi_sx.py).
		from vagabond.may_ghi_sx import moc_hieu_luc
		may = moc_hieu_luc()
		if may and (not moc or str(may) > str(moc)):
			moc = str(may)
	if moc:
		loc["posting_date"] = [">=", moc]
	ds = frappe.get_all("Sales Invoice", filters=loc, fields=["name", "vgb_quay", "vgb_kho_xuat", "vgb_tru_bu"],
		order_by="posting_date asc, posting_time asc, name asc", limit_page_length=0)
	# Lọc "Gỡ tay" bằng Python: ô Select để trống là NULL, phép != của SQL
	# loại luôn NULL, tức là loại cả những tờ chưa trừ bù lần nào.
	if tu_dong:
		ds = [r for r in ds if (r.vgb_tru_bu or "") != BU_GO_TAY]
	if not kho:
		return [r.name for r in ds]
	# diem: nút Trừ bù cả điểm gồm cả đơn sỉ của điểm đó xuất từ kho khác (v1255), đúng tập màn đang hiện.
	from vagabond import diem_ban
	# v1287: hàng về kho nào thì gọi cả đơn sỉ có MÓN chờ ở kho đó.
	tren_dong = _kho_tren_dong([r.name for r in ds if r.get("vgb_kho_xuat") and r.vgb_kho_xuat != kho])
	return [r.name for r in ds if _kho_diem_ban(r) == kho or kho in tren_dong.get(r.name, ())
		or (diem and r.get("vgb_kho_xuat") and (diem_ban.ma_theo_quay(r.vgb_quay) or "SALES") == diem)]


def tru_bu_kho(kho=None, nguon="máy: hàng về kho"):
	"""Việc nền: trừ bù cho mọi hoá đơn chờ của một kho (hoặc mọi kho).

	Ghi sổ từng hoá đơn một lần commit: hỏng tờ sau không làm mất tờ trước.
	"""
	kq = {"xong": 0, "mot_phan": 0, "loi": 0}
	for ten in _hd_cho(kho):
		r = tru_bu(ten, nguon=nguon)
		if not r.get("ok"):
			kq["loi"] += 1
		elif r.get("phieu") and r.get("con_thieu"):
			kq["mot_phan"] += 1
		elif r.get("phieu"):
			kq["xong"] += 1
		frappe.db.commit()
	return kq


def quet_moi_gio():
	tru_bu_kho(None, nguon="máy: nhịp mỗi giờ")


# ------------------------------------------------------------ hook

def khi_ghi_so_hd(doc, method=None):
	"""on_submit Sales Invoice: thiếu hàng thì trừ ngay những món đang có.

	v877: tờ có món bung công thức (tru_nvl_cong_thuc) thì nguyên liệu luôn
	trừ bằng Phiếu xuất dùng gắn hoá đơn: chốt số nguyên liệu theo công thức
	lúc ghi sổ vào ô vgb_nvl_ct (trừ bù về sau dùng đúng số này), đánh dấu chờ
	trừ rồi trừ ngay.
	"""
	if not cint(doc.get("vgb_tru_kho_ban")):
		return
	try:
		if not doc.get("vgb_nvl_ct"):
			from vagabond.tru_nvl_cong_thuc import ap_dung, can_cong_thuc, dong_luu
			if ap_dung(doc.get("posting_date")):
				# Chốt cả kết quả rỗng (Codex #833 P2): công thức thêm hay đổi kho nguồn
				# sau này không được kéo thêm nguyên liệu vào hoá đơn đã ghi sổ.
				can_ct = can_cong_thuc(doc.get("items") or [], _kho_diem_ban(doc), doc.get("posting_date"))
				gt = {"vgb_nvl_ct": dong_luu(can_ct)}
				if can_ct and not cint(doc.get("vgb_chua_tru_kho")):
					gt["vgb_chua_tru_kho"] = 1
					gt["vgb_ly_do_chua_tru_kho"] = "Chờ trừ nguyên liệu theo công thức món không theo dõi tồn."
				_ghi_hd(doc, gt)
		if not cint(doc.get("vgb_chua_tru_kho")):
			return
		tru_bu(doc.name, nguon="máy: lúc ghi sổ hoá đơn")
		# Đọc lại trạng thái vào bản trong bộ nhớ cho các hook sau.
		for o in ("vgb_chua_tru_kho", "vgb_ly_do_chua_tru_kho", "vgb_tru_bu"):
			doc.set(o, frappe.db.get_value("Sales Invoice", doc.name, o))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tru_kho_bu: on_submit %s" % doc.name)


def khi_huy_hd(doc, method=None):
	"""on_cancel Sales Invoice: huỷ theo các Phiếu xuất dùng bù, trả hàng về kho.

	Chạy ở on_cancel, trước phép kiểm liên kết ngược của Frappe, nên hoá đơn
	huỷ được mà không bắt người dùng đi huỷ từng phiếu bù.
	"""
	ds = frappe.get_all("Stock Entry", filters={"vgb_hd_tru_bu": doc.name, "docstatus": 1}, pluck="name")
	if not ds:
		return
	frappe.flags.vgb_huy_theo_hd = doc.name
	try:
		for ten in ds:
			se = frappe.get_doc("Stock Entry", ten)
			se.flags.ignore_permissions = True
			se.cancel()
	finally:
		frappe.flags.vgb_huy_theo_hd = None


def khi_huy_phieu(doc, method=None):
	"""on_cancel Stock Entry: phiếu bù bị huỷ tay thì hoá đơn về Chưa trừ kho."""
	ten = doc.get("vgb_hd_tru_bu")
	if not ten or frappe.flags.get("vgb_huy_theo_hd") == ten:
		return
	si = frappe.get_doc("Sales Invoice", ten)
	if si.docstatus != 1:
		return
	kho = _kho_diem_ban(si)
	con = con_thieu(can_cua(si, kho), da_tru_cua(ten)) if kho else {"?": 1}
	gia_tri = {"vgb_tru_bu": BU_GO_TAY}
	if con:
		gia_tri["vgb_chua_tru_kho"] = 1
		gia_tri["vgb_ly_do_chua_tru_kho"] = ("Phiếu xuất dùng bù %s đã bị huỷ lúc %s. Bấm Trừ bù khi cần trừ lại."
			% (doc.name, str(now_datetime())[:16]))
	_ghi_hd(si, gia_tri)


def khi_nhap_kho(doc, method=None):
	"""on_submit Phiếu kho / Phiếu kiểm kê / Phiếu nhập kho vào kho điểm bán.

	Chỉ xếp việc, chạy sau khi phiếu commit xong. Không làm chậm phiếu nhập,
	không để lỗi trừ bù làm hỏng phiếu nhập.
	"""
	if doc.get("vgb_hd_tru_bu"):
		return
	if frappe.flags.get("vgb_dang_may_ghi_sx"):
		# v1134: lượt máy ghi sản xuất tự trừ kho đúng các hoá đơn của nó ngay sau đó.
		return
	try:
		dong_ds = doc.get("items") or []
		kho_ds = kho_bi_cham(dong_ds, tat_ca_kho_diem()
			| kho_cho_rieng([d.get("t_warehouse") or d.get("warehouse") for d in dong_ds]))
	except Exception:
		return
	for kho in kho_ds:
		# Codex 3c93e55 F2: enqueue của lõi chạm Redis (get_job, get_queue)
		# ngay lúc gọi, kể cả với enqueue_after_commit. Lỗi ở đó từng thoát ra
		# khỏi on_submit và lùi cả phiếu nhập. Nay chỉ đăng ký một việc nhỏ
		# chạy SAU commit, việc đó tự nuốt lỗi; trượt thì nhịp mỗi giờ bù.
		try:
			frappe.db.after_commit.add(_viec_sau_commit(kho))
		except Exception:
			_xep_viec(kho)


def _viec_sau_commit(kho):
	return lambda: _xep_viec(kho)


def _xep_viec(kho):
	"""Xếp việc trừ bù cho một kho. Không bao giờ ném."""
	try:
		frappe.enqueue("vagabond.tru_kho_bu.tru_bu_kho", queue="long", kho=kho,
			job_id="vgb_tru_bu_" + frappe.scrub(kho), deduplicate=True)
	except Exception:
		try:
			frappe.log_error(frappe.get_traceback(), "tru_kho_bu: chưa xếp được việc trừ bù %s" % kho)
		except Exception:
			pass


# ------------------------------------------------------------ app

def _vai():
	return set(frappe.get_roles())


def _kiem_xem():
	if not duoc(_vai(), QUYEN_XEM):
		frappe.throw("Bạn chưa có quyền xem hoá đơn chưa trừ kho.", frappe.PermissionError)


def _kiem_tru():
	if not duoc(_vai(), QUYEN_TRU):
		frappe.throw("Chỉ kế toán, quản lý cửa hàng hoặc giám đốc được bấm trừ bù.", frappe.PermissionError)


_O_DS = ["name", "posting_date", "posting_time", "customer_name", "grand_total", "vgb_quay", "vgb_kho_xuat",
	"vgb_chua_tru_kho", "vgb_ly_do_chua_tru_kho", "vgb_tru_bu", "vgb_tru_kho_ban", "update_stock", "docstatus",
	"vgb_nvl_ct"]


def _dung(rows):
	"""Từng tờ kèm từng món: cần, đã trừ, tồn hiện tại, nhãn.

	Đọc THEO LÔ (dòng hàng, số đã trừ, phiếu bù, tồn) thay vì mở từng hoá
	đơn: cả tháng hơn nghìn tờ vẫn đủ nhanh để đếm chip đúng trên toàn bộ tập
	và Xuất Excel đủ dòng (Khải 10/12/2026). Số cần và số đã trừ đi qua đúng
	can_tu_dong và da_tru_nhieu như nút Trừ bù.
	"""
	from vagabond import diem_ban
	ten_diem = diem_ban.ten_diem()
	ten_ds = [r.name for r in rows]
	items, packed = _dong_hang_nhieu(ten_ds)
	da_ds = da_tru_nhieu(ten_ds)
	phieu_ds = _phieu_nhieu(ten_ds)
	tam, cap_ton = [], set()
	# v1146: ngày bật đọc một lần cho cả lượt, trước đây mỗi tờ một câu đọc cơ sở dữ liệu.
	from vagabond.tru_nvl_cong_thuc import moc_ap_dung
	moc = moc_ap_dung() if rows else ""
	ma_quay, kho_quay = diem_ban.tra_ma_quay(), {}
	for r in rows:
		q = (r.vgb_quay, r.get("vgb_kho_xuat") or "")
		if q not in kho_quay:
			kho_quay[q] = _kho_diem_ban(r)
		kho = kho_quay[q]
		can = can_tu_dong(items.get(r.name, []), packed.get(r.name, []), kho, r.get("posting_date"),
			r.get("vgb_nvl_ct"), moc, si=r) if kho else {}
		cap_ton.update(can)
		tam.append((r, kho, can, da_ds.get(r.name, {})))
	ton = _ton(cap_ton)
	ra = []
	for r, kho, can, da in tam:
		dong = []
		for (ma, k) in sorted(can):
			dong.append({"ma": ma, "kho": k, "ten": frappe.get_cached_value("Item", ma, "item_name") or ma,
				"dvt": frappe.get_cached_value("Item", ma, "stock_uom") or "",
				"can": can[(ma, k)], "da_tru": flt(da.get((ma, k))), "ton": ton.get((ma, k), 0),
				"nhan": nhan_dong(can[(ma, k)], da.get((ma, k)), ton.get((ma, k)))})
		o = dict(r)
		o["tt_kho"] = trang_thai_kho(r)
		o["kho_nay"] = nhan_hoa_don([d["nhan"] for d in dong]) if cint(r.vgb_chua_tru_kho) else ""
		o["diem"] = ma_quay(r.vgb_quay) or "SALES"
		o["ten_diem"] = ten_diem.get(o["diem"], o["diem"])
		o["kho"] = kho
		o["dong"] = dong
		o["phieu"] = phieu_ds.get(r.name, [])
		ra.append(o)
	return ra


def _tap(diem=None, ky=None, tu=None, den=None, tim=None):
	"""Tập ĐỦ đã lọc điểm, ngày, ô tìm; CHƯA lọc chặng (để đếm chip).

	Không cắt ở đây. Trước v771 tập bị cắt 500 tờ mới nhất TRƯỚC khi đếm chip
	và lọc chặng, nên chip "Chưa trừ kho 464" chỉ là số trong 500 tờ đó và
	màn báo phải chia khoảng ngày (Khải 10/12/2026, sổ mẫu lỗi loại 2). Màn
	hình chỉ cắt danh sách thẻ SAU khi đã đếm và lọc chặng (cat_man).
	"""
	from frappe.utils import nowdate
	from vagabond import diem_ban
	from vagabond import hach_toan_kho as hk
	from vagabond.khung.cong_cu_ds import khoang_ky
	a, b = khoang_ky(ky, nowdate(), tu, den)
	loc = {"docstatus": 1, "vgb_tru_kho_ban": 1}
	moc = hk._moc(hk.O_BAN_TU)
	tu_ngay = max(str(a or ""), str(moc or "")[:10]) or None
	if tu_ngay and b:
		loc["posting_date"] = ["between", [tu_ngay, b]]
	elif tu_ngay:
		loc["posting_date"] = [">=", tu_ngay]
	elif b:
		loc["posting_date"] = ["<=", b]
	q = (tim or "").strip()
	if q:
		mau = "%" + q + "%"
		ten = set(frappe.db.sql_list("""select name from `tabSales Invoice`
			where name like %s or customer_name like %s""", (mau, mau)))
		ten.update(frappe.db.sql_list("""select distinct parent from `tabSales Invoice Item`
			where item_code like %s or item_name like %s""", (mau, mau)))
		loc["name"] = ["in", sorted(ten) or [""]]
	ds = frappe.get_all("Sales Invoice", filters=loc,
		or_filters={"vgb_chua_tru_kho": 1, "vgb_tru_bu": ["in", [BU_DU, BU_MOT_PHAN, BU_GO_TAY]]},
		fields=_O_DS, order_by="posting_date desc, posting_time desc", limit_page_length=0)
	chon = (diem or "").strip().upper()
	if chon:
		ma_quay = diem_ban.tra_ma_quay()
		ds = [r for r in ds if (ma_quay(r.vgb_quay) or "SALES") == chon]
	return _dung(ds)


# Số thẻ hiện mỗi lượt trên màn (điện thoại vẽ hơn nghìn thẻ là treo).
# Chip đếm và Xuất Excel luôn tính trên tập ĐỦ; nút "Xem thêm" mở thêm từng
# lượt TRAN thẻ.
TRAN = 500


def so_the(so):
	"""Số thẻ màn xin hiện. THUẦN. Rỗng, sai, nhỏ hơn TRAN thì là TRAN."""
	try:
		n = int(so)
	except (TypeError, ValueError):
		return TRAN
	return max(TRAN, n)


def cat_man(tap, chang, so=None):
	"""Lọc chặng rồi mới cắt. THUẦN. Trả (thẻ hiện, tổng tờ của chặng, số chưa hiện)."""
	loc = [o for o in tap if thuoc_chang(o, chang)]
	n = so_the(so)
	return loc[:n], len(loc), max(0, len(loc) - n)


@frappe.whitelist()
def ds_chua_tru_kho(diem=None, chang="cho", ky=None, tu=None, den=None, tim=None, so=None):
	"""Màn Hoá đơn chưa trừ kho: tờ còn chờ, tờ đã trừ bù, tờ gỡ tay."""
	from vagabond import diem_ban
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('TRUKHO', lambda: _kiem_xem())
	tap = _tap(diem, ky, tu, den, tim)
	hien, tong, con = cat_man(tap, chang, so)
	return {"hd": hien, "dem": dem_chang(tap), "tong": tong, "bi_cat": con, "gioi_han": len(hien),
		"chang": [{"k": k, "ten": t, "ic": ic} for k, t, ic in CHANG],
		"duoc_tru": 1 if duoc(_vai(), QUYEN_TRU) else 0,
		"diem": [{"ma": d["ma"], "ten": d["ten_ngan"]} for d in diem_ban.ds()]}


def xuat_ds(diem=None, chang="cho", ky=None, tu=None, den=None, tim=None, **khac):
	"""Adapter Xuất Excel: một dòng một món, đúng tập đang lọc trên màn."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('TRUKHO', lambda: _kiem_xem())
	# Xuất Excel lấy ĐỦ dòng, không cắt TRAN như màn hình.
	tap = _tap(diem, ky, tu, den, tim)
	nhan_tt = {TT_DA_TRU: "Đã trừ kho", TT_CHUA_TRU: "Chưa trừ kho", TT_MOT_PHAN: "Đã trừ một phần",
		TT_DA_TRU_BU: "Đã trừ bù"}
	nhan_mon = {"da_tru": "Đã trừ", "du": "Đủ để trừ", "mot_phan": "Trừ được một phần", "het": "Kho chưa có"}
	dong = []
	for o in tap:
		if not thuoc_chang(o, chang):
			continue
		for d in o["dong"] or [{}]:
			dong.append({"hd": o["name"], "ngay": o["posting_date"], "gio": str(o.get("posting_time") or "")[:5],
				"diem": o["ten_diem"], "tt": nhan_tt.get(o["tt_kho"], ""), "ma": d.get("ma"), "ten": d.get("ten"),
				"dvt": d.get("dvt"), "can": d.get("can"), "da_tru": d.get("da_tru"), "ton": d.get("ton"),
				"mon": nhan_mon.get(d.get("nhan"), ""), "phieu": ", ".join(o["phieu"]),
				"ly_do": o.get("vgb_ly_do_chua_tru_kho") or ""})
	cot = [{"k": "hd", "nhan": "Hoá đơn"}, {"k": "ngay", "nhan": "Ngày", "kieu": "ngay"}, {"k": "gio", "nhan": "Giờ"},
		{"k": "diem", "nhan": "Điểm bán"}, {"k": "tt", "nhan": "Trạng thái kho"}, {"k": "ma", "nhan": "Mã món"},
		{"k": "ten", "nhan": "Tên món"}, {"k": "dvt", "nhan": "Đơn vị"}, {"k": "can", "nhan": "Bán", "kieu": "so"},
		{"k": "da_tru", "nhan": "Đã trừ", "kieu": "so"}, {"k": "ton", "nhan": "Tồn kho hiện tại", "kieu": "so"},
		{"k": "mon", "nhan": "Tình trạng món"}, {"k": "phieu", "nhan": "Phiếu xuất dùng bù"},
		{"k": "ly_do", "nhan": "Lý do"}]
	return "Hoa don chua tru kho", cot, dong


@frappe.whitelist()
def tt_hoa_don(hoa_don):
	"""Khối Kho trên màn chi tiết một hoá đơn."""
	_kiem_xem()
	ds = frappe.get_all("Sales Invoice", filters={"name": hoa_don}, fields=_O_DS)
	if not ds:
		frappe.throw("Không thấy hoá đơn %s." % hoa_don)
	o = _dung(ds)[0]
	o["duoc_tru"] = 1 if duoc(_vai(), QUYEN_TRU) else 0
	return o


@frappe.whitelist()
def dem_chua_tru_kho(diem=None):
	"""Số tờ còn chờ trừ kho, cho huy hiệu trên trang chủ và màn quầy."""
	from vagabond import diem_ban
	_kiem_xem()
	ds = frappe.get_all("Sales Invoice", filters={"docstatus": 1, "vgb_tru_kho_ban": 1, "vgb_chua_tru_kho": 1},
		fields=["vgb_quay"], limit_page_length=0)
	chon = (diem or "").strip().upper()
	if not chon:
		return {"so": len(ds)}
	return {"so": len([r for r in ds if (diem_ban.ma_theo_quay(r.vgb_quay) or "SALES") == chon])}


@frappe.whitelist(methods=["POST"])
def tru_bu_hd(hoa_don):
	"""Nút Trừ bù trên một hoá đơn."""
	_kiem_tru()
	r = tru_bu(hoa_don, nguon=frappe.session.user, tay=True)
	if not r.get("ok"):
		frappe.throw(r.get("loi") or "Chưa trừ bù được.")
	return r


@frappe.whitelist(methods=["POST"])
def tru_bu_diem(diem):
	"""Nút Trừ bù cả điểm: mọi tờ đang chờ của một điểm bán, kể cả tờ gỡ tay."""
	from vagabond import diem_ban
	_kiem_tru()
	d = diem_ban.theo_ma(diem)
	kho = (d or {}).get("kho_tang")
	if not kho:
		frappe.throw("Điểm bán %s chưa khai kho xuất." % (diem or ""))
	kq = {"xong": 0, "mot_phan": 0, "khong_doi": 0, "loi": 0}
	for ten in _hd_cho(kho, tu_dong=False, diem=d["ma"]):
		r = tru_bu(ten, nguon=frappe.session.user, tay=True)
		if not r.get("ok"):
			kq["loi"] += 1
		elif r.get("phieu") and r.get("con_thieu"):
			kq["mot_phan"] += 1
		elif r.get("phieu"):
			kq["xong"] += 1
		else:
			kq["khong_doi"] += 1
	return kq
