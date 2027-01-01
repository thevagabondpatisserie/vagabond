"""v930 ca TÍCH HỢP: nhắc đặt trùng khi nhà cung cấp chưa giao (không chặn từ 21/12 tối) (anh Việt họp Kho 21/12/2026).

Dựng đơn mua THẬT của nhà cung cấp giả, món giả, kho riêng: đơn cũ quá hẹn chưa giao thì
ghi sổ đơn mới cho cùng món vẫn được nhưng có lời nhắc (hook before_submit), tới khi Thu mua
hẹn lại ngày giao hoặc huỷ phần chưa giao. Đơn đặt trước 01/12/2026 không nhắc ở đâu. Gọi thật execute() của bản vá tích tin trên nhóm Zalo giả.
Mọi thứ lùi về điểm lưu (nen.py), không đụng đơn mua thật.
"""

import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import don_mua_cho, nhan_hang
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def _nguoi_thu_mua():
	from vagabond.khung.kiem_that import nen
	from vagabond.quyen_phan_he import ROLE_THU_MUA

	if not frappe.db.exists("Role", ROLE_THU_MUA):
		frappe.get_doc({"doctype": "Role", "role_name": ROLE_THU_MUA, "desk_access": 1}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("Role", ROLE_THU_MUA))
	email = "tm930%s@example.com" % uuid.uuid4().hex[:8]
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử Thu mua", "send_welcome_email": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	u.add_roles(ROLE_THU_MUA)
	return email


def _po(ct, ncc, ma, kho, ngay, hen, so=4):
	return _luu(frappe.get_doc(dict(doctype="Purchase Order", company=ct, supplier=ncc, currency="VND", conversion_rate=1,
		transaction_date=ngay, schedule_date=hen,
		items=[dict(item_code=ma, qty=so, rate=1000, warehouse=kho, schedule_date=hen)])))


def _nhac(nhan, po, co=True):
	"""Ghi sổ đơn mới: KHÔNG bao giờ bị chặn (anh Việt 21/12 tối); có đơn cũ quá hẹn thì chỉ có lời nhắc."""
	frappe.local.message_log = []
	khong_nem("%s: ghi sổ được" % nhan, po.submit)
	la("%s: đơn mới đã ghi sổ" % nhan, frappe.db.get_value("Purchase Order", po.name, "docstatus"), 1)
	la("%s: %s lời nhắc đơn cũ quá hẹn" % (nhan, "có" if co else "không"),
		"đơn cũ quá hẹn" in str(frappe.local.message_log), co)
	frappe.local.message_log = []
	return po


@ca("v930 thật: món còn đơn cũ quá hẹn thì đơn mới vẫn ghi sổ, chỉ nhắc; hẹn lại, huỷ phần chưa giao, đơn trước 01/12 thì không nhắc")
def _chan_that():
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "930-DAT")
	ncc = _luu(frappe.get_doc(dict(doctype="Supplier", supplier_name="KT930 NCC giả " + frappe.generate_hash(length=8),
		supplier_group=frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), supplier_type="Company"))).name
	a = _mon_thu("KT930-A-" + uuid.uuid4().hex[:8])
	b = _mon_thu("KT930-B-" + uuid.uuid4().hex[:8])
	la("site có ô Hẹn giao lại", don_mua_cho.co_o_hen_lai(), True)
	cu = _po(ct, ncc, a, kho, add_days(today(), -12), add_days(today(), -5))
	if khong_nem("ghi sổ đơn cũ (chưa có đơn nào trước)", cu.submit) is None and cu.docstatus != 1:
		return
	theo = don_mua_cho.mon_da_dat('["%s", "%s"]' % (a, b))["mon"]
	la("màn xin mua thấy món đã đặt, trễ 5 ngày", [(x["don"], x["qua_hen"], x["tre_ngay"], x["con_lai"]) for x in theo.get(a) or []],
		[(cu.name, 1, 5, 4.0)])
	la("món chưa đặt không có dòng", theo.get(b), None)
	# Anh Việt 21/12 tối: đơn đặt trước 01/12/2026 không báo ở đâu.
	frappe.db.set_value("Purchase Order", cu.name, "transaction_date", "2026-11-30", update_modified=False)
	la("đơn đặt 30/11: màn xin mua không báo", don_mua_cho.mon_da_dat('["%s"]' % a)["mon"].get(a), None)
	la("đơn đặt 30/11: Desk không báo trễ", don_mua_cho.tinh_trang(cu.name)["qua_hen"], 0)
	dung("đơn đặt 30/11: tin 08:00 không báo", cu.name not in [x["name"] for x in don_mua_cho.ds_qua_hen()])
	_nhac("đơn cũ đặt 30/11 không nhắc", _po(ct, ncc, a, kho, today(), add_days(today(), 2)), False).cancel()
	frappe.db.set_value("Purchase Order", cu.name, "transaction_date", add_days(today(), -12), update_modified=False)
	_nhac("đặt lại khi đơn cũ trễ", _po(ct, ncc, a, kho, today(), add_days(today(), 2))).cancel()
	khac = _po(ct, ncc, b, kho, today(), add_days(today(), 2))
	_nhac("món khác không dính", khac, False)
	# Đơn còn trong hẹn không nhắc: đặt thêm khi hàng cũ đang trên đường là việc thường.
	them = _po(ct, ncc, b, kho, today(), add_days(today(), 3))
	_nhac("đơn cũ còn trong hẹn không nhắc", them, False)
	# Hẹn lại: đơn cũ ra khỏi quá hẹn tới ngày đó.
	r = khong_nem("hẹn lại ngày giao", lambda: don_mua_cho.hen_lai(cu.name, add_days(today(), 3), "NCC hứa giao"))
	la("ghi ô hẹn lại", (r or {}).get("hen_lai"), add_days(today(), 3))
	la("ô hẹn lại trên đơn", str(frappe.db.get_value("Purchase Order", cu.name, don_mua_cho.O_HEN_LAI)), add_days(today(), 3))
	moi = _po(ct, ncc, a, kho, today(), add_days(today(), 2))
	_nhac("hẹn lại xong thì không nhắc", moi, False)
	moi.cancel()
	# NCC lại trễ hẹn lại: nhắc tiếp; Thu mua huỷ phần chưa giao thì được.
	frappe.db.set_value("Purchase Order", cu.name, don_mua_cho.O_HEN_LAI, add_days(today(), -1), update_modified=False)
	_nhac("trễ cả hẹn lại", _po(ct, ncc, a, kho, today(), add_days(today(), 2))).cancel()
	# Anh Việt hỏi tiêu chí (21/12): kho đã nhận, phiếu nhập còn nháp thì không coi là chưa giao.
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	pn = make_purchase_receipt(cu.name)
	pn.insert(ignore_permissions=True)
	la("phiếu nhập còn nháp", pn.docstatus, 0)
	# v1385: Thu mua lập sẵn phiếu lúc đặt không che đơn trễ hẹn; có ảnh phiếu giao mới là kho đang nhận.
	la("phiếu lập sẵn, hàng chưa về: đơn vẫn là chưa giao", don_mua_cho.tinh_trang(cu.name)["dang_nhan"], 0)
	from vagabond.nhan_du import O_ANH

	frappe.db.set_value("Purchase Receipt", pn.name, O_ANH[0], "/files/anh-gia-930.jpg", update_modified=False)
	t = don_mua_cho.tinh_trang(cu.name)
	la("Desk: đơn kho đang nhận, vẫn chờ giao", (t["cho_giao"], t["qua_hen"], t["dang_nhan"]), (1, 1, 1))
	la("màn xin mua nói kho đang nhận", [x["cau"].startswith("Kho đang nhận") for x in
		don_mua_cho.mon_da_dat('["%s"]' % a)["mon"].get(a) or []], [True])
	dung("tin 08:00: đơn kho đang nhận không vào nhóm cần chọn",
		all(x["dang_nhan"] == 1 and x["can_chon"] == 0 for x in don_mua_cho.ds_qua_hen() if x["name"] == cu.name))
	dang = _po(ct, ncc, a, kho, today(), add_days(today(), 2))
	_nhac("kho đang nhận đơn cũ thì không nhắc", dang, False)
	dang.cancel()
	# Chứng từ không xoá được (chung_tu.chan_xoa): phiếu nháp bỏ đi là huỷ mềm. Phiếu huỷ mềm không che đơn ma.
	from vagabond import chung_tu

	if frappe.db.has_column("Purchase Receipt", "vgb_huy"):
		chung_tu.danh_dau_huy(frappe.get_doc("Purchase Receipt", pn.name), "Phiếu nhập thử của ca")
		la("phiếu nhập nháp đã huỷ mềm thì đơn cũ lại tính chưa giao", don_mua_cho.tinh_trang(cu.name)["dang_nhan"], 0)
		_nhac("phiếu nhập nháp đã huỷ thì nhắc lại", _po(ct, ncc, a, kho, today(), add_days(today(), 2))).cancel()
	else:
		# Không có ô huỷ mềm thì phiếu nháp không bỏ được; dời ngày tạo ra ngoài 7 ngày để đơn cũ lại được nhắc.
		frappe.db.set_value("Purchase Receipt", pn.name, "creation", add_days(today(), -8), update_modified=False)
		la("phiếu nhập nháp cũ hơn 7 ngày thì đơn cũ lại tính chưa giao", don_mua_cho.tinh_trang(cu.name)["dang_nhan"], 0)
		_nhac("phiếu nhập nháp cũ thì nhắc lại", _po(ct, ncc, a, kho, today(), add_days(today(), 2))).cancel()
	# Codex #912: người chỉ có vai Thu mua (không vai kho, không Purchase/Stock) huỷ được phần chưa giao.
	email = _nguoi_thu_mua()
	goc = frappe.session.user
	try:
		frappe.set_user(email)
		try:
			nhan_hang.dong_con_lai(cu.name, "thử cửa màn nhận hàng")
		except Exception as e:
			dung("cửa màn nhận hàng vẫn đòi vai kho: " + str(e)[:80], "nhận hàng" in str(e))
		else:
			raise AssertionError("Người chỉ có vai Thu mua phải bị cửa màn nhận hàng chặn")
		khong_nem("Thu mua huỷ phần chưa giao", lambda: don_mua_cho.huy_phan_chua_giao(cu.name, "NCC báo hết hàng giả"))
	finally:
		frappe.set_user(goc)
	la("đơn cũ đã đóng", frappe.db.get_value("Purchase Order", cu.name, "status"), "Closed")
	sau = _po(ct, ncc, a, kho, today(), add_days(today(), 2))
	_nhac("huỷ phần chưa giao xong thì không nhắc", sau, False)
	try:
		don_mua_cho.hen_lai(cu.name, add_days(today(), 3))
	except frappe.ValidationError as e:
		dung("đơn đã đóng không hẹn lại được: " + str(e)[:100], "không còn chờ giao" in str(e))
	else:
		raise AssertionError("Đơn đã đóng phải không hẹn lại được")
	ds = [x["name"] for x in don_mua_cho.ds_qua_hen() if x["name"] in (cu.name, sau.name)]
	la("tin 08:00 không còn đơn đã đóng, đơn mới trong hẹn", ds, [])
	for p in (sau, them, khac):
		p.reload()
		p.cancel()


@ca("v930 thật: bản vá execute() tích ba tin mới theo mốc cho nhóm Zalo giả; chạy lại không đổi; nhóm thật giữ nguyên")
def _ban_va_930():
	from vagabond.patches import v930_tin_hang_cho_ve as vt

	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}, fields=["name", "tin_nhan"], limit_page_length=0)}
	ten = []
	for i, tn in enumerate(("tm_yeu_cau_mua", "bep_ycsx_moi", "bh_dat_ban")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=930 + i, ten_nhom="Nhóm kiểm 930 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM930-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("lần đầu đổi hai nhóm", vt.execute(), 2)
		la("chạy lại không đổi", vt.execute(), 0)
	doc = {n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten}
	dung("nhóm Thu mua nhận tin bộ phận hỏi hàng: " + str(doc[ten[0]]), "tm_bo_phan_hoi_hang" in (doc[ten[0]] or ""))
	dung("nhóm Bếp nhận tin hàng trễ hẹn: " + str(doc[ten[1]]), "bep_hang_cho_ve" in (doc[ten[1]] or ""))
	la("nhóm không nhận mốc giữ nguyên", doc[ten[2]], "bh_dat_ban")
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom", "name": ["not in", ten]},
		fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)
