"""v763 trên ERPNext thật: ô Bếp làm trên Kiem Banh Ngay chỉ bên Sales sửa.

Người dùng tạm của ca: một bếp (Bếp phó + Stock User, vai Stock User có quyền ghi
doctype nên chỉ luật v763 chặn được) và một Sales (Sales User). Bảng Kiểm bánh
ở ngày xa, mã hàng riêng của ca. Bảng BTP Banh O KHÔNG lưu lại cả singleton
(Codex #700 vòng 1, loại 15): chỉ chèn một dòng con riêng của ca, các dòng thật
được chụp trước và so lại sau. Không gọi luu_o vì cửa đó commit giữa chừng."""
import frappe

from vagabond import quyen_kiem_banh
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_kiem_banh_document import _bang_moi


def _vai(ten):
	if not frappe.db.exists("Role", ten):
		r = frappe.get_doc({"doctype": "Role", "role_name": ten, "desk_access": 1}).insert(ignore_permissions=True)
		_DA_TAO.append((r.doctype, r.name))


def _dong_btp_that(rieng):
	"""Mọi dòng BTP thật (không phải dòng của ca), để so trước và sau."""
	return frappe.db.sql("""select name, ma_hang, so_btp, so_decor, decor_da_lam from `tabBTP Banh O Dong`
		where parent = 'BTP Banh O' and parenttype = 'BTP Banh O' and ma_hang != %s order by name""", rieng)


def _chen_dong_btp(rieng):
	"""Chèn một dòng con của ca vào BTP Banh O, không đọc hay lưu lại singleton."""
	d = frappe.get_doc({"doctype": "BTP Banh O Dong", "parent": "BTP Banh O", "parenttype": "BTP Banh O",
		"parentfield": "dong", "idx": 9999, "ma_hang": rieng, "ten_banh": "Bánh v763",
		"so_btp": 10, "so_decor": 10, "decor_da_lam": 0})
	d.db_insert()
	_DA_TAO.append((d.doctype, d.name))


def _nguoi(nhan, vai):
	for v in vai:
		_vai(v)
	u = frappe.get_doc({"doctype": "User", "email": "kiem763-%s-%s@example.invalid" % (nhan, frappe.generate_hash(length=8)),
		"first_name": "Kiểm 763 " + nhan, "enabled": 1, "send_welcome_email": 0,
		"roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	_DA_TAO.append((u.doctype, u.name))
	return u.name


@ca("v763 thật: bếp (Bếp phó, Stock User) sửa Bếp làm bị chặn bằng lỗi quyền, sửa Huỷ được; Sales sửa Bếp làm được; số trong CSDL đúng")
def _():
	b, ma = _bang_moi()
	rieng = ma + "-V763"
	that_truoc = _dong_btp_that(rieng)
	_chen_dong_btp(rieng)
	b.append("dong", {"ma_hang": ma, "ten_banh": "Bánh v763", "ton_d1": 2})
	b.insert(ignore_permissions=True)
	_DA_TAO.append((b.doctype, b.name))
	frappe.db.set_value("Kiem Banh Dong", b.dong[0].name, "ma_hang", rieng, update_modified=False)
	bep = _nguoi("bep", ["Bếp phó", "Stock User"])
	sales = _nguoi("sales", ["Sales User"])
	truoc = frappe.session.user
	try:
		frappe.set_user(bep)
		la("bếp: cờ sua_sx", int(quyen_kiem_banh.phien_sua_bep_lam()), 0)
		d = frappe.get_doc("Kiem Banh Ngay", b.name)
		d.dong[0].sx = 5
		try:
			d.save()
			dung("bếp sửa Bếp làm phải bị chặn", False)
		except frappe.PermissionError as e:
			dung("câu chặn nói rõ bên Sales nhập", "bên Sales nhập" in str(e))
		d = frappe.get_doc("Kiem Banh Ngay", b.name)
		d.dong[0].huy = 1
		d.save()
		frappe.set_user(sales)
		la("Sales: cờ sua_sx", int(quyen_kiem_banh.phien_sua_bep_lam()), 1)
		d = frappe.get_doc("Kiem Banh Ngay", b.name)
		d.dong[0].sx = 3
		d.save()
	finally:
		frappe.set_user(truoc)
	r = frappe.db.sql("""select sx, huy, co_the_ban, sx_nguoi from `tabKiem Banh Dong` where name = %s""", b.dong[0].name)[0]
	la("Bếp làm do Sales nhập", int(r[0]), 3)
	la("Huỷ bếp nhập vẫn lưu", int(r[1]), 1)
	la("Bán được = tồn 2 + làm 3 - huỷ 1", int(r[2]), 4)
	la("ghi đúng người nhập là Sales", r[3], sales)
	so = frappe.db.sql("""select so_btp from `tabBTP Banh O Dong` where parent = 'BTP Banh O' and ma_hang = %s""", rieng)
	la("BTP sẵn trừ đúng 3 lần Sales nhập, lần bếp bị chặn không trừ", int(so[0][0]), 7)
	la("mọi dòng BTP thật giữ nguyên", _dong_btp_that(rieng), that_truoc)
