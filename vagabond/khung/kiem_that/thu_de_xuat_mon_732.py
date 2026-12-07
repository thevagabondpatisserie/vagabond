"""v732 Đề xuất món mới: ca tích hợp THẬT trên ERPNext (Codex #672 P1).

Tầng khung chốt phép thuần (gợi ý giá, quyền nút, tin Zalo). Tầng này hỏi điều
bản giả không trả lời được: cổng quyền phía máy chủ với tài khoản thật (người
đề xuất, người khác, Kế toán, khách vãng lai), và lượt Duyệt và tạo mã có tạo
đúng Item trên ERPNext với nhóm, giá, ảnh, rồi đổi trạng thái phiếu.

Dữ liệu giả: tài khoản, nhóm món, tiền tố, tên món đều mang mã ngẫu nhiên của
ca. Tin Zalo thay bằng hàm ghi lại (không gửi ra ngoài). Điểm lưu của nen.py
lùi mọi thứ ca tạo; ca chốt thêm bản ghi thật (phiếu đề xuất, mã hàng) giữ
nguyên số lượng.
"""

import json
import random
import string
import unittest.mock as um

import frappe

from vagabond import de_xuat_mon as dx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _nguoi(email, vai):
	"""Tài khoản giả, System User thật (phải có vai vào bàn làm việc, xem thu_bang_sang_351)."""
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 732",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	la("%s là nội bộ" % email, frappe.db.get_value("User", email, "user_type"), "System User")
	return email


def _nhom(ten):
	"""Nhóm lá giả. Site có cây "Bán ra" thì đặt dưới đó (nhóm bán ra), không thì dưới gốc."""
	cha = "Bán ra" if frappe.db.exists("Item Group", "Bán ra") else frappe.db.get_value(
		"Item Group", {"is_group": 1}, "name", order_by="lft asc")
	g = frappe.get_doc({"doctype": "Item Group", "item_group_name": ten, "is_group": 0, "parent_item_group": cha})
	g.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item Group", g.name))
	return g.name


def _nem(nhan, ham, loai):
	try:
		ham()
	except loai:
		dung(nhan, True)
		return
	except Exception as e:
		dung("%s (ném sai loại lỗi: %s)" % (nhan, nen.cau_loi(e)), False)
		return
	dung("%s (không ném lỗi)" % nhan, False)


class _Doi:
	"""Đổi người dùng trong khối with, luôn trả về người cũ."""
	def __init__(self, ai):
		self.ai, self.cu = ai, None

	def __enter__(self):
		self.cu = frappe.session.user
		frappe.set_user(self.ai)

	def __exit__(self, *a):
		frappe.set_user(self.cu)


def _uom(ten):
	"""Đơn vị "Cái" mà máy cấp mã dùng cho nhóm chưa có món (site thật có sẵn, bench cài mới thì không)."""
	if not frappe.db.exists("UOM", ten):
		u = frappe.get_doc({"doctype": "UOM", "uom_name": ten, "must_be_whole_number": 1})
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("UOM", u.name))
	return ten


def _the_gioi():
	_uom("Cái")
	tag = "".join(random.choice(string.ascii_uppercase) for _ in range(4))
	w = {"tag": tag, "tien_to": "KX" + tag,
		"nhom": _nhom("KT732 Nhóm %s" % tag),
		"nguoi": _nguoi("kt732-de-xuat-%s@example.invalid" % tag.lower(), ["Projects User"]),
		"khac": _nguoi("kt732-khac-%s@example.invalid" % tag.lower(), ["Projects User"]),
		"ke_toan": _nguoi("kt732-ke-toan-%s@example.invalid" % tag.lower(), ["Accounts Manager"])}
	w["du_lieu"] = {"ten_mon": "Bánh Kiểm Thử %s" % tag, "nhom": w["nhom"], "quy_cach": "size 16",
		"gia_ban": "95.000", "anh": "/files/kt732-%s.jpg" % tag.lower(), "thanh_phan": "Bột giả, bơ giả"}
	return w


def _dem_that(tag):
	"""Số phiếu đề xuất và mã hàng KHÔNG thuộc ca (bản ghi thật)."""
	return (frappe.db.sql("select count(*) from `tab%s` where ten_mon not like %%s" % dx.DT, ("%" + tag + "%",))[0][0],
		frappe.db.sql("select count(*) from `tabItem` where item_group not like %s", ("KT732%",))[0][0])


@ca("v732 đề xuất món mới: cổng quyền thật (người đề xuất, người khác, Kế toán, khách vãng lai) và Duyệt tạo đúng Item với nhóm, giá, ảnh")
def _de_xuat_duyet():
	w = _the_gioi()
	truoc = _dem_that(w["tag"])
	tin = []
	ghi = lambda *a, **k: tin.append(k.get("ma_tin"))
	with um.patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", ghi):
		# 1. Khách vãng lai không gửi được.
		with _Doi("Guest"):
			_nem("khách vãng lai gửi đề xuất bị chặn", lambda: dx.gui(json.dumps(w["du_lieu"])), frappe.PermissionError)
		# 2. Người đề xuất (không có vai kế toán) gửi được; giá 0 bị chặn.
		with _Doi(w["nguoi"]):
			_nem("giá 0 bị chặn", lambda: dx.gui(json.dumps(dict(w["du_lieu"], gia_ban="0"))), frappe.ValidationError)
			r = dx.gui(json.dumps(w["du_lieu"]))
			name = r["name"]
			la("gửi xong thành Chờ Kế toán, giá đúng người đề xuất chốt", (r["trang_thai"], r["gia_ban"]), (dx.TT_CHO, 95000))
			la("người đề xuất là người gửi", frappe.db.get_value(dx.DT, name, "nguoi_de_xuat"), w["nguoi"])
			la("tin Zalo chờ duyệt cho Kế toán", tin, ["kt_mon_moi_cho"])
			_nem("người đề xuất không tự duyệt được", lambda: dx.duyet(name, tien_to=w["tien_to"]), frappe.PermissionError)
			_nem("người đề xuất không tự trả lại được", lambda: dx.tra_lai(name, "x"), frappe.PermissionError)
			dung("người đề xuất thấy phiếu của mình", name in [x["name"] for x in dx.danh_sach(tim=w["tag"])["ds"]])
		# 3. Người khác không xem, không thấy, không gửi lại thay.
		with _Doi(w["khac"]):
			_nem("người khác không mở được phiếu", lambda: dx.chi_tiet(name), frappe.PermissionError)
			dung("người khác không thấy phiếu trong danh sách", name not in [x["name"] for x in dx.danh_sach(tim=w["tag"])["ds"]])
		# 4. Kế toán thấy, duyệt: tạo đúng Item.
		tin.clear()
		with _Doi(w["ke_toan"]):
			dung("Kế toán thấy phiếu của người khác", name in [x["name"] for x in dx.danh_sach(tim=w["tag"])["ds"]])
			ct = dx.chi_tiet(name)
			la("Kế toán có nút Duyệt, Trả lại", (ct["quyen"]["duyet"], ct["quyen"]["tra"]), (True, True))
			r = dx.duyet(name, tien_to=w["tien_to"])
			ma = r["ma_mon"]
			for m in (ma,):
				nen._DA_TAO.append(("Item", m))
			la("phiếu thành Đã tạo mã, ghi người duyệt", (r["trang_thai"], frappe.db.get_value(dx.DT, name, "nguoi_duyet")),
				(dx.TT_XONG, w["ke_toan"]))
			dung("mã theo tiền tố của ca", ma.startswith(w["tien_to"]))
			it = frappe.db.get_value("Item", ma, ["item_group", "item_name", "image", "is_sales_item", "standard_rate"], as_dict=True)
			la("Item đúng nhóm, tên kèm quy cách, ảnh của phiếu, là món bán",
				(it.item_group, w["du_lieu"]["ten_mon"] in (it.item_name or ""), "size 16" in (it.item_name or ""), it.image, int(it.is_sales_item)),
				(w["nhom"], True, True, w["du_lieu"]["anh"], 1))
			gia = frappe.get_all("Item Price", filters={"item_code": ma, "selling": 1}, pluck="price_list_rate")
			la("giá bán ERPNext ghi đúng giá người đề xuất chốt", [float(g) for g in gia], [95000.0])
			la("tin Zalo đã có mã: Bán hàng, Marketing (không gửi nhóm khác)", sorted(t for t in tin if t), ["bh_mon_moi", "mkt_mon_moi"])
			_nem("duyệt lần hai bị chặn", lambda: dx.duyet(name, tien_to=w["tien_to"]), frappe.ValidationError)
			_nem("trả lại phiếu đã tạo mã bị chặn", lambda: dx.tra_lai(name, "x"), frappe.ValidationError)
	la("bản ghi thật giữ nguyên (phiếu đề xuất, mã hàng ngoài ca)", _dem_that(w["tag"]), truoc)


@ca("v732 trả lại và gửi lại: chỉ Kế toán trả lại, chỉ người đề xuất gửi lại, phiếu về Chờ Kế toán; người đề xuất huỷ được")
def _tra_lai_gui_lai():
	w = _the_gioi()
	truoc = _dem_that(w["tag"])
	with um.patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", lambda *a, **k: None):
		with _Doi(w["nguoi"]):
			name = dx.gui(json.dumps(w["du_lieu"]))["name"]
			_nem("người đề xuất gửi lại phiếu đang chờ bị chặn", lambda: dx.gui(json.dumps(w["du_lieu"]), name), frappe.ValidationError)
		with _Doi(w["ke_toan"]):
			_nem("trả lại không ghi lý do bị chặn", lambda: dx.tra_lai(name, " "), frappe.ValidationError)
			r = dx.tra_lai(name, "Xem lại giá cho size 16")
			la("thành Trả lại kèm lý do", (r["trang_thai"], r["ly_do_tra"]), (dx.TT_TRA, "Xem lại giá cho size 16"))
		with _Doi(w["khac"]):
			_nem("người khác không gửi lại thay", lambda: dx.gui(json.dumps(w["du_lieu"]), name), frappe.ValidationError)
		with _Doi(w["nguoi"]):
			r = dx.gui(json.dumps(dict(w["du_lieu"], gia_ban="90.000")), name)
			la("gửi lại cùng phiếu, về Chờ Kế toán, giá mới", (r["name"], r["trang_thai"], r["gia_ban"]), (name, dx.TT_CHO, 90000))
			r = dx.huy(name)
			la("người đề xuất huỷ được", r["trang_thai"], dx.TT_HUY)
		with _Doi(w["ke_toan"]):
			_nem("duyệt phiếu đã huỷ bị chặn", lambda: dx.duyet(name, tien_to=w["tien_to"]), frappe.ValidationError)
	dung("không tạo Item nào", not frappe.db.exists("Item", {"item_group": w["nhom"]}))
	la("bản ghi thật giữ nguyên", _dem_that(w["tag"]), truoc)
