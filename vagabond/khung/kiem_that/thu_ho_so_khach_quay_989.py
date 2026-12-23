"""v989 ca TÍCH HỢP: lưu hoá đơn quầy có số khách mới thì có hồ sơ thật, tra ra được.

Tầng khung chốt điều kiện và khoá bằng bản giả. Tầng này hỏi điều bản giả không trả
lời: Customer và Contact thật có lập được không, hoá đơn có đứng tên khách đó không,
lần sau tra số có ra không, chạy lại có đẻ hồ sơ thứ hai không, và bản vá xếp việc.
Số điện thoại GIẢ sinh trong ca; ca chỉ chạy tạo bù trên danh sách của chính nó.
"""
import inspect
import random
from unittest.mock import patch

import frappe

from vagabond import ban_hang, cong_no, diem_ban, nhap_khach, thanh_vien
from vagabond.hang_tang_so_cai import tai_khoan
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon


def _so_la():
	while True:
		so = "059%07d" % random.randrange(10 ** 7)
		if not frappe.db.exists("Customer", {"mobile_no": so}) and not frappe.db.exists("Contact Phone", {"phone": so}):
			return so


def _khach(so):
	ds = frappe.get_all("Customer", filters={"mobile_no": so}, fields=["name", "customer_name", "customer_primary_contact"])
	for k in ds:
		for cap in (("Customer", k.name), ("Contact", k.customer_primary_contact)):
			if cap[1] and cap not in nen._DA_TAO:
				nen._DA_TAO.append(cap)
	return ds


def _mau_thue():
	return [frappe.get_all("Sales Taxes and Charges Template", filters={"title": ["not like", "KT989-%"]}, fields=["name", "is_default", "modified"], order_by="name"),
		frappe.db.sql("select field, value from tabSingles where doctype='Accounts Settings' order by field")]


def _lap(**k):
	# KHÔNG gọi _nen của #243: hàm đó đổi Accounts Settings và mẫu thuế mặc định có
	# sẵn (Codex #967, luật bench). Mẫu thuế của ca KHÔNG đặt mặc định, vì ERPNext sẽ
	# tắt mặc định của mẫu khác; chỉ câu hỏi "mẫu mặc định là gì" được trả bằng mẫu này.
	ct = nen.cong_ty()
	mau = frappe.get_doc(dict(doctype="Sales Taxes and Charges Template", title="KT989-" + frappe.generate_hash(length=8),
		company=ct, is_default=0, taxes=[dict(charge_type="On Net Total", account_head=tai_khoan(ct, "33311", "Liability"),
			description="VAT đã gồm giá", rate=8, included_in_print_rate=1)]))
	mau.insert(ignore_permissions=True)
	nen._DA_TAO.append((mau.doctype, mau.name))
	doc_goc = frappe.get_all

	def doc(dt, *a, **kw):
		return [mau.name] if dt == mau.doctype else doc_goc(dt, *a, **kw)
	mon = _mon("")
	# Khách lẻ dùng chung GIẢ của riêng ca, không mượn khách có sẵn trên site.
	so_le = _so_la()
	le = nhap_khach.tao_khach_le(so_le, "Khách Lẻ Giả 989")
	_khach(so_le)
	# Tại chỗ, Mang về dùng chung nhiều điểm bán: máy chủ đòi chọn điểm trước khi lưu.
	k.setdefault("quay", (diem_ban.diem_cua_nguon(k["nguon"]) or [""])[0])

	def lam():
		with patch.object(ban_hang, "_cong_ty", return_value=ct), patch.object(ban_hang, "_khach_le", return_value=le), \
				patch.object(frappe, "get_all", doc):
			return ban_hang.tao_don_tay(ma_don="KT989-" + frappe.generate_hash(length=8),
				items=[dict(item_code=mon, qty=1, rate=50000)], tam_tinh=1, **k)
	ra = khong_nem("lưu hoá đơn quầy", lam) or {}
	if ra.get("name"):
		nen._DA_TAO.append(("Sales Invoice", ra["name"]))
	return ra, le


@ca("v989 thật: hoá đơn tại chỗ có tên và số khách mới thì có hồ sơ, hoá đơn đứng tên khách đó; lần sau tra số ra đúng và không đẻ hồ sơ thứ hai")
def _tai_quay():
	so, truoc = _so_la(), _mau_thue()
	ra, _le = _lap(nguon="Tại chỗ", ten_khach="Khách Giả 989", dien_thoai=so)
	la("mẫu thuế và Cài đặt kế toán có sẵn giữ nguyên", _mau_thue(), truoc)
	if not ra.get("name"):
		return
	ds = _khach(so)
	la("một hồ sơ đúng tên", [k.customer_name for k in ds], ["Khách Giả 989"])
	la("hoá đơn đứng tên khách", frappe.db.get_value("Sales Invoice", ra["name"], "customer"), ds and ds[0].name)
	la("màn nhận được mã khách để báo", ra.get("khach_sdt"), ds and ds[0].name)
	la("quầy gõ số là ra", [k.get("name") for k in cong_no.tim_khach(so)["khach"]], [k.name for k in ds])
	ra2, _le = _lap(nguon="Mang về", ten_khach="Tên gõ khác", dien_thoai="+84 " + so[1:])
	la("lần hai vẫn hồ sơ cũ, giữ tên cũ", [k.customer_name for k in _khach(so)], ["Khách Giả 989"])
	la("hoá đơn thứ hai cùng khách", ra2.get("khach_sdt"), ds and ds[0].name)


@ca("v989 thật: đơn app giao hàng có số thì không tạo hồ sơ, vẫn đứng tên khách lẻ")
def _don_app():
	so = _so_la()
	ra, le = _lap(nguon="GrabFood", ten_khach="Khách App Giả", dien_thoai=so)
	la("không có hồ sơ", _khach(so), [])
	la("khách lẻ", frappe.db.get_value("Sales Invoice", ra.get("name"), "customer"), le)


@ca("v989 thật: tạo bù lấy đúng tên và số trong ghi chú hoá đơn quầy, chạy lại không tạo thêm, hoá đơn cũ giữ nguyên khách")
def _tao_bu():
	so = _so_la()
	ra, le = _lap(nguon="Tại chỗ", dien_thoai="")
	if not ra.get("name"):
		return
	# Dựng lại đúng dạng hoá đơn cũ: số chỉ nằm trong ghi chú, hoá đơn đứng tên khách lẻ.
	frappe.db.set_value("Sales Invoice", ra["name"], "remarks", "Tại chỗ #KT989 - Khách Bù Giả - %s - Quầy KT" % so)
	so_web = _so_la()
	ph = frappe.get_doc(dict(doctype="Vagabond Phien Khach", sdt=so_web, token_bam=frappe.generate_hash(length=40),
		het_han=frappe.utils.add_days(frappe.utils.now_datetime(), 1)))
	ph.insert(ignore_permissions=True)
	nen._DA_TAO.append((ph.doctype, ph.name))
	# Chỉ đọc đúng hoá đơn và phiên của ca (luật bench: không đọc bản ghi ngoài ca).
	with patch.object(ban_hang, "KHACH_LE", le):
		quet = khong_nem("quét", lambda: thanh_vien._so_thieu_ho_so(hoa_don=[ra["name"]], phien=[ph.name])) or {}
		la("danh sách rỗng thì không quét cả hệ", thanh_vien._so_thieu_ho_so(hoa_don=[], phien=[]), {})
	la("quét ra đúng hai số, đúng tên", quet, {so: "Khách Bù Giả", so_web: ""})
	la("lần đầu tạo", khong_nem("tạo bù", lambda: thanh_vien.bu_ho_so({so: quet.get(so)})), {"tong": 1, "tao": 1, "co_san": 0, "bo_qua": 0})
	la("một hồ sơ", [k.customer_name for k in _khach(so)], ["Khách Bù Giả"])
	la("chạy lại không tạo thêm", thanh_vien.bu_ho_so({so: "Tên khác"}), {"tong": 1, "tao": 0, "co_san": 1, "bo_qua": 0})
	la("hoá đơn cũ giữ nguyên khách", frappe.db.get_value("Sales Invoice", ra["name"], "customer"), le)


@ca("v989 thật (Codex #967): khách xác minh số xong có hồ sơ tên tạm, khai tên trên trang thành viên thì quầy tìm theo tên và theo số đều ra tên thật; khai lại tên khác thì giữ tên đã có")
def _doi_ten():
	so = _so_la()
	ma, ly = thanh_vien.ghi_danh(so)
	ds = _khach(so)
	la("hồ sơ tên tạm", ([(k.name, k.customer_name) for k in ds], ly), ([(ma, "Khách %s" % so[-4:])], ""))
	ten = "Mai Giả " + frappe.generate_hash(length=8)
	luu = inspect.unwrap(thanh_vien.luu_ho_so)

	def khai(t):
		with patch.object(thanh_vien, "_so_phien", lambda: so), patch.object(thanh_vien, "_khong_cache", lambda: None):
			return khong_nem("lưu hồ sơ", lambda: luu({"ten": t}))
	la("lưu được", khai(ten), {"ok": 1})
	for hs in frappe.get_all("Vagabond Ho So CRM", filters={"name": ma}, pluck="name"):
		nen._DA_TAO.append(("Vagabond Ho So CRM", hs))
	la("tìm theo tên", [k.get("name") for k in cong_no.tim_khach(ten)["khach"]], [ma])
	la("tìm theo số thấy tên thật", [k.get("customer_name") for k in cong_no.tim_khach(so)["khach"]], [ten])
	lh = frappe.db.get_value("Contact", ds[0].customer_primary_contact, ["first_name", "last_name"]) if ds else ()
	la("liên hệ cùng tên", " ".join(x for x in lh if x), ten)
	khai("Tên Khác Giả")
	la("tên thật đã có thì giữ", [k.customer_name for k in _khach(so)], [ten])


@ca("v989 thật (Codex #967): gõ số, màn tự gắn hồ sơ tên tạm, thu ngân gõ tên thật rồi lưu thì quầy tìm theo tên ra khách; số khác số của hồ sơ thì không đổi")
def _ten_khi_da_gan():
	so = _so_la()
	ma, _ly = thanh_vien.ghi_danh(so)
	_khach(so)
	tam, ten = "Khách %s" % so[-4:], "Hoa Giả " + frappe.generate_hash(length=8)
	_lap(nguon="Tại chỗ", ten_khach=ten, dien_thoai=_so_la(), khach_ma=ma)
	la("số khác: giữ tên tạm", [k.customer_name for k in _khach(so)], [tam])
	la("màn gắn theo số", [(k.get("name"), k.get("customer_name")) for k in cong_no.tim_khach(so)["khach"]], [(ma, tam)])
	ra, _le = _lap(nguon="Tại chỗ", ten_khach=ten, dien_thoai=so, khach_ma=ma)
	la("hoá đơn đứng tên khách đã gắn", frappe.db.get_value("Sales Invoice", ra.get("name"), "customer"), ma)
	la("tìm theo tên ra khách", [k.get("name") for k in cong_no.tim_khach(ten)["khach"]], [ma])


@ca("v989 thật: bản vá chạy thân thật, chỉ xếp một việc nền sau khi migrate ghi xong, không tự tạo hồ sơ")
def _ban_va():
	from vagabond.patches import v989_bu_ho_so_khach

	goi = []
	with patch.object(frappe, "enqueue", lambda m, **k: goi.append((m, k))):
		khong_nem("chạy bản vá", v989_bu_ho_so_khach.execute)
	la("xếp đúng một việc", [g[0] for g in goi], ["vagabond.thanh_vien.bu_ho_so"])
	dung("chạy sau commit, hàng dài", bool(goi) and goi[0][1].get("enqueue_after_commit") and goi[0][1].get("queue") == "long")
	dung("hàm có thật", callable(frappe.get_attr(goi[0][0])) if goi else False)
