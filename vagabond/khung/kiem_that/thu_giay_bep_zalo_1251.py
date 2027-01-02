# -*- coding: utf-8 -*-
"""Bench v1251: giấy bếp lấy từ nhóm Zalo, chạy THẬT trên Frappe và MariaDB: bảng mới, trường mã hoá, tệp ảnh riêng tư, quyền xem ảnh, Sales ghi BTP
theo tờ có thật, đánh dấu đã ghi, dọn sau 14 ngày. Người, nhóm, tin, mã bánh đều do ca tạo; Cài đặt ở bản riêng; Pancake và AI là giả."""

import io
import json
import time
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, getdate, now_datetime

from vagabond import giay_bep_so_banh as G, giay_bep_zalo as Q, zalo_gd as Z
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_giay_bep_so_banh_1249 import _btp, _la, btp_rieng, chi_btp
from vagabond.khung.kiem_that.thu_kiem_banh_document import _bang_moi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi


@ca("v1251 thật: nhóm đã chọn thành số chờ ghi ở Kiểm bánh; Sales ghi được BTP theo tờ có thật; người ngoài không mở được ảnh; quá 14 ngày thì xoá")
def _():
	b, goc = _bang_moi()
	ma = goc + "-V1251"
	with btp_rieng(ma):
		_chay(b, goc, ma)


def _chay(b, goc, ma):
	from PIL import Image

	bay = int(time.time())
	b.append("dong", {"ma_hang": goc, "ten_banh": "Bánh thử"})
	b.insert(ignore_permissions=True)
	_DA_TAO.append((b.doctype, b.name))
	frappe.db.set_value("Kiem Banh Dong", b.dong[0].name, {"ma_hang": ma}, update_modified=False)
	ngay = getdate(b.ngay)
	chu, sales, bep, ngoai = _nguoi("chu1251", ["Giám đốc"]), _nguoi("sales1251", ["Sales User"]), _nguoi("bep1251", ["Bếp phó", "Stock User"]), _nguoi("ngoai1251", ["Employee"])
	trang, nhom = "pzl_7%d" % bay, "pzl_g_%d_1" % bay
	chat = {"id": nhom, "type": "INBOX", "updated_at": "2026-01-01T00:00:00", "customers": [], "from": {"id": "pzl_g_%d1" % bay, "name": "Nhóm Bếp Giả", "is_group": True}}
	# Nhóm mới chọn chỉ đọc ảnh từ đầu ngày, nên tin của ca không được rơi sang hôm trước khi chạy ngay sau 0:00.
	luc_tin = time.time() - min(600, (now_datetime() - now_datetime().replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds() / 2)
	tin = {"id": "t%d" % bay, "type": "INBOX", "original_message": "chữ riêng giả", "from": {"id": "pzl_u_1", "name": "Người Giả"},
		"inserted_at": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(luc_tin)), "attachments": [{"type": "photo", "url": "https://anh.example.test/1.jpg"}]}
	goi = lambda pt, duong, tok, params=None, than=None, phien="v1", tep=None: {"conversations": [chat]} if duong.endswith("/conversations") else {"messages": [tin]}  # noqa: E731
	tep = io.BytesIO()
	Image.effect_noise((300, 200), bay % 90 + 5).convert("RGB").save(tep, "JPEG")
	to = [{"loai": "so_lenh", "can_cho": ngay.strftime("%d/%m"), "anh": 1, "dong": [{"stt": 1, "ma": ma, "ten": "Hoa Trà 12", "so": 4, "hong": 1}]},
		{"loai": "can_me", "ngay": None, "ten": "Hoa Trà Mousse", "anh": 1, "dong": [{"stt": 1, "ma": ma, "ten": "Hoa Trà size 12", "so": 19}]}]
	truoc = set(frappe.get_all(Q.DT, pluck="name", limit_page_length=0))
	so = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))  # noqa: E731
	so0 = so()
	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(Z.PT, "_goi", goi), patch.object(Z, "_khong_trung_chat_khach", lambda t: None), patch.object(Q, "_tai", lambda u: tep.getvalue()), \
			patch.object(Q, "_don_cu", lambda *a: None), patch.object(Q, "_banh", lambda: [{"ma": ma, "ten": "Bánh Ổ Hoa Trà, size 12cm"}]), patch.object(G, "_goi_ai", lambda anh, banh: {"to": to}):
		cu = frappe.session.user
		try:
			d = frappe.get_doc(Z.DT)
			d.name = ban_do[Z.DT]
			d.update_single(d.get_valid_dict())
			frappe.set_user(chu)
			khong_nem("khai và bật", lambda: Z.luu(trang, "ma-gia-1251", 1))
			ds = (khong_nem("danh sách nhóm", Q.khung) or {}).get("ds") or []
			la("thấy nhóm", [x["ten"] for x in ds], ["Nhóm Bếp Giả"])
			khong_nem("lưu nhóm", lambda: Q.luu_nhom(json.dumps([x["k"] for x in ds])))
			tho = frappe.db.get_single_value(Z.DT, "giay_nhom", cache=False) or ""
			la("tên nhóm không nằm trần", (len(tho) > 20, "Nhóm Bếp" in tho), (True, False))
			frappe.set_user("Administrator")
			la("một lô", khong_nem("quét", Q._mot_luot), 1)
			la("quét lại không đọc nữa", Q._mot_luot(), 0)
		finally:
			frappe.set_user(cu)
	moi = sorted(set(frappe.get_all(Q.DT, pluck="name", limit_page_length=0)) - truoc)
	for n in moi:
		_DA_TAO.append((Q.DT, n))
		# Bảng của ca ở ngày xa trong tương lai: dời tờ về đúng ngày đó, và coi ngày đó là hôm nay. Tờ thật trên site không lọt vào ca.
		frappe.db.set_value(Q.DT, n, "luc", "%s 10:00:00" % ngay, update_modified=False)
	la("một tờ mới, đọc được", [frappe.db.get_value(Q.DT, n, "trang_thai") for n in moi], [Q.XONG])
	tep_ds = frappe.get_all("File", filters={"attached_to_doctype": Q.DT, "attached_to_name": ["in", moi]}, fields=["name", "is_private", "file_url"], limit_page_length=0)
	la("một ảnh, riêng tư", [x.is_private for x in tep_ds], [1])
	for x in tep_ds:
		_DA_TAO.append(("File", x.name))

	with patch.object(Q, "getdate", lambda x=None: getdate(x) if x else ngay):
		_xem_ghi(ma, ngay, moi, tep_ds, sales, bep, ngoai)
	la("không sinh dòng sổ cái, sổ kho", so(), so0)
	with patch.object(frappe.db, "commit", lambda *a, **k: None):
		Q._don_cu(moi)
		la("chưa tới 14 ngày thì còn", frappe.db.exists(Q.DT, moi[0]), moi[0])
		frappe.db.set_value(Q.DT, moi[0], "luc", add_to_date(now_datetime(), days=-15), update_modified=False)
		Q._don_cu(moi)
	la("quá 14 ngày: hết tờ, hết ảnh", (frappe.db.exists(Q.DT, moi[0]), frappe.db.count("File", {"attached_to_name": moi[0]})), (None, 0))


@ca("v1355 thật: mở tệp PDF quét nhiều trang bằng PyMuPDF: đủ trang, đúng khúc, trang giống nhau ra cùng ảnh, khoá mật khẩu hay quá nhiều trang thì báo lỗi")
def _():
	import pymupdf
	from PIL import Image

	def pdf(n, **k):
		with pymupdf.open() as tl:
			for i in range(n):
				tl.new_page(width=595, height=842).insert_text((50, 80), "To gia %d" % min(i, 7))
			return tl.tobytes(**k)
	b = pdf(9)
	n, dau, _h = Q._trang_pdf(b, 0)
	_n, sau, _h = Q._trang_pdf(b, 6)
	la("số trang, hai khúc", (n, len(dau), len(sau)), (9, 6, 3))
	la("cạnh dài 2200, đọc lại được", max(Image.open(io.BytesIO(Q._nho_lai(dau[0])[0])).size), 2200)
	la("trang 8 và 9 giống hệt, trang 7 khác", (sau[1] == sau[2], sau[0] == sau[1]), (True, False))
	la("không phải PDF", Q._trang_pdf(b"khong phai", 0), (0, [], 0))
	with pymupdf.open(stream=pdf(3), filetype="pdf") as tl:
		cay = tl.xref_get_key(tl.pdf_catalog(), "Pages")[1].split()[0]
		con = tl.xref_get_key(int(cay), "Kids")[1].strip("[]").split("R")
		tl.xref_set_key(int(cay), "Kids", "[null %sR %sR]" % (con[1], con[2]))
		hu = tl.tobytes()
	n, ra, hong = Q._trang_pdf(hu, 0)
	la("trang đầu hỏng: hai trang sau vẫn mở được", (n, len(ra), hong), (3, 2, 1))
	for ten, x in (("mật khẩu", pdf(1, encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="chu-gia", user_pw="mo-gia")), ("quá", pdf(Q.TRANG_TEP + 1))):
		try:
			Q._trang_pdf(x, 0)
			loi = ""
		except ValueError as e:
			loi = str(e)
		dung("báo lỗi %s" % ten, ten in loi)


def _xem_ghi(ma, ngay, moi, tep_ds, sales, bep, ngoai):
	dong = lambda ai: [x for x in _la(ai, lambda: chi_btp(ma, lambda: Q.cho(str(ngay))))["dong"] if x["ma"] == ma]  # noqa: E731
	r = dong(sales)
	dung("Sales thấy Bếp làm, ghi được", any(x["o"] == "sx" and (x["so"], x["hong"], x["duoc"]) == (4, 1, 1) for x in r))
	la("đọc không ghi gì", _btp(ma), 10)
	dung("người ngoài không xem số", str(_la(ngoai, lambda: Q.cho(str(ngay)))).startswith("CHẶN"))
	dung("người ngoài không mở ảnh", str(_la(ngoai, lambda: Q.anh(moi[0], 1))).startswith("CHẶN"))
	dung("người ngoài không mở thẳng tệp", not _la(ngoai, lambda: frappe.get_doc("File", tep_ds[0].name).has_permission("read")))
	_la(bep, lambda: Q.anh(moi[0], 1))
	dung("Bếp mở được ảnh", (frappe.local.response.get("filecontent") or b"")[:2] == b"\xff\xd8")
	for k in ("filename", "filecontent", "type", "display_content_as"):
		frappe.local.response.pop(k, None)

	me = [x for x in r if x["o"] == "btp"]
	la("phiếu cân mẻ, Sales ghi được", [(x["so"], x["duoc"], x["phieu"]) for x in me], [(19, 1, moi)])
	gui = [dict(x, hien=x.get("hien") or 0) for x in r if x["o"] == "sx"] + me
	dung("bịa tờ thì chặn trọn", str(_la(sales, lambda: G.ghi(str(ngay), json.dumps([dict(x, phieu=["khong-co-to"]) for x in gui])))).startswith("CHẶN"))
	la("chặn thì giữ nguyên", _btp(ma), 10)
	la("Sales ghi cả hai", _la(sales, lambda: G.ghi(str(ngay), json.dumps(gui))), {"xong": 2, "bo": []})
	la("vỏ 10 trừ 5 cộng 19", _btp(ma), 24)
	la("ghi rồi thì thôi hiện", dong(sales), [])
