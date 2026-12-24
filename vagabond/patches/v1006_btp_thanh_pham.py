# -*- coding: utf-8 -*-
"""v1006: phần còn lại của việc thống nhất mã BTP, thành phẩm (anh Việt duyệt 24/12/2026,
"Duyệt cả 4 điểm").

1. Tắt 18 mã BTP cũ không công thức nào dùng, không tồn, không phiếu (TAT). Lúc chạy vẫn
   kiểm lại: còn công thức đang dùng, còn tồn, có giao dịch kho từ ngày lập bảng, hay người
   dùng đã sửa ô Tắt sau lúc lập bảng thì giữ.
2. Mã cấp (lắp ráp theo size) đã là cái: không làm gì.
3. Bán thành phẩm (BTPN) và đồ uống (NU) có công thức mặc định lấy nguyên liệu ở Kho D1,
   ô Bếp phụ trách còn trống: điền "Quầy D1". Lựa chọn này do bep_phu_trach.dung() thêm.
4. Thành phẩm có theo dõi tồn (ten_btp.la_thanh_pham):
   - Bếp phụ trách trống: lấy bếp của kho nguyên liệu trên lệnh sản xuất từ 01/10/2026
     (nhiều lần nhất), không có thì bếp của các BTP trong công thức mặc định.
   - Kho mặc định đang là Kho tổng 307 hoặc trống: kho đích hay dùng nhất của lệnh sản
     xuất từ 01/10/2026, không có thì kho bán nhiều nhất 30 ngày qua (bỏ 307 và kho Huỷ).
     Không sản xuất, không bán, không mua: bỏ 307, để trống.

Chỉ điền ô còn trống hay còn đúng giá trị cũ (307, trống), nên chạy lại không đổi gì và
không đè lựa chọn người dùng đã sửa. Không sửa chứng từ nào. Hook ten_btp chặn đặt lại
307 cho thành phẩm về sau.

Phép THUẦN (de_xuat_thanh_pham, de_xuat_quay, nhieu_nhat, bep_tu_kho) tách khỏi phần đọc
và ghi site (doc_du_lieu, ap) để ca khung kiểm được không cần Frappe.
"""

from vagabond.ten_btp import KHO_D1, KHO_GOC, QUAY_D1, la_thanh_pham

NGAY_BANG = "2026-12-24"
# Bảng đề xuất đọc site sáng 24/12/2026; không mã nào trong TAT có vết sửa từ 23/12 19:00.
MOC_BANG = "2026-12-23 19:00:00"
NGAY_LSX = "2026-10-01"
SO_NGAY_BAN = 30
CHU_BO = ("Hủy", "Huỷ")

TAT = (
	"BTPB00007", "BTPB00014", "BTPB00024", "BTPB00029", "BTPB00033", "BTPB00036",
	"BTPB00078", "BTPB00079", "BTPB00087", "BTPB00088", "BTPB00089", "BTPB00091",
	"BTPB00111", "BTPB00132", "BTPB00193", "BTPB00194", "BTPB00195", "BTPB00205",
)
TIEN_TO_QUAY = ("BTPN", "NU")


def bep_tu_kho(kho):
	"""THUẦN: kho nguyên liệu trên lệnh sản xuất thuộc bếp nào (giá trị ô Bếp phụ trách)."""
	t = str(kho or "").strip().lower()
	if t.startswith("baker -"):
		return "Bếp Baker"
	if t.startswith("pastry -"):
		return "Bếp Pastry"
	if t.startswith("kho d1"):
		return QUAY_D1
	if t.startswith("kho lab") or t.startswith("lab -"):
		return "Bếp Lab"
	return None


def nhieu_nhat(dem, kho_goc=None):
	"""THUẦN: khoá có số lần lớn nhất; bằng nhau thì theo thứ tự chữ để chạy lại ra cùng kết quả.
	Bỏ khoá rỗng, kho gốc 307 và kho Huỷ."""
	kho_goc = KHO_GOC if kho_goc is None else kho_goc
	ung = [(-int(n or 0), k) for k, n in (dem or {}).items()
		if k and k != kho_goc and not any(c in k for c in CHU_BO) and int(n or 0) > 0]
	return min(ung)[1] if ung else None


def de_xuat_thanh_pham(mon, dich=None, nguon=None, ban=None, bep_con=None, da_mua=False, kho_goc=None):
	"""THUẦN: ô cần điền cho một thành phẩm.

	mon: {"bep": ô Bếp phụ trách, "kho": kho mặc định hiện tại}
	dich: {kho đích: số lệnh} của lệnh sản xuất ra món này từ NGAY_LSX
	nguon: {kho nguyên liệu: số lệnh} trên các lệnh đó
	ban: {kho: số dòng} hoá đơn bán SO_NGAY_BAN ngày qua
	bep_con: [Bếp phụ trách của từng BTP trong công thức mặc định] (sau bước Quầy D1, xem ap)
	da_mua: món từng được nhập mua (khi đó 307 có thể đúng, giữ)
	Trả {"bep": ..., "kho": ..., "ly_do_bep": ..., "ly_do_kho": ...}; "kho": "" là bỏ 307.
	"""
	kho_goc = KHO_GOC if kho_goc is None else kho_goc
	ra = {}
	if not (mon.get("bep") or "").strip():
		dem = {}
		for kho, n in (nguon or {}).items():
			b = bep_tu_kho(kho)
			if b:
				dem[b] = dem.get(b, 0) + int(n or 0)
		b = nhieu_nhat(dem, kho_goc)
		if b:
			ra.update(bep=b, ly_do_bep="lsx")
		else:
			dem = {}
			for x in bep_con or []:
				if (x or "").strip():
					dem[x] = dem.get(x, 0) + 1
			b = nhieu_nhat(dem, kho_goc)
			if b:
				ra.update(bep=b, ly_do_bep="bom")
	kho = mon.get("kho") or ""
	if not kho or kho == kho_goc:
		k = nhieu_nhat(dich, kho_goc)
		if k:
			ra.update(kho=k, ly_do_kho="lsx")
		else:
			k = nhieu_nhat(ban, kho_goc)
			if k:
				ra.update(kho=k, ly_do_kho="ban")
			elif kho == kho_goc and not da_mua:
				ra.update(kho="", ly_do_kho="bo307")
	return ra


def bep_cac_con(cac_con, bep_moi=None):
	"""THUẦN: bếp của từng BTP trong công thức, lấy bếp vừa điền ở bước Quầy D1 khi có
	(Codex #981: dữ liệu đọc trước bước đó còn bếp cũ). cac_con: [(mã BTP, bếp lúc đọc)]."""
	bep_moi = bep_moi or {}
	return [bep_moi.get(con) or bep for con, bep in (cac_con or [])]


def de_xuat_quay(ma, bep, kho_nguon_bom):
	"""THUẦN: BTPN, đồ uống pha tại quầy (công thức mặc định lấy nguyên liệu ở Kho D1) mà ô
	Bếp phụ trách còn trống thì là Quầy D1. Khác đi trả None."""
	if not str(ma or "").upper().startswith(TIEN_TO_QUAY):
		return None
	if (bep or "").strip() or kho_nguon_bom != KHO_D1:
		return None
	return QUAY_D1


# ------------------------------------------------------------ phần chạm Frappe


def _loc(cot, chi_ma):
	if chi_ma is None:
		return "", {}
	return " and %s in %%(chi)s" % cot, {"chi": tuple(chi_ma) or ("",)}


def _dem(rows):
	ra = {}
	for ma, kho, n in rows:
		ra.setdefault(ma, {})[kho] = int(n or 0)
	return ra


def doc_du_lieu(chi_ma=None):
	"""Đọc site một lượt. chi_ma (ca bench): chỉ đọc các mã của ca."""
	import frappe

	co_bep = frappe.get_meta("Item").has_field("custom_bep_phu_trach")
	o_bep = "ifnull(i.custom_bep_phu_trach, '')" if co_bep else "''"
	w, p = _loc("i.name", chi_ma)
	mon = frappe.db.sql("""select i.name, {bep} bep,
		(select d.default_warehouse from `tabItem Default` d where d.parent=i.name and d.parenttype='Item'
			order by d.idx limit 1) kho
		from `tabItem` i where i.disabled=0 and i.is_stock_item=1 and i.name like 'BA%%'{w}""".format(bep=o_bep, w=w),
		p, as_dict=True)
	mon = [m for m in mon if la_thanh_pham(m.name)]
	w, p = _loc("f.item_code", chi_ma)
	p["tu"] = NGAY_LSX
	dich = _dem(frappe.db.sql("""select f.item_code, f.t_warehouse, count(distinct s.name)
		from `tabStock Entry Detail` f join `tabStock Entry` s on s.name=f.parent
		where s.docstatus=1 and s.purpose='Manufacture' and s.posting_date>=%(tu)s and f.is_finished_item=1{w}
		group by f.item_code, f.t_warehouse""".format(w=w), p))
	nguon = _dem(frappe.db.sql("""select f.item_code, d.s_warehouse, count(distinct s.name)
		from `tabStock Entry Detail` f join `tabStock Entry` s on s.name=f.parent
		join `tabStock Entry Detail` d on d.parent=s.name and ifnull(d.s_warehouse, '')!=''
		where s.docstatus=1 and s.purpose='Manufacture' and s.posting_date>=%(tu)s and f.is_finished_item=1{w}
		group by f.item_code, d.s_warehouse""".format(w=w), p))
	w, p = _loc("d.item_code", chi_ma)
	p["so_ngay"] = SO_NGAY_BAN
	ban = _dem(frappe.db.sql("""select d.item_code, d.warehouse, count(*)
		from `tabSales Invoice Item` d join `tabSales Invoice` s on s.name=d.parent
		where s.docstatus=1 and s.posting_date>=date_sub(curdate(), interval %(so_ngay)s day){w}
		group by d.item_code, d.warehouse""".format(w=w), p))
	da_mua = set()
	for bang in ("Purchase Receipt Item", "Purchase Invoice Item"):
		da_mua.update(r[0] for r in frappe.db.sql(
			"select distinct d.item_code from `tab%s` d where d.docstatus=1%s" % (bang, w), p))
	bep_con = {}
	if co_bep:
		w, p = _loc("b.item", chi_ma)
		for cha, con, bep in frappe.db.sql("""select b.item, bi.item_code, ifnull(c.custom_bep_phu_trach, '')
				from `tabBOM` b join `tabBOM Item` bi on bi.parent=b.name join `tabItem` c on c.name=bi.item_code
				where b.is_default=1 and b.is_active=1 and b.docstatus=1 and bi.item_code like 'BTP%%'{w}""".format(w=w), p):
			bep_con.setdefault(cha, []).append((con, bep))
	quay = []
	if co_bep:
		w, p = _loc("i.name", chi_ma)
		quay = frappe.db.sql("""select i.name, ifnull(i.custom_bep_phu_trach, '') bep,
			(select b.default_source_warehouse from `tabBOM` b where b.item=i.name and b.is_default=1
				and b.is_active=1 and b.docstatus=1 order by b.modified desc limit 1) kho_nguon
			from `tabItem` i where i.disabled=0 and (i.name like 'BTPN%%' or i.name like 'NU%%')
			and ifnull(i.custom_bep_phu_trach, '')=''{w}""".format(w=w), p, as_dict=True)
	return {"co_bep": co_bep, "mon": mon, "dich": dich, "nguon": nguon, "ban": ban,
		"da_mua": da_mua, "bep_con": bep_con, "quay": quay}


def _con_dung(ma):
	import frappe
	if frappe.db.sql("""select 1 from `tabBOM Item` bi join `tabBOM` b on b.name=bi.parent
		where bi.item_code=%s and b.is_active=1 and b.docstatus=1 limit 1""", (ma,)):
		return True
	if frappe.db.sql("select 1 from `tabBin` where item_code=%s and actual_qty!=0 limit 1", (ma,)):
		return True
	return bool(frappe.db.sql("""select 1 from `tabStock Ledger Entry` where item_code=%s
		and is_cancelled=0 and posting_date>=%s limit 1""", (ma, NGAY_BANG)))


def _nguoi_da_sua(ma, truong, moc):
	import frappe
	return bool(frappe.db.sql("""select 1 from `tabVersion` where ref_doctype='Item' and docname=%s
		and creation>=%s and data like %s limit 1""", (ma, moc, '%%"%s"%%' % truong)))


def ap(du, tat=TAT, chi_ma=None, moc=MOC_BANG, kho_goc=None):
	"""Ghi những ô đề xuất. du: kết quả doc_du_lieu. Trả số đếm từng việc."""
	import frappe

	kho_goc = KHO_GOC if kho_goc is None else kho_goc
	dem = {"tat": 0, "giu": 0, "quay": 0, "bep": 0, "kho": 0, "bo307": 0}
	for ma in tat:
		if chi_ma is not None and ma not in chi_ma:
			continue
		if frappe.db.get_value("Item", ma, "disabled") != 0:
			continue
		if _con_dung(ma) or _nguoi_da_sua(ma, "disabled", moc):
			dem["giu"] += 1
			continue
		frappe.db.set_value("Item", ma, "disabled", 1, update_modified=False)
		dem["tat"] += 1
	bep_moi = {}
	for q in du.get("quay") or []:
		bep = de_xuat_quay(q["name"], q.get("bep"), q.get("kho_nguon"))
		if bep and not (frappe.db.get_value("Item", q["name"], "custom_bep_phu_trach") or "").strip():
			frappe.db.set_value("Item", q["name"], "custom_bep_phu_trach", bep, update_modified=False)
			bep_moi[q["name"]] = bep
			dem["quay"] += 1
	for m in du.get("mon") or []:
		ma = m["name"]
		dx = de_xuat_thanh_pham(m, (du.get("dich") or {}).get(ma), (du.get("nguon") or {}).get(ma),
			(du.get("ban") or {}).get(ma), bep_cac_con((du.get("bep_con") or {}).get(ma), bep_moi),
			ma in (du.get("da_mua") or ()),
			kho_goc)
		if du.get("co_bep") and dx.get("bep") \
				and not (frappe.db.get_value("Item", ma, "custom_bep_phu_trach") or "").strip():
			frappe.db.set_value("Item", ma, "custom_bep_phu_trach", dx["bep"], update_modified=False)
			dem["bep"] += 1
		if "kho" not in dx or (dx["kho"] and not frappe.db.exists("Warehouse", dx["kho"])):
			continue
		cu = m.get("kho") or ""
		dong = frappe.get_all("Item Default", filters={"parent": ma, "parenttype": "Item"},
			fields=["name", "default_warehouse", "idx"], order_by="idx asc")
		if not dong and not cu and dx["kho"]:
			# Codex #981: thành phẩm chưa có dòng mặc định nào thì thêm dòng cho công ty của kho.
			frappe.get_doc({"doctype": "Item Default", "parent": ma, "parenttype": "Item",
				"parentfield": "item_defaults", "idx": 1, "default_warehouse": dx["kho"],
				"company": frappe.db.get_value("Warehouse", dx["kho"], "company")}).db_insert()
			dem["kho"] += 1
			continue
		for r in dong:
			if (r.default_warehouse or "") != cu:
				continue
			frappe.db.set_value("Item Default", r.name, "default_warehouse", dx["kho"] or None,
				update_modified=False)
			dem["kho" if dx["kho"] else "bo307"] += 1
			break
	return dem


def execute():
	import frappe

	from vagabond import bep_phu_trach

	# Lựa chọn Quầy D1 phải có trước khi ghi (after_migrate chạy sau bản vá).
	bep_phu_trach.dung()
	dem = ap(doc_du_lieu())
	frappe.clear_cache(doctype="Item")
	print("v1006_btp_thanh_pham: %s" % dem)
