"""v1161 (anh Việt 28/12/2026): quà cho đơn đặt đầu tiên của hộp Tết thành một chương trình ở màn Khuyến mãi.

Dùng chương trình Tặng món đã khai ở màn Khuyến mãi cho đúng hộp và đúng món quà, chưa có thì lập từ các ô của mùa; chuyển các suất đang giữ sang sổ lượt
khuyến mãi, đổi dòng ghi chú "Tặng ..." của đơn ERP thành món quà 0 đ. Tiền khách phải trả của các đơn không đổi. Đơn Pancake
cũ giữ ghi chú, món quà vào hoá đơn khi lập. Không chạm hoá đơn, sổ cái, kho. Đơn có hoá đơn đã ghi sổ giữ
nguyên, chỉ kê ra. Còn đơn chuyển lỗi thì đơn đó giữ ghi chú cũ và ô Tên quà của mùa còn nguyên: chạy lại chỉ làm tiếp các đơn
đó, không ghi lượt hai lần. Xong hết thì ô Tên quà trống, chạy lại không làm gì."""
import frappe
from frappe.utils import add_days, cint, get_datetime

# Mã bánh được tặng quà -> mã món quà trong kho (mùa cũ chỉ khai tên quà bằng chữ).
MON = {"BASS00069": "BPKG00054"}
GIU = "Đang giữ suất"


def _go_dong(chu, dong):
	"""THUẦN. Chỉ gỡ đúng dòng máy đã viết, câu người gõ giữ nguyên."""
	gon = lambda s: " ".join(str(s or "").split()).lower()  # noqa: E731
	con = [d for d in str(chu or "").split("\n") if gon(d) != gon(dong)]
	return str(chu or "") if len(con) == len(str(chu or "").split("\n")) else "\n".join(con).strip()


def _chuong_trinh(m, mon):
	"""Chương trình Tặng món đã khai sẵn ở màn Khuyến mãi cho đúng bánh và đúng món quà này thì dùng lại, giữ số lượt và hạn
	người khai đã chọn; chưa có thì lập từ các ô của mùa."""
	vai = lambda d, v: [x.item_code for x in d.dong_mon if x.vai_tro == v]  # noqa: E731
	for ma in frappe.get_all("Vagabond CTKM", filters={"cach_thuc": "Tang mon", "cach_ma": "Khong can ma"}, pluck="name", order_by="bat desc, creation desc",
			limit_page_length=0):
		d = frappe.get_doc("Vagabond CTKM", ma)
		if vai(d, "Dieu kien") == [m.qua_ma_hang] and vai(d, "Uu dai") == [mon] and (d.bat or d.tu_them):
			if d.tu_them:
				return d  # đã chuyển ở lượt trước, người vận hành tắt thì giữ là tắt
			d.tu_them = 1
			d.ten_qua_web = d.ten_qua_web or m.qua_ten
			return d.save(ignore_permissions=True)
	return frappe.get_doc({"doctype": "Vagabond CTKM", "ten": "Tặng %s kèm hộp Tết" % " ".join(m.qua_ten.split()), "cach_thuc": "Tang mon", "bat": 1,
		"uu_tien": 10, "cong_don": 1, "kieu_giam": "Phan tram", "pham_vi": "Ca hoa don", "doi_tuong": "Moi khach", "cach_ma": "Khong can ma", "tu_them": 1,
		"ten_qua_web": m.qua_ten, "so_lan_toi_da": cint(m.qua_so_don), "den_ngay": add_days(m.qua_truoc_ngay, -1) if m.qua_truoc_ngay else None,
		"dong_mon": [{"vai_tro": "Dieu kien", "item_code": m.qua_ma_hang, "so_luong": 1},
			{"vai_tro": "Uu dai", "item_code": mon, "so_luong": 1, "kieu_giam": "Tang mien phi"}],
		"ghi_chu": "Chuyển từ mục Quà cho đơn đầu tiên của mùa %s (v1161)." % m.name}).insert(ignore_permissions=True)


def _mot_mua(m, mon):
	from vagabond import cua_don, qua_tang_don
	from vagabond import so_don_erp_thuan as S
	from vagabond.don_erp_thuan import VD_KHOA

	dem = {"luot": 0, "doi": 0, "them": 0, "thoi": 0, "loi": 0}
	ghi_so = []
	km = _chuong_trinh(m, mon)
	gia = frappe.db.get_value("Item", mon, "standard_rate") or 0
	giu = frappe.get_all("Vagabond Suat Qua", filters={"mua": m.name, "trang_thai": GIU}, fields=["pancake_id", "nguon", "gio_dat"],
		order_by="gio_dat asc", limit_page_length=0)
	da_co = set(frappe.get_all(qua_tang_don.LUOT, filters={"ctkm": km.name}, pluck="don", limit_page_length=0))
	for s in giu:
		if s.pancake_id in da_co:
			continue
		qua_tang_don.ghi_luot(km, s.pancake_id, "Website" if s.nguon == "Web" else "Pancake",
			frappe.db.get_value(S.DT, s.pancake_id, "sdt") or "", "", gia, luc=get_datetime(s.gio_dat) if s.gio_dat else None)
		dem["luot"] += 1
	dong = "Tặng " + " ".join(m.qua_ten.split())
	# Đơn đang giữ suất trước, rồi tới đơn đặt mà lượt đồng bộ cũ chưa kịp chia, theo giờ đặt.
	erp = [s.pancake_id for s in giu if S.la_ma(s.pancake_id)]
	cho = [x for x in frappe.db.sql("select name from `tab%s` where du_lieu like %%s and trang_thai not in (2, 3, 4, 5, 6, 7) order by creation asc" % S.DT,
		("%" + m.qua_ma_hang + "%",), pluck=True) if x not in erp]
	for ma in erp + cho:
		if qua_tang_don.da_ghi_so(ma):
			if ma in erp:
				ghi_so.append(ma)
			continue
		if ma in cho and frappe.db.get_value("Van Don", {"pancake_id": ma}, "trang_thai") in VD_KHOA:
			continue  # xe đang giao, thùng bánh không có khăn: không ghi thêm món
		try:
			frappe.db.savepoint("vgb_v1161")
			frappe.flags.vgb_qua_phai_dat = True
			o = cua_don.sua(ma, lambda o: {"status": o.get("status"), "note": _go_dong(o.get("note"), dong), "note_print": _go_dong(o.get("note_print"), dong)})
			co = any(x.get("qua_cho") == km.name for x in o["items"])
			if ma in erp:
				dem["doi" if co else "thoi"] += 1  # thoi: đơn đã bỏ hộp, cua_don vừa trả lượt
			elif co:
				dem["them"] += 1
		except Exception:
			frappe.db.rollback(save_point="vgb_v1161")
			dem["loi"] += 1
			frappe.log_error(title="v1161: đơn %s chưa đổi sang món quà" % ma, message=frappe.get_traceback())
		finally:
			frappe.flags.vgb_qua_phai_dat = False
	if not dem["loi"]:
		frappe.db.set_value("Vagabond Mua Vu", m.name, "qua_ten", "", update_modified=False)
	if ghi_so:
		frappe.log_error(title="v1161: %s đơn đã ghi sổ hoá đơn, giữ nguyên, chưa có món quà" % len(ghi_so), message="\n".join(ghi_so))
	return dict(dem, ghi_so=len(ghi_so), ctkm=km.name)


def ap(bang_mon):
	ra = {}
	for m in frappe.db.sql("select name, qua_ten, qua_ma_hang, qua_so_don, qua_truoc_ngay from `tabVagabond Mua Vu` where qua_ma_hang in %s "
			"and ifnull(qua_ten, '') != '' and tinh_trang = 'Dang ban'", (list(bang_mon),), as_dict=True):
		mon = bang_mon[m.qua_ma_hang]
		if frappe.db.exists("Item", {"name": mon, "disabled": 0, "is_sales_item": 1}):
			ra[m.name] = _mot_mua(m, mon)
	return ra


def execute():
	print("v1161_qua_tang_chung: %s" % ap(MON))
