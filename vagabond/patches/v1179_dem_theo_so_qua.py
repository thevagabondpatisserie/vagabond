"""v1179 (anh Việt 29/12/2026): "gia hạn quà thành 150 hộp đầu tiên không cần tính ngày", "tính theo hộp".

Hai việc. (1) Lượt quà ghi trước bản này chưa có ô Số món quà: đếm lại từ dòng quà trong đơn, bill quầy từ món trên hoá đơn, không có thì một phần. (2) Chương
trình khăn hộp Tết, anh chọn mỗi hộp một khăn: giới hạn 150 lượt đổi thành 150 món quà, rồi xét lại các đơn đang giữ lượt theo
thứ tự đặt để đủ khăn theo số hộp. Tiền khách trả không đổi, đơn nào đổi tiền thì lùi lại và ghi Error Log. Không chạm hoá đơn,
sổ cái, kho; đơn đã ghi sổ hoá đơn hay xe đang giao giữ nguyên. Đơn cũ bên Pancake do lượt đồng bộ mùa đếm. Chạy lại không đổi."""
import json

import frappe
from frappe.utils import cint, flt

KHAN = "KMKNACDP"
SO_QUA = 150


def _qua_quay(km, hoa_don):
	"""Số món quà một bill quầy đã tặng, tính lại từ món trên hoá đơn bằng đúng phép của quầy. Chỉ đọc.
	Dòng quà có thể đã về 0 đ trên hoá đơn: phép của quầy chỉ đếm món có giá, nên lấy giá niêm yết thay."""
	from vagabond import khuyen_mai as K

	gio = [{"item_code": d.item_code, "qty": flt(d.qty), "rate": flt(d.rate) or flt(d.price_list_rate) or 1, "tien": flt(d.amount), "nhom": ""} for d in frappe.get_all("Sales Invoice Item",
		filters={"parent": hoa_don}, fields=["item_code", "qty", "rate", "price_list_rate", "amount"], order_by="idx asc", limit_page_length=0)]
	return flt(K._tinh_mot(km, gio, sum(d["tien"] for d in gio)).get("so_qua")) if gio else 0


def dien_so_qua():
	"""Điền ô Số món quà còn trống của các lượt đang giữ. Trả số dòng đã điền."""
	from vagabond import khuyen_mai as K
	from vagabond import so_don_erp_thuan as S

	n, loc, chi = 0, {"cach_thuc": ["in", K.CACH_TANG]}, getattr(frappe.flags, "vgb_chi_ctkm", None)
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]  # ca bench: chỉ chương trình của ca, cùng cờ với qua_tang_don.xet
	for ma in frappe.get_all("Vagabond CTKM", filters=loc, pluck="name", limit_page_length=0):
		km = K._doc_ctkm(ma)
		mot = K.mon_moi_bo(km)
		for r in frappe.db.sql("select name, don, hoa_don from `tabVagabond CTKM Su Dung` where ctkm = %s and ifnull(da_tra, 0) = 0 and ifnull(so_qua, 0) = 0", (ma,), as_dict=True):
			dl = frappe.db.get_value(S.DT, r.don, "du_lieu") if S.la_ma(r.don) else None
			so = sum(flt(x.get("quantity")) for x in json.loads(dl or "{}").get("items") or [] if x.get("qua_cho") == ma)
			if not r.don and r.hoa_don:
				so = _qua_quay(km, r.hoa_don)
			frappe.db.set_value("Vagabond CTKM Su Dung", r.name, "so_qua", so or mot, update_modified=False)
			n += 1
	return n


def bu_qua(ma):
	"""Xét lại quà các đơn ERP đang giữ lượt của chương trình, đơn đặt trước được trước."""
	from vagabond import cua_don, qua_tang_don
	from vagabond import so_don_erp_thuan as S
	from vagabond.don_erp_thuan import VD_KHOA

	dem = {"doi": 0, "nguyen": 0, "bo_qua": 0, "loi": 0}
	for don in frappe.get_all(qua_tang_don.LUOT, filters={"ctkm": ma, "da_tra": 0}, pluck="don", order_by="luc asc, name asc", limit_page_length=0):
		if not S.la_ma(don):
			continue
		if qua_tang_don.da_ghi_so(don) or frappe.db.get_value("Van Don", {"pancake_id": don}, "trang_thai") in VD_KHOA:
			dem["bo_qua"] += 1
			continue
		cu = json.loads(frappe.db.get_value(S.DT, don, "du_lieu") or "{}")
		if cint(cu.get("status")) in qua_tang_don.DA_GIAO:
			dem["bo_qua"] += 1
			continue
		# Xem trước, đơn nào đổi tiền thì không ghi.
		try:
			frappe.db.savepoint("vgb_v1179")
			frappe.flags.vgb_qua_phai_dat = True
			moi, _l = cua_don._dat_qua(cu, frappe.db.get_value(S.DT, don, "creation"), don)
			frappe.db.rollback(save_point="vgb_v1179")
			if cint(moi.get("total_price_after_sub_discount")) != cint(cu.get("total_price_after_sub_discount")):
				raise ValueError("tiền đơn sẽ đổi")
			if qua_tang_don.qua_trong_don(moi["items"]) == qua_tang_don.qua_trong_don(cu["items"]):
				dem["nguyen"] += 1
				continue
			cua_don.sua(don, lambda o: {"status": o.get("status")})
			dem["doi"] += 1
		except Exception:
			frappe.db.rollback(save_point="vgb_v1179")
			dem["loi"] += 1
			frappe.log_error(title="v1179: đơn %s chưa bù được quà" % don, message=frappe.get_traceback())
		finally:
			frappe.flags.vgb_qua_phai_dat = False
	return dem


def ap(ma, so):
	k = frappe.db.get_value("Vagabond CTKM", ma, ["cach_thuc", "tu_them", "so_lan_toi_da", "so_qua_toi_da"], as_dict=True)
	if not k or k.cach_thuc != "Mua X tang Y" or not cint(k.tu_them) or cint(k.so_qua_toi_da):
		return None  # người vận hành đã khai khác, hoặc đã chạy rồi
	frappe.db.set_value("Vagabond CTKM", ma, {"so_qua_toi_da": so, "so_lan_toi_da": 0 if cint(k.so_lan_toi_da) == so else k.so_lan_toi_da})
	return bu_qua(ma)


def execute():
	print("v1179_dem_theo_so_qua: điền %s lượt, khăn %s" % (dien_so_qua(), ap(KHAN, SO_QUA)))
