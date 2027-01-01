# -*- coding: utf-8 -*-
"""v964 Mọi đơn thành đơn đặt trước ERP (anh Việt 22/12/2026).

*"đổi hết một cái công tắc đổi hết toàn bộ đơn hàng từ Pancake là thành một đơn hàng
đặt trước của ERP", "liên kết với yêu cầu sản xuất"*.

Mọi nơi lên đơn của tiệm (trang đặt bánh, Chat tư vấn khách, form khách điền, đơn tặng,
Sales gõ tay trên Pancake) đều gặp nhau ở Pancake, và Hệ thống đã kéo Pancake về mỗi 5
phút (van_don). Nên công tắc đặt đúng ở chỗ kéo đó, thay vì vá từng nơi lên đơn: mỗi đơn
Pancake có đúng MỘT phiếu đặt (Sales Order), khoá theo vgb_pc_id.

  Đơn Mới                   phiếu nháp, sửa tại chỗ
  Đơn đã xác nhận           phiếu ghi sổ
  Đổi món, giá, ngày, khách huỷ phiếu cũ, lập phiếu thay thế (amended_from), mang dấu YCSX sang
  Đơn huỷ                   huỷ phiếu
  Đã giao                   đóng phiếu

Phiếu đặt KHÔNG sinh bút toán, không trừ kho. Vận đơn, Kiểm bánh, hoá đơn vẫn chạy theo
đường cũ; Kiểm bánh đã đếm đơn Pancake trực tiếp nên phiếu ở đây bị loại khỏi phép đếm
giữ chỗ (dat_banh), không trừ hai lần. Lỗi của một đơn ghi ở Vận đơn (loi_don_erp), hiện
trên Quản lý đơn hàng đặt trước, không chặn đơn khác và không chặn Vận đơn.

Dấu YCSX nằm trên từng dòng món của phiếu đặt: phiếu nào, số lượng và ngày lúc lên.
"""

import time

import frappe
from frappe.utils import cint, flt, getdate, nowdate

from vagabond import don_ve_erp_thuan as t

SO = "Sales Order"
MR = "Material Request"
CD = "Vagabond Cai Dat Hop Thu"
# Một lượt làm tối đa chừng này giây (đang giữ khoá kéo Pancake); còn lại lượt sau.
TRAN_GIAY = 40

_RO = {"read_only": 1, "no_copy": 1}
TRUONG_MOI = {
	SO: [
		dict(_RO, fieldname="vgb_pc_id", label="Mã đơn Pancake (máy)", fieldtype="Data", insert_after="vgb_cht_loi_chuc",
			search_index=1, hidden=1),
		dict(_RO, fieldname="vgb_pc_ma", label="Mã đơn Pancake", fieldtype="Data", insert_after="vgb_pc_id",
			in_standard_filter=1),
		dict(_RO, fieldname="vgb_pc_nguon", label="Nguồn đơn", fieldtype="Data", insert_after="vgb_pc_ma",
			in_standard_filter=1),
		dict(_RO, fieldname="vgb_pc_gio", label="Giờ nhận", fieldtype="Data", insert_after="vgb_pc_nguon"),
		dict(_RO, fieldname="vgb_pc_doi", label="Bớt món sau khi lên YCSX", fieldtype="Check", insert_after="vgb_pc_gio"),
		dict(_RO, fieldname="vgb_pc_ky", label="Dấu nội dung đơn", fieldtype="Data", insert_after="vgb_pc_doi", hidden=1),
	],
	"Sales Order Item": [
		dict(_RO, fieldname="vgb_ycsx", label="Đã lên YCSX", fieldtype="Data", insert_after="delivery_date",
			allow_on_submit=1, search_index=1),
		# Data chứ không Link: Link làm ERPNext chặn huỷ phiếu yêu cầu khi còn đơn trỏ tới.
		dict(_RO, fieldname="vgb_ycsx_sl", label="Số lượng lúc lên YCSX", fieldtype="Float", insert_after="vgb_ycsx",
			allow_on_submit=1),
		dict(_RO, fieldname="vgb_ycsx_ngay", label="Ngày nhận lúc lên YCSX", fieldtype="Date", insert_after="vgb_ycsx_sl",
			allow_on_submit=1),
		dict(_RO, fieldname="vgb_ycsx_phan", label="Phần của từng YCSX (máy)", fieldtype="Small Text", ignore_xss_filter=1, insert_after="vgb_ycsx_ngay",
			allow_on_submit=1, hidden=1),
	],
	MR: [
		dict(_RO, fieldname="vgb_don_dat", label="Đơn đặt trước của phiếu", fieldtype="Long Text", ignore_xss_filter=1, insert_after="schedule_date",
			hidden=1, description="Máy ghi khi lập phiếu từ Gợi ý từ hệ thống: đơn nào, món nào."),
	],
}


class LoiDuLieu(Exception):
	"""Đơn thiếu dữ liệu, Sales phải sửa trên Pancake. Câu lỗi hiện nguyên trên màn."""


def bat():
	"""Công tắc "Mọi đơn thành đơn đặt trước ERP". Chưa từng lưu là tắt. v965: bỏ Pancake thì luôn bật."""
	from vagabond import cua_don

	if cua_don.bat():
		return 1
	v = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='don_ve_erp'", (CD,))
	return 1 if v and cint(v[0][0]) else 0


# ---------------------------------------------------------------- đơn -> phiếu đặt

def dong_bo(ds):
	"""Đơn Pancake vừa kéo về -> phiếu đặt. Gọi SAU khi Vận đơn đã lưu, còn trong khoá kéo Pancake.
	Mỗi đơn một giao dịch riêng."""
	if not bat():
		# Đơn đã nằm ở sổ đơn ERP thì phiếu đặt vẫn phải đi theo dù công tắc vừa tắt lại.
		ds = [o for o in ds or [] if o.get("so_don_erp")]
	if not ds:
		return {}
	han = time.monotonic() + TRAN_GIAY
	cu = phieu_theo_don([str(o.get("id") or "") for o in ds or []])
	ra = {"ghi": 0, "loi": 0, "con": 0}
	for i, o in enumerate(ds or []):
		pid = str(o.get("id") or "")
		if not pid:
			continue
		if time.monotonic() > han:
			ra["con"] = len(ds) - i
			break
		loi = ""
		try:
			if mot_don(o, cu.get(pid)):
				ra["ghi"] += 1
		except LoiDuLieu as e:
			frappe.db.rollback()
			loi = str(e)
		except Exception as e:
			frappe.db.rollback()
			loi = _cau_loi(e)
			frappe.log_error(title="Đơn đặt trước ERP: đơn %s" % (o.get("display_id") or pid), message=frappe.get_traceback())
		_ghi_loi(pid, loi)
		ra["loi"] += 1 if loi else 0
		frappe.db.commit()
	return ra


def _cau_loi(e):
	"""Lỗi lõi ERPNext thành câu ngắn cho Sales; lỗi do frappe.throw thì giữ câu gốc."""
	from frappe.utils import strip_html

	if isinstance(e, frappe.ValidationError) and str(e).strip():
		return ("ERP chưa nhận đơn: " + strip_html(str(e)).strip())[:300]
	return "ERP chưa lập được đơn đặt trước. Báo quản trị hệ thống."


def _ghi_loi(pid, chu):
	ten = frappe.db.get_value("Van Don", {"pancake_id": pid}, ["name", "loi_don_erp"], as_dict=True)
	if ten and (ten.loi_don_erp or "") != (chu or ""):
		frappe.db.set_value("Van Don", ten.name, "loi_don_erp", chu or None, update_modified=False)


def phieu_theo_don(pids):
	"""{mã đơn Pancake: phiếu đặt còn sống}."""
	pids = [p for p in pids if p]
	if not pids:
		return {}
	return {r.vgb_pc_id: r for r in frappe.get_all(SO, filters={"vgb_pc_id": ["in", pids], "docstatus": ["<", 2]},
		fields=["name", "vgb_pc_id", "vgb_pc_ky", "vgb_pc_gio", "vgb_pc_ma", "docstatus", "status"],
		order_by="creation asc", limit_page_length=0)}


def mot_don(o, cu=None):
	"""Đưa MỘT đơn Pancake về đúng phiếu đặt. Trả tên phiếu khi có ghi, None khi không phải làm gì."""
	from vagabond.van_don import BO_QUA_TT

	tt = cint(o.get("status"))
	viec = t.viec_can_lam(tt, bool(cu), tt in BO_QUA_TT)
	if viec == "bo_qua":
		return None
	if viec == "huy":
		return _huy(cu.name)
	if viec == "dong":
		return _dong(cu)
	return _ghi(o, cu, tt)


def _doc(ten):
	d = frappe.get_doc(SO, ten, for_update=True)
	d.flags.ignore_permissions = True
	return d


def _huy(ten):
	from vagabond.thu_tien import nang_quyen_lap_phieu

	with nang_quyen_lap_phieu():
		d = _doc(ten)
		if d.docstatus == 0:
			# Giữ dấu vết đơn từng có và dấu YCSX: ghi sổ rồi huỷ, không xoá phiếu nháp.
			d.submit()
		if d.status == "Closed":
			d.update_status("Draft")
			d.reload()
			d.flags.ignore_permissions = True
		d.cancel()
	return ten


def _dong(cu):
	from vagabond.thu_tien import nang_quyen_lap_phieu

	if cu.status in ("Closed", "Completed"):
		return None
	with nang_quyen_lap_phieu():
		d = _doc(cu.name)
		if d.docstatus == 0:
			d.submit()
		d.update_status("Closed")
	return cu.name


def _noi_dung(o):
	from vagabond import ban_hang, van_don

	rows, thieu = ban_hang._dong_hang(o)
	if thieu:
		raise LoiDuLieu("Món chưa có mã trong ERP: %s. Sửa mã sản phẩm trên Pancake hoặc nhờ tạo mã." % ", ".join(thieu)[:200])
	if not rows:
		raise LoiDuLieu("Đơn chưa có món nào.")
	ngay = van_don._ngay_tu_iso(o.get("estimate_delivery_date"))
	if not ngay:
		raise LoiDuLieu("Đơn chưa có ngày giao.")
	kh = van_don._tu_pancake(o)
	return {"rows": rows, "giam": flt(o.get("total_discount") or o.get("discount") or 0), "ngay": str(ngay)[:10],
		"ten": kh["khach"] or kh["nguoi_nhan"], "sdt": kh["sdt"] or kh["sdt_nhan"],
		"gio": str(kh["tag_gio"] or "")[:40]}


def _nguon(o, pid):
	"""Đơn vào từ đâu: bản ghi của Hệ thống trước, rồi nguồn ghi trên Pancake."""
	if frappe.db.exists("Vagabond Don Hop Thu", {"don_pancake": pid}):
		return "Chat tư vấn khách"
	if frappe.db.exists("Vagabond Don Web", {"pancake_id": pid}):
		return "Web đặt bánh"
	return str(o.get("order_sources_name") or o.get("account_name") or "Pancake")[:140]


def _ghi(o, cu, tt):
	from vagabond import ban_hang, nhap_khach, tich_diem_ban
	from vagabond.don_chat_erp import _kho_mac_dinh
	from vagabond.hoa_don_thue_vnd import nap_mau_thue
	from vagabond.thu_tien import nang_quyen_lap_phieu

	pid, ma = str(o.get("id")), str(o.get("display_id") or o.get("id"))
	n = _noi_dung(o)
	ky = t.chu_ky(n["rows"], n["giam"], n["ngay"], n["sdt"] or n["ten"])
	can_ghi_so = tt != t.TT_MOI
	if cu and cu.vgb_pc_ky == ky:
		return _giu_nguyen(cu, n, can_ghi_so)
	cty = ban_hang._cong_ty()
	with nang_quyen_lap_phieu():
		goc = _doc(cu.name) if cu else None
		thay = goc is not None and goc.docstatus == 1
		so = goc if goc is not None and not thay else frappe.new_doc(SO)
		dau_cu = [r.as_dict() for r in goc.items] if goc is not None else []
		mat_mon = cint(goc.vgb_pc_doi) if goc is not None else 0
		if thay:
			if goc.status == "Closed":
				goc.update_status("Draft")
				goc.reload()
				goc.flags.ignore_permissions = True
			goc.cancel()
			so.amended_from = goc.name
		dong = []
		for x in n["rows"]:
			kho = _kho_mac_dinh(x["item_code"], cty)
			dong.append(dict(x, delivery_date=n["ngay"], **({"warehouse": kho} if kho else {})))
		if t.mang_dau(dau_cu, dong):
			mat_mon = 1
		# Sales sửa số điện thoại thì đơn sang khách khác: phiếu nháp phải bỏ người liên hệ, địa chỉ của khách cũ,
		# không thì ERPNext từ chối lưu và phiếu đặt đứng ở nội dung cũ mãi.
		tich_diem_ban.doi_khach_tren_don(so, nhap_khach.khach_cho_don(n["sdt"], n["ten"], "Pancake") or ban_hang._khach_le())
		so.update({"company": cty, "order_type": "Sales", "currency": "VND", "conversion_rate": 1, "ignore_pricing_rule": 1,
			"transaction_date": str(min(getdate(nowdate()), getdate(n["ngay"]))), "delivery_date": n["ngay"],
			"vgb_pc_id": pid, "vgb_pc_ma": ma, "vgb_pc_nguon": _nguon(o, pid), "vgb_pc_gio": n["gio"], "vgb_pc_ky": ky,
			"vgb_pc_doi": mat_mon, "apply_discount_on": "Grand Total", "discount_amount": n["giam"]})
		# Phiếu nháp lập hôm trước còn lịch thanh toán theo ngày cũ, ERPNext từ chối khi ngày lập đổi: để ERPNext lập lại.
		so.set("payment_schedule", [])
		so.set("items", [])
		for x in dong:
			so.append("items", x)
		so.flags.ignore_permissions = True
		if so.is_new():
			# Giá Pancake đã gồm VAT: cùng mẫu thuế "đã gồm trong giá" với hoá đơn bán.
			nap_mau_thue(so)
			so.insert(ignore_permissions=True)
		else:
			so.save(ignore_permissions=True)
		if can_ghi_so:
			so.submit()
	return so.name


def _giu_nguyen(cu, n, can_ghi_so):
	"""Nội dung không đổi: chỉ cập nhật giờ, ghi sổ khi Pancake vừa xác nhận, mở lại phiếu đã đóng."""
	from vagabond.thu_tien import nang_quyen_lap_phieu

	lam = None
	if (cu.vgb_pc_gio or "") != n["gio"]:
		frappe.db.set_value(SO, cu.name, "vgb_pc_gio", n["gio"], update_modified=False)
		lam = cu.name
	if (cu.docstatus == 0 and can_ghi_so) or cu.status == "Closed":
		with nang_quyen_lap_phieu():
			d = _doc(cu.name)
			if d.docstatus == 0:
				d.submit()
			else:
				d.update_status("Draft")
		lam = cu.name
	return lam


# ---------------------------------------------------------------- nối Yêu cầu sản xuất

def mon_bep_lam(ds_ma):
	"""Mã món bếp phải làm: có công thức, hoặc thuộc nhóm bánh của Kiểm bánh. Phí giao, nến, túi thì không."""
	from vagabond.kiem_banh import TIEN_TO_THEM_TAY

	ds_ma = sorted({m for m in ds_ma if m})
	if not ds_ma:
		return {}
	return {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", ds_ma], "is_stock_item": 1},
		fields=["name", "item_name", "image", "default_bom"], limit_page_length=0, ignore_permissions=True)
		if i.default_bom or str(i.name).startswith(TIEN_TO_THEM_TAY)}


def gc_cua(mon, ghi, khac=""):
	"""Ghi chú của một đơn đã tách phần (ghi_chu_don.ghep), dùng cho bảng xem đơn và bảng Kiểm hộp. mon: [{ma, ten, sl}], không bị đổi."""
	from vagabond import ghi_chu_don
	from vagabond.so_don_thuan import la_do_kem

	mon = [{k: m.get(k) for k in ("ma", "ten", "sl")} for m in mon or []]
	bep = mon_bep_lam([m["ma"] for m in mon])
	for m in mon:
		if la_do_kem(m["ma"], bep):
			m["kem"] = 1
	return ghi_chu_don.ghep(mon, ghi, khac)


def _dong_can(ngay, ma=None):
	"""Dòng món của đơn đặt trước (Pancake và chat ERP) nhận ngày này, còn hiệu lực, theo giờ nhận."""
	them, gt = "", [str(ngay)]
	if ma:
		them, gt = " and i.item_code in %s", gt + [tuple(ma)]
	return frappe.db.sql("""select i.name, i.parent, i.item_code, i.qty, i.delivery_date, i.vgb_ycsx, i.vgb_ycsx_sl, i.vgb_ycsx_ngay, i.vgb_ycsx_phan
		from `tabSales Order Item` i join `tabSales Order` s on s.name = i.parent
		where s.docstatus < 2 and s.status not in ('Closed', 'Completed', 'Cancelled') and i.delivery_date = %s
		and (ifnull(s.vgb_pc_id, '') != '' or ifnull(s.vgb_cht_ma, '') != '')""" + them +
		" order by coalesce(nullif(s.vgb_pc_gio, ''), s.vgb_cht_khung), s.creation, i.idx", tuple(gt), as_dict=True)


def goi_y_cho(ngay, bo_ma):
	"""Nguồn "Đơn đặt trước" của Gợi ý từ hệ thống. Trả (dòng gợi ý, {mã món: [phiếu đặt]}, {mã món: tổng cần}).
	bo_ma: mã đã có số ở bảng Kiểm bánh (bảng đó đã trừ tồn), không cộng thêm."""
	if not bat():
		return [], {}, {}
	rows = _dong_can(ngay)
	bep = mon_bep_lam([r.item_code for r in rows])
	rows = [r for r in rows if r.item_code in bep]
	don, tong = {}, {}
	for r in rows:
		tong[r.item_code] = tong.get(r.item_code, 0) + t.can_them(r)
		if t.can_them(r) > 0 and r.parent not in don.setdefault(r.item_code, []):
			don[r.item_code].append(r.parent)
	ds = t.gop_goi_y(rows, bo_ma, {k: v.item_name for k, v in bep.items()})
	for d in ds:
		d["hinh"] = bep[d["ma_hang"]].image or ""
	return ds, don, tong


def _phieu_hien_tai(ten):
	"""Phiếu đặt đang sống của một tên phiếu: đơn đổi giữa lúc lập YCSX thì theo phiếu thay thế."""
	for _ in range(20):
		if not ten or cint(frappe.db.get_value(SO, ten, "docstatus")) != 2:
			return ten
		ten = frappe.db.get_value(SO, {"amended_from": ten}, "name")
	return None


O_DAU = ["name", "item_code", "qty", "delivery_date", "vgb_ycsx", "vgb_ycsx_sl", "vgb_ycsx_ngay", "vgb_ycsx_phan"]


def _sua_dau(ten, ham):
	"""Đọc lại dòng SAU khi khoá rồi mới tính: hai phiếu YCSX ghi cùng lúc thì không phiếu nào mất phần."""
	r = frappe.db.get_value("Sales Order Item", ten, O_DAU, as_dict=True, for_update=True)
	if r:
		frappe.db.set_value("Sales Order Item", ten, ham(r), update_modified=False)


def _dong_cua_phieu(mr):
	"""Mọi dòng món mang phần của phiếu YCSX này, kể cả khi phiếu khác làm thêm cho cùng dòng. phan: số của phiếu này."""
	ds = frappe.db.sql("""select i.name, i.item_code, i.qty, i.delivery_date, i.vgb_ycsx, i.vgb_ycsx_sl, i.vgb_ycsx_ngay, i.vgb_ycsx_phan, s.docstatus
		from `tabSales Order Item` i join `tabSales Order` s on s.name = i.parent
		where i.vgb_ycsx is not null and instr(i.vgb_ycsx_phan, %s) > 0 order by i.creation, i.idx""", ('"%s"' % mr,), as_dict=True)
	for r in ds:
		r["phan"] = t.doc_phan(r)[0].get(mr, 0)
	return ds


def _danh_dau(r, mr):
	_sua_dau(r.name, lambda x: t.them_phieu(x, mr, t.can_them(r)))


def _bo_dau(mr, dong=None):
	for r in _dong_cua_phieu(mr) if dong is None else dong:
		_sua_dau(r.name, lambda x: t.bot_phieu(x, mr))


def khi_ycsx(doc, method=None):
	"""Hook Material Request (tạo, gửi, huỷ, xoá): đánh dấu hay bỏ dấu trên đơn đặt trước.
	Nuốt lỗi: dấu nối sai thì sửa được, chặn bếp nhận phiếu thì không."""
	if doc.material_request_type != "Manufacture":
		return
	frappe.db.savepoint("vgb_ycsx_don")
	try:
		if method in ("on_cancel", "on_trash"):
			return _bo_dau(doc.name)
		if not bat():
			return
		sl = {}
		for d in doc.items:
			sl[d.item_code] = sl.get(d.item_code, 0) + flt(d.qty)
		_noi(doc, sl)
	except Exception:
		frappe.db.rollback(save_point="vgb_ycsx_don")
		frappe.log_error(title="Đơn đặt trước ERP: nối YCSX", message=frappe.get_traceback())


def _noi(doc, sl):
	"""Chia số bánh THẬT của phiếu cho các đơn, lúc lập và chia lại lúc gửi (bản nháp có thể đã đổi món, số,
	ngày). Món có trong danh sách đơn của gợi ý thì chỉ chia cho các đơn đó."""
	dang = [r for r in _dong_cua_phieu(doc.name) if r.docstatus < 2]
	lech = [r for r in dang if r.item_code not in sl or str(r.vgb_ycsx_ngay) != str(doc.schedule_date)]
	_bo_dau(doc.name, lech)
	dang = [r for r in dang if r not in lech]
	rows = _dong_can(doc.schedule_date, list(sl)) if sl else []
	chon, bu = {}, t.doc_bu(doc.get("vgb_don_dat"))
	for k, v in t.doc_danh_sach(doc.get("vgb_don_dat")).items():
		for ma in v:
			chon.setdefault(ma, set()).add(_phieu_hien_tai(k))
	for ma, so_luong in sl.items():
		bo, them = t.chia_lai([r for r in dang if r.item_code == ma],
			[r for r in rows if r.item_code == ma and (ma not in chon or r.parent in chon[ma])], so_luong + (bu.get(ma, 0) if ma in chon else 0))
		_bo_dau(doc.name, bo)
		for r in them:
			_danh_dau(r, doc.name)


# ---------------------------------------------------------------- màn Quản lý đơn hàng đặt trước

def gan_vao_dong(rows):
	"""Ghép số phiếu đặt ERP, tình trạng YCSX, lỗi vào các dòng của Quản lý đơn hàng đặt trước.
	Dòng có pancake_id nối theo mã Pancake; đơn chat lên thẳng ERP đã có sẵn r["so"]."""
	dang_bat = bat()
	pids = sorted({str(r["pancake_id"]) for r in rows if r.get("pancake_id")})
	so_ds = sorted({r["so"] for r in rows if r.get("so")})
	if not (pids or so_ds):
		return dang_bat
	truong = ["name", "vgb_pc_id", "vgb_pc_doi", "docstatus", "grand_total"]
	phieu = {}
	if pids:
		for s in frappe.get_all(SO, filters={"vgb_pc_id": ["in", pids]}, fields=truong, order_by="creation asc", limit_page_length=0):
			cu = phieu.get(s.vgb_pc_id)
			if not cu or s.docstatus < 2 or cu.docstatus == 2:
				phieu[s.vgb_pc_id] = s
	theo_ten = {s.name: s for s in (frappe.get_all(SO, filters={"name": ["in", so_ds]}, fields=truong, limit_page_length=0) if so_ds else [])}
	ten = sorted({s.name for s in list(phieu.values()) + list(theo_ten.values())})
	mon = frappe.get_all("Sales Order Item", filters={"parent": ["in", ten]}, fields=["parent", "item_code", "qty", "delivery_date",
		"vgb_ycsx", "vgb_ycsx_sl", "vgb_ycsx_ngay", "vgb_ycsx_phan"], limit_page_length=0) if ten else []
	bep = mon_bep_lam([m.item_code for m in mon])
	theo = {}
	for m in mon:
		if m.item_code in bep:
			theo.setdefault(m.parent, []).append(m)
	loi = {}
	if dang_bat and pids:
		loi = {str(v.pancake_id): v.loi_don_erp for v in frappe.get_all("Van Don", filters={"pancake_id": ["in", pids],
			"loi_don_erp": ["is", "set"]}, fields=["pancake_id", "loi_don_erp"], limit_page_length=0)}
	for r in rows:
		pid = str(r.get("pancake_id") or "")
		s = theo_ten.get(r.get("so")) or phieu.get(pid)
		r["erp_loi"] = loi.get(pid, "") if r.get("tt") != "da_huy" else ""
		if not s:
			continue
		ds = theo.get(s.name) or []
		k = t.tinh_trang_ycsx(ds, cint(s.vgb_pc_doi), s.docstatus == 2)
		r.update({"so": s.name, "ycsx": k, "ycsx_ten": t.YC_NHAN.get(k, ""),
			"ycsx_phieu": sorted({p for m in ds for p in t.cac_phieu(m)})})
		# Tiền của đơn gốc là lúc khách gửi; phiếu đặt theo lần đổi món, giảm giá mới nhất.
		if r.get("tien") is not None and s.docstatus < 2:
			r["tien"] = flt(s.grand_total)
	return dang_bat


@frappe.whitelist(methods=["POST"])
def da_bao_bep(so=None):
	"""Nút Đã báo bếp: đơn đổi (hay huỷ) sau khi lên YCSX, Sales đã báo bếp thay đổi. Chốt dấu
	theo số và ngày hiện tại của đơn, ghi lại ai bấm."""
	from vagabond import so_don

	so_don._kiem_quyen()
	d = frappe.db.get_value(SO, so, ["name", "docstatus", "vgb_pc_id", "vgb_cht_ma"], as_dict=True, for_update=True) if so else None
	if not d or not (d.vgb_pc_id or d.vgb_cht_ma):
		frappe.throw("Không thấy đơn đặt trước này.")
	if d.docstatus == 2:
		frappe.db.sql("update `tabSales Order Item` set vgb_ycsx = null, vgb_ycsx_sl = 0, vgb_ycsx_ngay = null, vgb_ycsx_phan = null where parent = %s", (d.name,))
	else:
		for ten in frappe.get_all("Sales Order Item", filters={"parent": d.name, "vgb_ycsx": ["is", "set"]}, pluck="name", limit_page_length=0):
			_sua_dau(ten, t.chot_bao_bep)
	frappe.db.set_value(SO, d.name, "vgb_pc_doi", 0, update_modified=False)
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": SO, "reference_name": d.name,
		"content": "Đã báo bếp thay đổi của đơn sau khi lên YCSX."}).insert(ignore_permissions=True)
	return {"ok": 1}

