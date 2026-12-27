"""v1059 trên ERPNext thật: chuông Chat khách và công ty hay xuất hoá đơn của khách.

Tầng khung đã chạy phép thuần. Tầng này hỏi điều nó không trả lời được: các cột trong SQL có thật, khoá hồ sơ
khách chạy được, doctype mới lưu được, hoá đơn của khách khác không lẫn vào, hoá đơn gốc giữ nguyên.
Dữ liệu giả, riêng của ca. Chuông chỉ hỏi trên hội thoại, tài khoản và lượt
chấm công của ca (chi_ht, chi), không gọi quet(). Hoá đơn ghi thẳng dòng
nháp bằng db_insert: không ghi sổ, không chạm kho.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_to_date, now_datetime, nowdate

from vagabond import chuong_chat, cong_ty_khach, hop_thu_goi_y, hop_thu_khach
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _khach():
	return _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "KT1058 " + frappe.generate_hash(length=8), "customer_type": "Individual",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name


def _hoa_don(khach, mst, lui, **o):
	d = frappe.get_doc(dict({"doctype": "Sales Invoice", "customer": khach, "posting_date": add_days(nowdate(), -lui),
		"vgb_xhd_mst": mst, "vgb_xhd_ten": "Công ty Thử " + mst[-2:], "docstatus": 0}, **o))
	d.name = "KT1058-" + frappe.generate_hash(length=10)
	d.db_insert()
	_DA_TAO.append((d.doctype, d.name))
	return d.name


def _bat():
	c = frappe.get_doc(hop_thu_khach.DT_CD)
	c.bat = 1
	return c


@ca("1058 chuông Chat khách: đếm đúng hội thoại đang chờ trên bảng thật, mốc chờ là tin khách đầu tiên sau lần trả lời cuối")
def _chuong():
	nay = now_datetime()

	def ht(cho=1, **o):
		return _luu(frappe.get_doc(dict({"doctype": hop_thu_khach.DT_HT, "kenh": "zalo", "khoa": "kiem1058-" + frappe.generate_hash(length=10),
			"ten_hien": "Khách Giả 1058", "giai_doan": "Mới hỏi", "cho_tra_loi": cho, "so_chua_doc": 1, "khach_nhan_cuoi": add_to_date(nay, minutes=-3),
			"han_nhan": add_to_date(nay, hours=20), "tin_cuoi_luc": nay}, **o))).name

	def tin(h, phut, chieu="Vào", tt="Đã nhận"):
		d = _luu(frappe.get_doc({"doctype": hop_thu_khach.DT_TIN, "hoi_thoai": h, "chieu": chieu, "loai": "Chữ", "noi_dung": "tin giả",
			"ma_tin": "kiem1058:" + frappe.generate_hash(length=12), "luc": add_to_date(nay, minutes=-phut), "nguon": "Khách" if chieu == "Vào" else "Sales",
			"trang_thai": tt}))
		frappe.db.set_value(d.doctype, d.name, "creation", add_to_date(nay, minutes=-phut), update_modified=False)
	a, b, da_tl, het_gio, luu = ht(), ht(), ht(cho=0), ht(han_nhan=add_to_date(nay, hours=-1)), ht(luu_tru=1)
	tin(a, 30), tin(a, 20, "Ra", "Đã gửi"), tin(a, 8), tin(a, 3)
	tin(b, 15), tin(b, 10, "Ra", "Lỗi")
	for h in (da_tl, het_gio, luu):
		tin(h, 3)
	with patch.object(hop_thu_khach, "cd", _bat), patch.object(hop_thu_khach, "nhan_bat", lambda c, k: k == "zalo"):
		ds = chuong_chat._cho_tu(nay, [a, b, da_tl, het_gio, luu])
		doc = ht(so_chua_doc=0)
		tin(doc, 30)
		la("v1116 đã có người mở đọc: chuông không tính", chuong_chat._cho_tu(nay, [doc]), [])
	phut = sorted(round((nay - x).total_seconds() / 60) for x in ds)
	la("a chờ từ 8 phút trước; b từ 15 phút vì tin trả lời gửi hỏng", phut, [8, 15])


@ca("1058 chuông Chat khách: chỉ tài khoản đang mở có vai Sales; tự tắt cho mình thì đọc lại đúng")
def _nguoi():
	def nguoi(vai, mo=1):
		d = frappe.get_doc({"doctype": "User", "email": "kt1058-%s@example.test" % frappe.generate_hash(length=8), "first_name": "KT1058",
			"enabled": mo, "send_welcome_email": 0, "user_type": "System User", "roles": [{"role": v} for v in vai]})
		d.flags.no_welcome_mail = True
		return _luu(d).name
	s, khac, khoa = nguoi(["Sales User"]), nguoi(["Stock User"]), nguoi(["Sales User"], 0)
	la("có Sales, không có kho, không có tài khoản khoá", chuong_chat._sales([s, khac, khoa]), [s])
	nay, s2, s3 = now_datetime(), nguoi(["Sales User"]), nguoi(["Sales User"])

	def cham(u, loai, gio):
		d = frappe.get_doc({"doctype": "Vagabond Luot Cham", "luc": add_to_date(nay, hours=-gio), "nhan_vien": "KT1058", "nguoi_dung": u, "loai": loai})
		d.name = "KT1058-" + frappe.generate_hash(length=10)
		d.db_insert()
		_DA_TAO.append((d.doctype, d.name))
	cham(s, "Vào ca", 3)
	cham(s2, "Vào ca", 5), cham(s2, "Ra ca", 1)
	cham(s3, "Vào ca", 20)
	lam = chuong_chat._dang_lam(nay, [s, s2, s3])
	la("đang trong ca: người đã Ra ca và lượt quên Ra ca hôm trước không tính", lam, {s})
	la("người nhận chuông", chuong_chat.chon_nguoi(chuong_chat._sales([s, s2, s3]), lam, set()), [s])
	cu = frappe.session.user
	try:
		frappe.set_user(s)
		la("mặc định bật", (chuong_chat.cua_toi()["la_sales"], chuong_chat.cua_toi()["bat"]), (1, 1))
		la("tắt", chuong_chat.dat(0)["bat"], 0)
		la("bật lại", chuong_chat.dat(1)["bat"], 1)
		frappe.set_user(khac)
		la("không phải Sales thì không vẽ công tắc", chuong_chat.cua_toi()["la_sales"], 0)
		try:
			chuong_chat.dat(0)
			dung("phải chặn", False)
		except frappe.PermissionError:
			frappe.clear_messages()
	finally:
		frappe.set_user(cu)


@ca("1058 công ty của khách: đọc từ hoá đơn mọi kênh của đúng khách, Sales sửa thì thắng, bỏ rồi thêm lại được, hoá đơn gốc giữ nguyên")
def _cong_ty():
	k, khac = _khach(), _khach()
	A, B, C, D = "0109990001", "0109990002", "0109990003", "0109990004"
	si = _hoa_don(k, A, 1, vgb_xhd_email="cu@example.test")
	_hoa_don(k, A, 5)
	_hoa_don(khac, B, 2, vgb_khach_no=k)
	_hoa_don(khac, C, 2)
	_hoa_don(k, D, 1, vgb_huy=1)
	_hoa_don(k, D, 1, docstatus=2)
	goc = frappe.db.get_value("Sales Invoice", si, ["vgb_xhd_ten", "vgb_xhd_email", "modified"])

	def ds():
		return [(x["mst"], x["so_lan"], x["mac_dinh"]) for x in cong_ty_khach.cua(k)]
	la("hai công ty, không lẫn khách khác, bỏ tờ huỷ", ds(), [(A, 2, 0), (B, 1, 0)])
	cong_ty_khach.luu(k, {"mst": B, "ten_cty": "B sửa", "email": "moi@example.test", "mac_dinh": 1})
	la("mặc định đứng đầu", ds(), [(B, 1, 1), (A, 2, 0)])
	cong_ty_khach.luu(k, {"mst": A, "ten_cty": "A sửa", "mac_dinh": 1})
	la("chỉ một mặc định", ds(), [(A, 2, 1), (B, 1, 0)])
	cong_ty_khach.luu(k, {"mst": A, "ten_cty": "A sửa hai", "mac_dinh": 1})
	la("lưu lại không ra dòng thứ hai", frappe.db.count(cong_ty_khach.DT, {"khach": k, "mst": A}), 1)
	cong_ty_khach.bo(k, B)
	la("bỏ một công ty chỉ có trên hoá đơn cũ cũng được", ds(), [(A, 2, 1)])
	cong_ty_khach.ghi_tu_don(k, {"vat": 1, "mst": B, "ten_cty": "B từ đơn", "dia_chi_cty": "", "email_hd": "don@example.test"})
	x = [c for c in cong_ty_khach.cua(k) if c["mst"] == B][0]
	la("đơn mới xuất cho B thì hiện lại", (x["ten_cty"], x["email"]), ("B từ đơn", "don@example.test"))
	cong_ty_khach.ghi_tu_don(k, {"vat": 1, "mst": A, "ten_cty": "A theo đơn", "dia_chi_cty": "", "email_hd": ""})
	la("lên đơn không làm mất mặc định", ds()[0], (A, 2, 1))
	cong_ty_khach.ghi_tu_don(k, {"vat": 0, "mst": C, "ten_cty": "C"})
	la("đơn không xuất hoá đơn thì không nhớ", len(ds()), 2)
	cong_ty_khach.luu(k, {"mst": C, "ten_cty": "C đổi mã"}, mst_cu=B)
	la("đổi mã số thuế: mã cũ rời danh sách", sorted(m for m, _n, _d in ds()), [A, C])
	la("khách khác không bị đụng", [x["mst"] for x in cong_ty_khach.cua(khac)], [C, B])
	la("hoá đơn gốc giữ nguyên", frappe.db.get_value("Sales Invoice", si, ["vgb_xhd_ten", "vgb_xhd_email", "modified"]), goc)
	from vagabond import ban_hang

	la("khách lẻ dùng chung không gom công ty của nhiều người", cong_ty_khach._hoa_don(ban_hang.KHACH_LE), [])


@ca("1058 Bỏ xếp loại khi trợ lý tắt là bỏ thật, không quay về loại trợ lý đoán từ trước")
def _bo_loai():
	h = _luu(frappe.get_doc({"doctype": hop_thu_khach.DT_HT, "kenh": "zalo", "khoa": "kiem1058-" + frappe.generate_hash(length=10),
		"ten_hien": "Khách Giả 1058", "loai_chat": "Khác", "loai_chat_tay": 1, "goi_y": '{"loai": "Chốt đơn"}', "tin_cuoi_luc": now_datetime()})).name
	for bat, mong in ((0, ""), (1, "Chốt đơn")):
		c = frappe.get_doc(hop_thu_khach.DT_CD)
		c.goi_y_bat = bat
		with patch.object(hop_thu_khach, "cd", lambda c=c: c):
			la("trợ lý %s" % bat, hop_thu_goi_y.doi_loai(h, "")["loai"], mong)
