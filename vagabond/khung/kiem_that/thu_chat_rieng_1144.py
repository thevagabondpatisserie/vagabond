# -*- coding: utf-8 -*-
"""Bench v1144: Zalo riêng chỉ chủ số Zalo xem được, chạy THẬT trên Frappe và MariaDB: hook quyền, bảng, mã hoá, cửa màn chat.
Người dùng, khách, trang, tin đều do ca tạo; Cài đặt đọc ghi ở bản riêng; không gọi ra ngoài."""

import json
import time
from datetime import timedelta
from unittest.mock import patch

import frappe

from vagabond import chat_rieng as R, chuong_chat, hop_thu_khach as H, khach_cho, pancake_tin as pt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la


def _nguoi(ten, *vai):
	u = frappe.get_doc({"doctype": "User", "email": "kt1144-%s@example.test" % frappe.generate_hash(length=8), "first_name": ten, "enabled": 1,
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


def _dong(dt, loc):
	return json.dumps(frappe.db.sql("select * from `tab%s` where %s = %%s" % (dt, loc[0]), loc[1], as_dict=True), ensure_ascii=False, default=str)


def _khoa_that():
	return frappe.db.sql("select fieldname, password from `__Auth` where doctype = %s and name = %s order by fieldname", (H.DT_CD, H.DT_CD))


@ca("1144 Zalo riêng: chủ đọc, trả lời được; quản trị hệ thống không thấy ở màn chat, danh sách Desk, API; bảng chỉ có bản mã; không đổi chủ được")
def _():
	bay = int(time.time())
	# Chỉ chữ cái: mã băm có lúc toàn chữ số, lưới chặn số tài khoản không cho gửi nên ca đỏ ngẫu nhiên (bench #1151).
	trang, bi_mat = "pzl_6%d" % bay, "chuyen rieng gia %s" % frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijklmnop"))
	giay = lambda g: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))  # noqa: E731
	chu, qt = _nguoi("Chủ Zalo Giả", "Sales User"), _nguoi("Quản Trị Giả", "System Manager", "Sales Manager", "Sales User")
	ma = "%d1" % bay
	hoi = {"id": "pzl_u_%s_%s" % (trang[4:], ma), "type": "INBOX", "updated_at": giay(bay - 5), "customers": [],
		"from": {"id": "pzl_u_" + ma, "name": "Khách Riêng Giả", "is_group": False, "phone_number": "", "avatar_url": ""}}
	tin = [{"id": "r%d-1" % bay, "type": "INBOX", "original_message": bi_mat, "from": hoi["from"], "inserted_at": giay(bay - 5)}]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		return {"conversations": [hoi]} if duong.endswith("/conversations") else {"messages": list(tin)}

	def quet():
		return pt._quet_kenh(H.cd(), R.RIENG, time.monotonic() + 20)

	khoa_truoc = _khoa_that()
	with nen.singles_rieng(H.DT_CD) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi), \
			patch.object(H, "KHOA_TIN_KHACH", "kt1197:%d" % bay):
		try:
			# Ô khoá nằm ở bảng __Auth theo TÊN của Cài đặt. Lưu sẵn bản riêng mang tên giả thì ca không ghi, không xoá khoá thật.
			d = frappe.get_doc(H.DT_CD)
			d.name = ban_do[H.DT_CD]
			d.update_single(d.get_valid_dict())
			la("Cài đặt của ca mang tên giả", H.cd().name, ban_do[H.DT_CD])
			frappe.set_user(qt)
			khai = {"bat": 1, "zcr_nhan": 1, "zcr_gui": 1, "pc_zcr_trang": trang, "pc_zcr_ma": "ma-gia-1144"}
			dung("chưa chọn chủ thì không bật được", _thu(lambda: H.luu_ket_noi(json.dumps(khai))) not in ("qua", "chan"))
			frappe.clear_document_cache(H.DT_CD)
			kn = khong_nem("quản trị khai kênh", lambda: H.luu_ket_noi(json.dumps(dict(khai, zcr_chu=chu)))) or {}
			la("trả về không có mã", ("ma-gia-1144" in json.dumps(kn, default=str), (kn.get("rieng") or {}).get("chu")), (False, chu))
			kin = frappe.get_doc(H.DT_CD).get_password("pc_zcr_ma")
			la("ô mã chỉ có bản mã, máy vẫn đọc được", (kin.startswith(R.DAU), "ma-gia-1144" in kin, H._khoa_cd(H.cd(), "pc_zcr_ma")), (True, False, "ma-gia-1144"))
			frappe.db.set_single_value(H.DT_CD, "pc_zcr_tu", bay - 100, update_modified=False)
			frappe.db.set_single_value(H.DT_CD, "pc_zcr_moc", 0, update_modified=False)

			frappe.set_user("Administrator")
			la("một tin vào", khong_nem("quét", quet), 1)
			ht = frappe.db.get_value(H.DT_HT, {"ma_kenh": trang}, "name")
			ma_tin = frappe.db.get_value(H.DT_TIN, {"hoi_thoai": ht}, "name")
			la("bảng: đúng chủ, không có chữ của khách", (frappe.db.get_value(H.DT_HT, ht, "chu_rieng"), bi_mat in _dong(H.DT_HT, ("name", ht)), bi_mat in _dong(H.DT_TIN, ("hoi_thoai", ht))), (chu, False, False))

			# v1197 tiếng chuông trong app: tin của Zalo riêng chỉ máy của chủ nghe.
			def nghe(ai):
				frappe.set_user(ai)
				r = H.nhip()
				return bool(r["k"]), bool(r["kr"])
			la("chưa commit: chưa ai nghe", [nghe(x) for x in (chu, qt)], [(False, False)] * 2)
			frappe.db.after_commit.run()
			la("commit xong: chỉ chủ nghe", [nghe(x) for x in (chu, qt)], [(False, True), (False, False)])
			frappe.cache().delete_value("kt1197:%d:%s" % (bay, chu))

			frappe.set_user(chu)
			ds = khong_nem("danh sách của chủ", lambda: H.danh_sach(so_ngay=0, kenh=R.RIENG)) or {}
			la("chủ thấy, đọc được câu cuối", [(x["name"], x["tin_cuoi"]) for x in ds.get("ds") or []], [(ht, bi_mat)])
			la("chủ mở đọc được", [x["noi_dung"] for x in (khong_nem("mở", lambda: H.mo(ht)) or {}).get("tin") or []], [bi_mat])
			khong_nem("ghi chú", lambda: H.ghi_chu(ht, "ghi chú " + bi_mat))
			with patch.object(H, "_gui_kenh", lambda h, chu_, msg=None: "r%d-2" % bay):
				la("chủ trả lời", (khong_nem("gửi", lambda: H.gui(ht, "trả lời " + bi_mat, "k1144-%d" % bay)) or {}).get("ok"), 1)
			la("đọc lại đủ", [x["noi_dung"] for x in H.mo(ht)["tin"]], [bi_mat, "trả lời " + bi_mat])
			la("chủ qua API: thấy bản ghi", frappe.get_list(H.DT_HT, filters={"name": ht}, pluck="name"), [ht] if frappe.has_permission(H.DT_HT, "read") else [])

			frappe.set_user(qt)
			dung("quản trị không thấy trong danh sách", ht not in json.dumps(H.danh_sach(so_ngay=0), default=str))
			la("lọc thẳng kênh riêng", H.danh_sach(so_ngay=0, kenh=R.RIENG)["ds"], [])
			for ten, ham in (("mở", lambda: H.mo(ht)), ("thông tin", lambda: H.thong_tin(ht)), ("gửi", lambda: H.gui(ht, "chào", "kx-%d" % bay)), ("ghi chú", lambda: H.ghi_chu(ht, "x")),
					("đổi Sales", lambda: H.doi_sales(ht, qt)), ("cất", lambda: H.luu_tru(ht, 1)), ("API đọc hội thoại", lambda: frappe.get_doc(H.DT_HT, ht).check_permission("read")),
					("API đọc tin", lambda: frappe.get_doc(H.DT_TIN, ma_tin).check_permission("read")), ("API sửa", lambda: frappe.get_doc(H.DT_HT, ht).check_permission("write"))):
				la("quản trị %s" % ten, _thu(ham), "chan")
			la("danh sách Desk", (frappe.get_list(H.DT_HT, filters={"name": ht}, pluck="name"), frappe.get_list(H.DT_TIN, filters={"hoi_thoai": ht}, pluck="name")), ([], []))

			ro = frappe.utils.now_datetime() + timedelta(minutes=5)
			la("chuông chung không đếm chat riêng, chuông riêng đếm đúng chủ", (chuong_chat._cho_tu(ro, [ht]), chuong_chat._cho_tu(ro, [ht], chu_rieng=qt)), ([], []))
			frappe.db.set_value(H.DT_HT, ht, {"cho_tra_loi": 1, "so_chua_doc": 1}, update_modified=False)
			frappe.db.sql("update `tabVagabond Tin Nhan` set luc = %s where hoi_thoai = %s and chieu = 'Ra'", ("2000-01-01", ht))
			la("có tin chờ", [len(chuong_chat._cho_tu(ro, [ht], chu_rieng=x)) for x in (chu, qt, None)], [1, 0, 0])

			def viec():
				return khach_cho.dem_khac(H.cd(), frappe.utils.now_datetime(), ["khong"], chi=[ht]), [x["name"] for x in H.giai_doan(kenh=R.RIENG)["can_lam"]]
			la("quản trị: nút Khách chờ, Cần làm hôm nay không có chat riêng", viec(), (0, []))
			frappe.set_user(chu)
			la("chủ: nút Khách chờ, Cần làm hôm nay có chat của mình", viec(), (1, [ht]))
			frappe.set_user(qt)

			def doi_chu():
				d = frappe.get_doc(H.DT_HT, ht)
				d.chu_rieng = qt
				d.save(ignore_permissions=True)
			la("giành hội thoại", _thu(doi_chu), "chan")
			la("giành cả kênh", _thu(lambda: H.luu_ket_noi(json.dumps({"zcr_chu": qt}))), "chan")
			frappe.clear_document_cache(H.DT_CD)

			frappe.set_user("Administrator")
			tin.insert(0, {"id": "r%d-2" % bay, "type": "INBOX", "original_message": "trả lời " + bi_mat, "from": {"id": trang}, "inserted_at": giay(bay + 1)})
			hoi["updated_at"] = giay(bay + 1)
			khong_nem("quét lại", quet)
			la("tin vọng không ghi thêm dòng", frappe.db.count(H.DT_TIN, {"hoi_thoai": ht, "chieu": "Ra"}), 1)
			la("bảng vẫn chỉ có bản mã", bi_mat in _dong(H.DT_HT, ("name", ht)) + _dong(H.DT_TIN, ("hoi_thoai", ht)), False)
			la("nhật ký lỗi, nhật ký sửa không có chữ của khách", (frappe.db.count("Error Log", {"error": ["like", "%" + bi_mat + "%"]}),
				frappe.db.count("Version", {"data": ["like", "%" + bi_mat + "%"]}), frappe.db.count("Comment", {"content": ["like", "%" + bi_mat + "%"]})), (0, 0, 0))
			la("khoá thật giữ nguyên", _khoa_that(), khoa_truoc)
		finally:
			frappe.set_user("Administrator")
	frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, hoi["id"]))
