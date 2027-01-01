# -*- coding: utf-8 -*-
"""Bench v1222: tin hẹn gửi từ Zalo của giám đốc chạy THẬT trên Frappe và MariaDB: bảng mới, quyền, mã hoá, duyệt, tự gửi cho chat nhân viên, gửi đúng một lần.
Người dùng, trang, tin đều do ca tạo; Cài đặt đọc ghi ở bản riêng; Pancake là giả, không gọi ra ngoài."""

import json
import time
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import zalo_gd as Z, zalo_gd_hen as H, zalo_gd_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la


def _nguoi(ten, *vai):
	u = frappe.get_doc({"doctype": "User", "email": "kt1222-%s@example.test" % frappe.generate_hash(length=8), "first_name": ten, "enabled": 1,
		"send_welcome_email": 0, "roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	_DA_TAO.append(("User", u.name))
	return u.name


def _thu(ham):
	try:
		ham()
		return "qua"
	except frappe.PermissionError:
		return "chan"
	except Exception as e:  # noqa: BLE001
		return "%s: %s" % (type(e).__name__, str(e)[:160])


@ca("1222 tin hẹn Zalo giám đốc: vai soạn chỉ thêm bản chờ duyệt, chủ duyệt mới gửi, đúng giờ, đúng một lần; bảng chỉ có bản mã")
def _():
	bay = int(time.time())
	trang, bi_mat = "pzl_6%d" % bay, "noi dung gia rieng"
	chu, may, qt = _nguoi("Giám Đốc Giả", "Giám đốc"), _nguoi("Máy Soạn Giả", H.VAI_SOAN), _nguoi("Quản Trị Giả", "System Manager", "Giám đốc")
	hoi = {"id": "pzl_u_%s_%d1" % (trang[4:], bay), "type": "INBOX", "updated_at": "2026-01-01T00:00:00", "customers": [],
		"from": {"id": "pzl_u_%d1" % bay, "name": "Người Nhận Giả", "is_group": False}}
	gui = []

	def goi(pt, duong, tok, params=None, than=None, phien="v1", tep=None):
		if pt == "POST":
			gui.append((frappe.db.get_value(H.DT, ma, "trang_thai"), hoi["id"] in duong, than["message"]))
			return {"id": "x"}
		return {"conversations": [hoi]} if duong.endswith("/conversations") else {"messages": []}

	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(Z.PT, "_goi", goi), patch.object(Z, "_khong_trung_chat_khach", lambda t: None), patch("vagabond.thong_bao.gui", lambda *a, **k: None):
		try:
			d = frappe.get_doc(Z.DT)
			d.name = ban_do[Z.DT]
			d.update_single(d.get_valid_dict())
			frappe.set_user(chu)
			khong_nem("khai và bật", lambda: Z.luu(trang, "ma-gia-1222", 1))
			c = Z._cd()
			frappe.set_user(may)
			hen = str(add_to_date(now_datetime(), minutes=30))[:16]
			ma = (khong_nem("máy soạn thêm", lambda: H.them("Người Nhận Giả", bi_mat + "\n\nđoạn hai", hen)) or {}).get("ma")
			la("thêm lại không thành hai", (H.them("Người Nhận Giả", bi_mat + "\n\nđoạn hai", hen).get("ma"), frappe.db.count(H.DT, {"chu": chu})), (ma, 1))
			for viec, ham in (("khung", H.khung), ("duyệt", lambda: H.duyet("[]")), ("bỏ", lambda: H.bo(ma)), ("đọc dòng", lambda: frappe.get_doc(H.DT, ma).check_permission("read"))):
				la("máy soạn %s" % viec, _thu(ham), "chan")
			frappe.set_user(qt)
			for viec, ham in (("thêm", lambda: H.them("A", "b", hen)), ("duyệt", lambda: H.duyet("[]")), ("Desk", lambda: frappe.get_list(H.DT, limit_page_length=1))):
				la("quản trị %s" % viec, _thu(ham), "chan")
			tho = json.dumps(frappe.db.sql("select * from `tab%s` where name = %%s" % H.DT, ma, as_dict=True), ensure_ascii=False, default=str)
			la("bảng không có chữ trần", (len(tho) > 100, bi_mat in tho, "Người Nhận" in tho), (True, False, False))

			frappe.set_user("Administrator")
			with patch.object(H, "now_datetime", lambda: add_to_date(now_datetime(), minutes=31)):
				la("chưa duyệt thì không gửi", (H.gui_den_gio(c), gui), (0, []))
			frappe.set_user(chu)
			k = (khong_nem("khung chat", H.khung) or {}).get("ds") or [{}]
			la("một khung", [x.get("ten") for x in k], ["Người Nhận Giả"])
			m = khong_nem("duyệt", lambda: H.duyet(json.dumps([{"ma": ma, "k": k[0].get("k"), "chu": bi_mat + "\n\nđoạn sửa", "hen": hen.replace(" ", "T")}]))) or {}
			la("đã duyệt", [(x["tt"], x["ten"], x["hen"]) for x in m.get("hen") or []], [(T.DA_DUYET, "Người Nhận Giả", hen)])
			frappe.set_user("Administrator")
			la("chưa tới giờ", (H.gui_den_gio(c), gui), (0, []))
			with patch.object(H, "now_datetime", lambda: add_to_date(now_datetime(), minutes=31)):
				la("tới giờ", H.gui_den_gio(c), 1)
				la("lượt sau", H.gui_den_gio(c), 0)
			la("đúng chữ đã duyệt, đúng khung, đã ghi Đang gửi, một lần", gui, [(T.DANG_GUI, True, bi_mat), (T.DANG_GUI, True, "đoạn sửa")])
			la("xong thì xoá nội dung", tuple(frappe.db.get_value(H.DT, ma, ["trang_thai", "kin"])), (T.XONG, ""))

			# Tự gửi: chủ chọn chat nhân viên, máy soạn đưa tin vào là đi, không ai duyệt; bỏ chọn thì về chờ duyệt.
			ban_ngay = now_datetime().replace(hour=10, minute=0, second=0, microsecond=0)
			with patch.object(H, "now_datetime", lambda: ban_ngay), patch.object(Z, "now_datetime", lambda: ban_ngay):
				frappe.set_user(may)
				la("máy soạn không chọn được nhân viên", _thu(lambda: H.luu_nhan_vien("[]")), "chan")
				la("chưa chọn thì chờ duyệt", H.them("Người Nhận Giả", "chua chon").get("tt"), T.CHO_DUYET)
				frappe.set_user(chu)
				la("chủ chọn", (khong_nem("chọn", lambda: H.luu_nhan_vien(json.dumps([k[0].get("k")]))) or {}).get("nv"), 1)
				dung("danh sách đã mã hoá", str(frappe.db.get_single_value(Z.DT, "nhan_vien") or "").startswith("vgbmh1:"))
				frappe.set_user(may)
				la("chạm tiền thì chờ duyệt", H.them("Người Nhận Giả", "mua thêm 500k giấy").get("tt"), T.CHO_DUYET)
				r = khong_nem("tin tự gửi", lambda: H.them("Người Nhận Giả", "app mới lên")) or {}
				ma = r.get("ma")
				la("xếp gửi ngay", r.get("tt"), T.DA_DUYET)
				frappe.set_user("Administrator")
				gui.clear()
				la("đi một lần", (H.gui_den_gio(Z._cd()), H.gui_den_gio(Z._cd()), gui), (1, 0, [(T.DANG_GUI, True, "app mới lên")]))
				frappe.set_user(may)
				ma = H.them("Người Nhận Giả", "tin sau").get("ma")
				# Một cuộc nhân viên đang hỏi: máy soạn đọc được, trả lời thì lượt sau mới gửi.
				kc = k[0].get("k")
				d = frappe.get_doc({"doctype": Z.DT_TIN, "chu": chu, "trang_thai": T.CHO_DUYET, "muc": T.TRA_LOI, "tin_cuoi": "dau-gia", "luc": ban_ngay, "cho_tu": ban_ngay,
					"kin": Z._dong({"ma": hoi["id"], "ten": "Người Nhận Giả", "tin": [{"ma": "m", "ra": 0, "ai": "A", "chu": "Túi giấy còn không", "ms": 1}]}, chu)})
				d.flags.vgb_zalo_gd = True
				d.insert(ignore_permissions=True, set_name=kc)
				la("đọc câu hỏi", [(x["ma"] == kc, x["tin"]) for x in khong_nem("câu hỏi", H.cau_hoi) or []], [(True, [{"ai": "A", "chu": "Túi giấy còn không"}])])
				r = khong_nem("tổng hợp", H.tong_hop) or {}
				la("tổng hợp trên bảng thật", ([x["chu"] for x in r.get("da_gui") or []], [x["ma"] for x in r.get("cho") or []], r.get("giam_doc"), r.get("ngoai")), (["app mới lên"], [kc], [], 0))
				khong_nem("trả lời", lambda: H.tra_loi(kc, "dau-gia", "Còn ở Kho tổng"))
				frappe.set_user("Administrator")
				gui.clear()
				with patch.object(Z, "_con_dung", lambda *a: True):
					la("tự trả lời một lần", (Z._tu_gui(Z._cd()), Z._tu_gui(Z._cd()), [g[2] for g in gui]), (1, 0, ["Còn ở Kho tổng"]))
				frappe.set_user(chu)
				la("chủ xem lại", [x["chu"] for x in (khong_nem("màn", Z.cho_man) or {}).get("da_gui") or []], ["Còn ở Kho tổng", "app mới lên"])
				khong_nem("bỏ chọn", lambda: H.luu_nhan_vien("[]"))
				frappe.set_user("Administrator")
				gui.clear()
				la("bỏ chọn rồi thì về chờ duyệt", (H.gui_den_gio(Z._cd()), gui, frappe.db.get_value(H.DT, ma, "trang_thai")), (0, [], T.CHO_DUYET))
			dung("nhớ người nhận, đã mã hoá", str(frappe.db.get_single_value(Z.DT, "danh_ba") or "").startswith("vgbmh1:"))
		finally:
			frappe.set_user("Administrator")
			frappe.db.delete(H.DT, {"chu": chu})
			frappe.db.delete(Z.DT_TIN, {"chu": chu})
			frappe.db.sql("delete from `__Auth` where doctype = %s and name = %s and name != %s", (Z.DT, ban_do[Z.DT], Z.DT))


@ca("1222 người giám đốc gọi là chị: ô mới có thật, lưu bản mã, đọc lại được, xưng lại anh thì bỏ, đổi số giữa chừng thì không ghi")
def _():
	trang = "pzl_7%d" % int(time.time())
	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		d = frappe.get_doc(Z.DT)
		d.name = ban_do[Z.DT]
		d.update_single(dict(d.get_valid_dict(), chu="kt1222@example.test", trang=trang, goi_chi=""))
		c = Z._cd()
		khong_nem("học", lambda: Z._hoc_goi(c, "Người Giả", [{"ra": 1, "chu": "Nhờ chị kiểm phiếu"}]))
		tho = frappe.db.get_single_value(Z.DT, "goi_chi", cache=False) or ""
		la("lưu bản mã", (len(tho) > 20, "người giả" in tho.lower()), (True, False))
		la("đọc lại", Z.goi_chi(Z._cd()), {"người giả": 1})
		cu = Z._cd()
		cu.trang = "pzl_1"
		Z._hoc_goi(cu, "Người Khác", [{"ra": 1, "chu": "Chị ơi"}])
		la("đã đổi số thì không ghi", Z.goi_chi(Z._cd()), {"người giả": 1})
		Z._hoc_goi(Z._cd(), "Người Giả", [{"ra": 1, "chu": "Báo anh nhé"}])
		la("xưng lại anh thì bỏ", Z.goi_chi(Z._cd()), {})


@ca("v1324 link phiếu: loại chứng từ trong bảng có thật; mã không có phiếu thật thì không có link")
def _():
	for tien_to, (loai, _man) in T.MAN_PHIEU.items():
		dung("%s: %s" % (tien_to, loai), frappe.db.exists("DocType", loai))
		la("%s: mã không có thật" % tien_to, Z._lien_ket([{"chu": "Phiếu %s-990101-999999 sao rồi" % tien_to}]), {})


@ca("1351 chat có chữ VGB chưa chọn: đọc thật vào bảng, tổng hợp có nguyên văn, vai soạn không gửi vào được; bản vá lùi mốc thì đọc lại được tin bản cũ đã bỏ")
def _():
	from vagabond.patches import v1351_zalo_gd_doc_lai as va

	bay = int(time.time())
	trang = "pzl_6%d" % bay
	chu, may = _nguoi("Giám Đốc Giả", "Giám đốc"), _nguoi("Máy Soạn Giả", H.VAI_SOAN)
	gio = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(bay + 5))
	hoi = {"id": "pzl_u_%s_%d1" % (trang[4:], bay), "type": "INBOX", "updated_at": gio, "customers": [], "from": {"id": "pzl_u_%d1" % bay, "name": "Đối tác giả VGB", "is_group": False}}
	tin = [{"id": "m%d" % bay, "type": "INBOX", "original_message": "cau gia chua dap", "from": hoi["from"], "inserted_at": gio}]
	gui = []

	def goi(pt, duong, tok, params=None, than=None, phien="v1", tep=None):
		if pt == "POST":
			gui.append(than)
			return {"id": "x"}
		return {"conversations": [hoi]} if duong.endswith("/conversations") else {"messages": tin}

	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(Z.PT, "_goi", goi), patch.object(Z, "_khong_trung_chat_khach", lambda t: None):
		try:
			d = frappe.get_doc(Z.DT)
			d.name = ban_do[Z.DT]
			d.update_single(d.get_valid_dict())
			frappe.set_user(chu)
			khong_nem("khai và bật", lambda: Z.luu(trang, "ma-gia-1351", 1))
			frappe.set_user("Administrator")
			la("đọc một cuộc", khong_nem("đọc", lambda: Z._doc(Z._cd())), 1)
			xem = lambda: [(x["ten"], x["tu_dap"], [t["chu"] for t in x["tin"]]) for x in (khong_nem("tổng hợp", H.tong_hop) or {}).get("chua_tra_loi") or []]  # noqa: E731
			mong = [("Đối tác giả VGB", 0, ["cau gia chua dap"])]
			k = frappe.db.get_value(Z.DT_TIN, {"chu": chu})
			frappe.set_user(may)
			la("nguyên văn", xem(), mong)
			la("trả lời bị chặn", _thu(lambda: H.tra_loi(k, frappe.db.get_value(Z.DT_TIN, k, "tin_cuoi"), "Em mở màn Kiểm bánh")).split(":")[0], "ValidationError")
			frappe.set_user("Administrator")
			frappe.db.set_value(Z.DT_TIN, k, {"trang_thai": T.XONG, "muc": "", "kin": ""})
			frappe.db.set_single_value(Z.DT, "moc", bay + 99)
			khong_nem("bản vá", va.execute)
			la("mốc đã lùi", frappe.utils.cint(frappe.db.get_single_value(Z.DT, "moc", cache=False)), 0)
			frappe.cache().delete_value("%s:%s" % (Z.KHOA_DOC, k))
			khong_nem("đọc lại", lambda: Z._doc(Z._cd()))
			la("trạng thái", frappe.db.get_value(Z.DT_TIN, k, "trang_thai"), T.CHUA_DAP)
			frappe.set_user(may)
			la("tin cũ hiện lại", (xem(), gui), (mong, []))
		finally:
			frappe.set_user("Administrator")
			frappe.db.delete(Z.DT_TIN, {"chu": chu})
			frappe.db.sql("delete from `__Auth` where doctype = %s and name = %s and name != %s", (Z.DT, ban_do[Z.DT], Z.DT))
