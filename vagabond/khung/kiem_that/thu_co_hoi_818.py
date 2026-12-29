"""v818 bench (#760 nền + M01 + M02): lượt quét cơ hội bán hàng chạy trên ERPNext thật trong điểm lưu.

Tầng khung đã kiểm phép thuần. Tầng này hỏi điều tầng khung không trả lời được: doctype Vagabond Co Hoi
thật (khoá unique, đặt tên CH-), các câu đọc thật trên Hoi Thoai, Form Khach, Don Hop Thu, Sales Invoice,
nhật ký liên hệ, và lượt quét hai lần chỉ tạo một việc, việc tự đóng khi khách mua qua kênh khác.

Dữ liệu giả, riêng của ca: khách, hội thoại, form, đơn chat do ca tạo. Cài đặt (chế độ, mốc bật) là bản
giả của ca qua patch, không đọc, không ghi Vagabond Settings thật; quét chỉ nhận danh sách bản ghi của ca.
"""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import co_hoi as C
from vagabond import co_hoi_thuan as T
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _khach():
	return _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "Khách kiểm 818 " + frappe.generate_hash(length=6),
		"customer_type": "Individual", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name


def _ht(kh, gd="Thanh toán"):
	ht = _luu(frappe.get_doc({"doctype": C.DT_HT, "kenh": "zalo", "khoa": "kiem818-" + frappe.generate_hash(length=10),
		"khach": kh, "sdt": "0900000818", "ten_hien": "Khách Kiểm Tám Một Tám", "giai_doan": gd}))
	bg = now_datetime()
	# Ghi thẳng mốc tin: hook của hội thoại có thể tự đặt lại các ô này lúc insert.
	frappe.db.set_value(C.DT_HT, ht.name, {"tin_cuoi_luc": add_to_date(bg, hours=-6), "tin_cuoi_chieu": "Ra",
		"khach_nhan_cuoi": add_to_date(bg, hours=-7), "giai_doan": gd, "luu_tru": 0, "loai_chat": ""}, update_modified=False)
	return ht.name


def _cd():
	moc = add_to_date(now_datetime(), days=-1).strftime("%Y-%m-%d %H:%M:%S")
	return {"co_hoi_dung_khan": None, "co_hoi_chat": "Mô phỏng", "co_hoi_form": "Mô phỏng", "co_hoi_web": "Tắt",
		"co_hoi_gio_im": None, "co_hoi_tran": None, "co_hoi_moc": json.dumps({"m01_chat": moc, "m01_form": moc}), "co_hoi_lan_quet": None}


def _cua_ca(gh):
	return frappe.get_all(C.DT, filters={"doi_tuong": ["in", gh["hoi_thoai"] + gh["form"]]},
		fields=["name", "quy_tac", "doi_tuong", "trang_thai", "ket_qua", "hanh_dong", "khoa", "gia_tri_uoc_tinh"], order_by="creation asc")


@ca("818 cơ hội: quét hai lần chỉ một việc; mô phỏng không gửi; khách mua qua kênh khác thì tự đóng; nguồn đổi thì tự đóng")
def _():
	kh = _khach()
	ht1, ht2 = _ht(kh), _ht(_khach(), "Lên đơn")
	f = _luu(frappe.get_doc({"doctype": C.DT_FORM, "hoi_thoai": ht2, "trang_thai": "Chờ khách điền",
		"ma_bam": frappe.generate_hash(length=40), "mo_luc": add_to_date(now_datetime(), hours=-5), "het_han": add_to_date(now_datetime(), hours=-1)}))
	gh = {"hoi_thoai": [ht1, ht2], "form": [f.name], "don_web": [], "co_hoi": None}
	with patch.object(C, "_cai_dat", _cd):
		k1 = C.quet(gh)
		ds = _cua_ca(gh)
		la("lượt 1 tạo ba việc (hai chat, một form)", (k1.get("moi"), len(ds)), (3, 3))
		dung("mọi việc ghi rõ mô phỏng hoặc bỏ qua, không có việc đã gửi",
			all(d.hanh_dong.startswith("Mô phỏng, chưa gửi") or d.hanh_dong.startswith("Bỏ qua") for d in ds))
		dung("chat không số tiền: giá trị trống hoặc 0 không kèm nguồn", all(not d.gia_tri_uoc_tinh for d in ds))
		k2 = C.quet(gh)
		la("lượt 2 không tạo thêm", (k2.get("moi"), len(_cua_ca(gh))), (0, 3))
		# khách của ht1 lên đơn ở một chat khác (kênh khác) sau sự kiện: việc của ht1 tự đóng
		ht3 = _ht(kh, "Tư vấn")
		_luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": ht3, "khach": kh, "trang_thai": "Đã lên đơn",
			"gui_luc": now_datetime()}))
		# hội thoại ht2 sang Đã nhận: việc chat của ht2 tự đóng vì hết điều kiện
		frappe.db.set_value(C.DT_HT, ht2, "giai_doan", "Đã nhận", update_modified=False)
		gh["co_hoi"] = [d.name for d in ds]
		C.quet(gh)
	sau = {d.doi_tuong + "|" + d.quy_tac: d for d in _cua_ca(gh)}
	la("khách mua qua chat khác: tự đóng", (sau[ht1 + "|m01_chat"].trang_thai, sau[ht1 + "|m01_chat"].ket_qua), (T.TU_DONG, "Khách đã mua"))
	la("hội thoại Đã nhận: tự đóng", (sau[ht2 + "|m01_chat"].trang_thai, sau[ht2 + "|m01_chat"].ket_qua), (T.TU_DONG, "Hết điều kiện: đơn đã nhận"))
	la("form vẫn mở", sau[f.name + "|m01_form"].trang_thai, T.MO)
	n = sau[f.name + "|m01_form"].name
	with patch.object(C, "_co", lambda vai: True):
		la("nhân viên đánh dấu đã xử lý", C.xu_ly(n, "Đã chốt đơn"), {"ok": 1})
		la("bấm lần hai: đã đóng, không ghi đè", C.xu_ly(n, "Khách chưa mua")["ok"], 0)
	la("kết quả giữ lần đầu", frappe.db.get_value(C.DT, n, ["trang_thai", "ket_qua"]), (T.DA_XU_LY, "Đã chốt đơn"))


@ca("818 cơ hội: dừng khẩn và quy tắc Tắt không tạo việc; màn Hôm nay đọc được trên doctype thật")
def _dung():
	ht = _ht(_khach())
	gh = {"hoi_thoai": [ht], "form": [], "don_web": [], "co_hoi": None}
	with patch.object(C, "_cai_dat", lambda: dict(_cd(), co_hoi_dung_khan="1")):
		la("dừng khẩn", C.quet(gh).get("dung_khan"), 1)
	with patch.object(C, "_cai_dat", lambda: dict(_cd(), co_hoi_chat="Tắt", co_hoi_form="Tắt")):
		C.quet(gh)
	la("không việc nào", len(_cua_ca(gh | {"form": []})), 0)
	with patch.object(C, "_cai_dat", _cd), patch.object(C, "_co", lambda vai: True):
		C.quet(gh)
		chi = [d.name for d in _cua_ca(gh | {"form": []})]
		# Giới hạn ngay ở truy vấn: màn chỉ đọc cơ hội của ca, không đọc cơ hội thật trên site.
		kq = C._hom_nay(tt="Mở", khoang="hom_nay", chi=chi)
		theo_so = C._hom_nay(khoang="hom_nay", tim="0900000818", chi=chi)
		lech_so = C._hom_nay(khoang="hom_nay", tim="0900000999", chi=chi)
		goi = []
		with patch.object(C, "_hom_nay", lambda *a, **k: goi.append((a, k)) or {}):
			C.hom_nay(tt="Mở", khoang="hom_nay")
	dung("màn Hôm nay thấy việc của ca", any(r["doi_tuong"] == ht for r in kq["dong"]))
	dung("màn chỉ đọc cơ hội của ca", bool(chi) and all(r["name"] in chi for r in kq["dong"]))
	dung("tìm theo số điện thoại ra cơ hội", any(r["doi_tuong"] == ht for r in theo_so["dong"]))
	la("số khác không ra", len(lech_so["dong"]), 0)
	la("API màn gọi thân không giới hạn bản ghi", goi, [(("Mở", "", "hom_nay", ""), {})])
	dung("đếm đủ bốn trạng thái", [x["t"] for x in kq["dem_tt"]] == list(T.TRANG_THAI))


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 818",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		_DA_TAO.append(("User", u.name))
	return email


@ca("818 Codex P1: Sales chỉ thấy cơ hội của mình; Sales khác không đọc được qua API chuẩn hay màn Hôm nay (hai tài khoản thật)")
def _hai_sales():
	a = _nguoi("kiem-818-sales-a@example.test", ["Sales User"])
	b = _nguoi("kiem-818-sales-b@example.test", ["Sales User"])
	ht = _ht(_khach())
	gh = {"hoi_thoai": [ht], "form": [], "don_web": [], "co_hoi": None}
	with patch.object(C, "_cai_dat", _cd):
		C.quet(gh)
	chi = [d.name for d in _cua_ca(gh | {"form": []})]
	la("ca có một cơ hội", len(chi), 1)
	frappe.db.set_value(C.DT, chi[0], "sales", a, update_modified=False)
	cu = frappe.session.user
	kq = {}
	try:
		for ten, u in (("a", a), ("b", b)):
			frappe.set_user(u)
			kq[ten + "_quyen"] = frappe.has_permission(C.DT, "read", doc=chi[0])
			try:
				kq[ten + "_ds"] = len(frappe.get_list(C.DT, filters={"name": chi[0]}, fields=["name", "sdt"]))
			except frappe.PermissionError:
				kq[ten + "_ds"] = "chặn"
			try:
				frappe.get_doc(C.DT, chi[0]).check_permission("read")
				kq[ten + "_doc"] = "đọc được"
			except frappe.PermissionError:
				kq[ten + "_doc"] = "chặn"
			with patch.object(C, "_cai_dat", _cd):
				kq[ten + "_man"] = [r["name"] for r in C._hom_nay(khoang="hom_nay", chi=chi)["dong"]]
			if ten == "b":
				try:
					C.xu_ly(chi[0], "Khách chưa mua")
					kq["b_xu_ly"] = "được"
				except frappe.PermissionError:
					kq["b_xu_ly"] = "chặn"
	finally:
		frappe.set_user(cu)
	la("Sales khác: API chuẩn không đọc được", (kq["b_quyen"], kq["b_ds"] in (0, "chặn"), kq["b_doc"]), (False, True, "chặn"))
	la("Sales khác: màn Hôm nay không thấy", kq["b_man"], [])
	la("Sales khác: không xử lý được", kq["b_xu_ly"], "chặn")
	la("Sales được gán: thấy trên màn Hôm nay", kq["a_man"], chi)
	la("Sales được gán cũng chỉ đọc qua màn, không qua API chuẩn", (kq["a_quyen"], kq["a_doc"]), (False, "chặn"))


def _tin(ht, chu, luc, chieu="Ra"):
	return _luu(frappe.get_doc({"doctype": "Vagabond Tin Nhan", "hoi_thoai": ht, "chieu": chieu, "loai": "Chữ", "nguon": "Trang hoặc Pancake" if chieu == "Ra" else "Khách",
		"noi_dung": chu, "luc": luc, "ma_tin": "kiem1214-" + frappe.generate_hash(length=12)}))


@ca("v1214 cơ hội: khách đã trả tiền trước khi im, đã có đơn ở đúng hội thoại, hay quá giờ kênh cho nhắn thì không mở; việc cũ đang mở cũng tự đóng")
def _da_xong():
	bg = now_datetime()
	con, tra, don, het, huy, hai, gio, lai = [_ht(_khach()) for _ in range(8)]
	gh = {"hoi_thoai": [con, tra, don, het, huy, hai, gio, lai], "form": [], "don_web": [], "co_hoi": None}

	def dung_xong():
		_tin(con, "Tiệm gửi link thông tin thanh toán", add_to_date(bg, hours=-6, minutes=-5))
		_tin(tra, "Tiệm gửi link thông tin thanh toán", add_to_date(bg, hours=-6, minutes=-9))
		_tin(tra, "Tiệm đã nhận được thanh toán, cảm ơn Quý khách", add_to_date(bg, hours=-6, minutes=-5))
		_luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": don, "trang_thai": "Đã lên đơn", "gui_luc": add_to_date(bg, hours=-6, minutes=-5)}))
		# Phiếu đặt không còn (huỷ, xoá ở Desk) mà huy_luc chưa kịp ghi: hop_thu_don.da_huy coi là đã huỷ.
		h = _luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": huy, "trang_thai": "Đã lên đơn", "gui_luc": add_to_date(bg, hours=-6, minutes=-5)}))
		frappe.db.set_value("Vagabond Don Hop Thu", h.name, "phieu_dat", "KIEM1214-KHONG-CO", update_modified=False)
		# Lần đầu đã trả, rồi khách hỏi mua thêm và im.
		_tin(hai, "Tiệm đã nhận được thanh toán, cảm ơn Quý khách", add_to_date(bg, hours=-9))
		_tin(hai, "Mình muốn đặt thêm một bánh", add_to_date(bg, hours=-7), "Vào")
		# Đã trả rồi hỏi giờ giao: vẫn là đã mua. Đã trả rồi nhờ đặt lại: lần mua mới (rà #1232).
		for h, cau in ((gio, "Còn bao nhiêu phút nữa bánh tới?"), (lai, "Cho mình đặt lại y như hôm qua nhé")):
			_tin(h, "Tiệm đã nhận được thanh toán, cảm ơn Quý khách", add_to_date(bg, hours=-9))
			_tin(h, cau, add_to_date(bg, hours=-7), "Vào")
		frappe.db.set_value(C.DT_HT, het, {"kenh": "facebook", "khach_nhan_cuoi": add_to_date(bg, hours=-25)}, update_modified=False)
		# Hook của tin và đơn có thể dời mốc tin cuối của hội thoại: đặt lại đúng mốc của ca.
		for h in gh["hoi_thoai"]:
			frappe.db.set_value(C.DT_HT, h, {"tin_cuoi_luc": moc[h], "tin_cuoi_chieu": "Ra", "giai_doan": "Thanh toán", "luu_tru": 0, "loai_chat": ""}, update_modified=False)
			if h != het:
				frappe.db.set_value(C.DT_HT, h, "khach_nhan_cuoi", add_to_date(bg, hours=-7), update_modified=False)

	moc = {h: frappe.db.get_value(C.DT_HT, h, "tin_cuoi_luc") for h in gh["hoi_thoai"]}
	with patch.object(C, "_cai_dat", _cd):
		C.quet(gh)
		viec = [d.name for d in _cua_ca(gh)]
		la("chưa có tín hiệu nào: mở đủ tám việc", len(viec), 8)
		dung_xong()
		C.quet(dict(gh, co_hoi=viec))
		kq = {d.doi_tuong: (d.trang_thai, d.ket_qua) for d in _cua_ca(gh)}
		la("mới gửi link, còn giờ nhắn: giữ", kq[con][0], T.MO)
		la("đã trả tiền", kq[tra], (T.TU_DONG, "Khách đã mua"))
		la("đã có đơn", kq[don], (T.TU_DONG, "Khách đã mua"))
		la("đơn đã huỷ ở chứng từ nguồn: giữ", kq[huy][0], T.MO)
		la("khách mua lần hai: giữ", kq[hai][0], T.MO)
		la("đã trả, hỏi giờ giao", kq[gio], (T.TU_DONG, "Khách đã mua"))
		la("nhờ đặt lại: giữ", kq[lai][0], T.MO)
		la("quá giờ nhắn", kq[het], (T.TU_DONG, "Hết điều kiện: quá giờ kênh chat cho nhắn lại"))
		# Khách như vậy ngay từ đầu thì không mở việc nào.
		# Doctype chặn xoá qua bản ghi; đây chỉ là việc ca này vừa dựng nên gỡ thẳng ở bảng.
		frappe.db.delete(C.DT, {"name": ["in", viec]})
		C.quet(gh)
		la("quét lại từ đầu: chỉ bốn khách còn dở", sorted(d.doi_tuong for d in _cua_ca(gh)), sorted([con, huy, hai, lai]))


@ca("v1214 bản tin phát hành: đọc được giờ bản đang chạy lên site từ Patch Log thật")
def _tuoi():
	from vagabond import zalo_phat_hanh as Z

	ban = Z._ban_site()
	co = bool(frappe.db.sql("select name from `tabPatch Log` where patch like %s limit 1", "%#v" + str(ban)))
	tuoi = Z._tuoi_ban(ban)
	la("có dòng Patch Log thì ra tuổi", tuoi is not None, co)
	dung("số ngày lùi nằm trong khoảng", 0 < Z.lui_tu_deploy(tuoi) <= Z.LUI_NGAY)
