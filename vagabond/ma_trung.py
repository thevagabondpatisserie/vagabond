# -*- coding: utf-8 -*-
"""Chặn tạo mã hàng trùng ở MỌI cửa (anh Việt chốt 23/12/2026).

Vì sao: whipping cùng tính chất mà có tám mã theo tám hãng, làm công thức không biết chọn
mã nào, tồn và giá vốn bị xé nhỏ. Phần lớn mã mới được tạo thẳng trên Desk, nơi phép tìm
trùng của màn Danh mục sản phẩm không với tới. Nên phép kiểm nằm ở hook validate của Item:
màn Danh mục, duyệt món mới, phiếu công thức, Desk, nhập hàng loạt đều đi qua.

v1004: mã thuộc bảy loại hàng ngoài nguyên liệu còn phải đúng khuôn tên của loại (quy_tac_ma).

Hai luật:
1. Trùng y hệt tên với một mã đang dùng (bỏ dấu, chữ hoa, dấu câu): không lưu.
2. Nguyên vật liệu mới CÙNG LOẠI với mã đang dùng (khác hãng, khác quy cách): phải chọn vì
   sao cần mã riêng. "Khác hãng" không phải lý do: hãng ghi ở tên hàng nhà cung cấp lúc đặt
   mua (v991).

Chỉ kiểm lúc tạo mã, đổi tên hoặc bật lại mã. Mã cũ sửa ô khác không bị đụng tới.
"""

import frappe
from frappe.utils import add_to_date, cint, now_datetime

O_LY_DO = "vgb_ly_do_ma_rieng"
LY_DO = (
	("Công thức phải sửa", "Đổi sang mã kia thì phải sửa lượng hoặc cách làm."),
	("Khác dị ứng", "Nhãn dị ứng của hai món khác nhau."),
	("Khác bảo quản", "Khác nhiệt độ hoặc hạn dùng, không để chung được."),
	("Loại hàng khác hẳn", "Chỉ giống tên, không thay cho nhau được."),
)
# Chữ chỉ cách chế biến, trạng thái: không làm nên một loại hàng khác khi so tên.
_CHU_PHU = {"dong", "lanh", "nhuyen", "trai", "qua"}
_DONG_NGHIA = {"xay": "nghien"}
SO_MA_HIEN = 5

TRUONG_MOI = {
	"Item": [
		{
			"fieldname": O_LY_DO,
			"label": "Vì sao cần mã riêng",
			"fieldtype": "Select",
			"options": "\n" + "\n".join(k for k, _m in LY_DO),
			"insert_after": "item_name",
			"depends_on": "eval:doc.__islocal || doc.%s" % O_LY_DO,
			"description": (
				"Chỉ cần chọn khi hệ thống báo đã có mã cùng loại. Khác hãng hoặc khác quy cách "
				"thì dùng mã cũ, hãng ghi ở tên hàng nhà cung cấp lúc đặt mua."
			),
		},
	],
}


# ------------------------------------------------------------------ phép thuần

def chu_loai(ten):
	"""Tập chữ nói lên LOẠI hàng: đoạn đầu của tên, trước dấu phẩy. THUẦN.

	Tên nguyên liệu trên hệ viết "Loại hàng, tên tiếng Anh, hãng", nên hãng và quy cách nằm
	sau dấu phẩy."""
	from vagabond.danh_muc import chuan_ten
	dau = next((d for d in str(ten or "").split(",") if d.strip()), "")
	chu = [_DONG_NGHIA.get(t, t) for t in chuan_ten(dau).split()]
	return {t for t in chu if t not in _CHU_PHU} or set(chu)


def cung_loai(ten_a, ten_b):
	"""Hai tên nguyên liệu có vẻ cùng một loại, chỉ khác hãng hoặc quy cách. THUẦN."""
	a, b = chu_loai(ten_a), chu_loai(ten_b)
	if not a or not b:
		return False
	chung = len(a & b)
	return a == b or (chung >= 2 and chung >= 0.75 * min(len(a), len(b)))


def xet(ten, ds, xet_cung_loai, nhom=None):
	"""So tên với các mã đang dùng. THUẦN. ds: [{"ma","ten"}].
	nhom thuộc bảy loại hàng của quy_tac_ma (v1004) thì so theo công dụng và cỡ, chỉ với mã
	trong các nhóm đó: nến bán lẻ và nến tiêu hao là hai mã.
	Trả {"trung": [mã trùng y hệt tên], "gan": [mã cùng loại]}."""
	from vagabond.danh_muc import chuan_ten
	goc = chuan_ten(ten)
	trung = [d for d in ds if goc and chuan_ten(d.get("ten")) == goc]
	da = {d["ma"] for d in trung}
	from vagabond import quy_tac_ma
	so = cung_loai
	if nhom in quy_tac_ma.NHOM_AP:
		so, ds = quy_tac_ma.cung_loai, [d for d in ds if d.get("nhom") in quy_tac_ma.NHOM_AP]
	gan = [d for d in ds if d["ma"] not in da and so(ten, d.get("ten"))] if xet_cung_loai else []
	gan.sort(key=lambda d: d["ma"])
	return {"trung": trung, "gan": gan}


def _ke(ds):
	return "; ".join("%s (%s)" % (d["ma"], d["ten"]) for d in ds[:SO_MA_HIEN]) + (
		"; và %d mã nữa" % (len(ds) - SO_MA_HIEN) if len(ds) > SO_MA_HIEN else "")


def cau_trung(ds):
	"""THUẦN. Màn và Desk cùng nhận câu này."""
	return "Đã có mã %s đang dùng đúng tên này. Dùng mã đó, hoặc ghi tên khác đi nếu là hàng khác." % _ke(ds)


def cau_gan(ds):
	"""THUẦN."""
	return ("Đã có mã cùng loại: %s. Chỉ khác hãng hoặc quy cách thì dùng mã cũ, không tạo mã mới. "
		"Thật sự khác thì chọn ô \"Vì sao cần mã riêng\" rồi lưu lại." % _ke(ds))


def la_ma_he_thong(ma):
	"""Mã cố định do phần mềm tự tạo một lần rồi tìm lại bằng đúng mã. THUẦN."""
	from vagabond.phi_giao import MA_PHI_GIAO
	from vagabond.tai_san import NHOM_MAU
	from vagabond.in_tang import MA as MA_IN_TANG
	return ma in (MA_PHI_GIAO, MA_IN_TANG) or ma in {"TSCD-" + n["k"].upper() for n in NHOM_MAU}


# -------------------------------------------------------------------- chạm hệ

def la_nguyen_lieu(nhom):
	"""Nhóm nguyên liệu mua vào. Cùng nguồn với luật công thức QT-32, bỏ bán thành phẩm."""
	from vagabond.de_xuat_cong_thuc import NHOM_BTP, NHOM_NL_CONG_THUC
	goc = [n for n in NHOM_NL_CONG_THUC if n not in NHOM_BTP]
	if not nhom or nhom in goc:
		return bool(nhom)
	return bool(frappe.db.sql(
		"""select c.name from `tabItem Group` c join `tabItem Group` g on c.lft >= g.lft and c.rgt <= g.rgt
		where c.name = %s and g.name in %s limit 1""", (nhom, tuple(goc))))


def can_xet_cung_loai(nhom):
	"""Nhóm phải hỏi "vì sao cần mã riêng": nguyên liệu (v992) và bảy loại hàng của quy_tac_ma."""
	from vagabond.quy_tac_ma import NHOM_AP
	return nhom in NHOM_AP or la_nguyen_lieu(nhom)


def _dang_dung(ten, tru=None):
	"""Mọi mã đang dùng. Hai câu sau đọc bản đã ghi MỚI NHẤT (khoá chia sẻ): người vừa chờ
	khoá xong vẫn cầm ảnh chụp cũ của giao dịch, không thấy mã người trước vừa tạo, vừa đổi
	tên hay vừa bật lại. Lấy theo `modified` vì mã đổi tên, bật lại có thể tạo từ lâu."""
	cot = "select name as ma, item_name as ten, item_group as nhom, disabled from `tabItem` where "
	dong = list(frappe.db.sql(cot + "disabled = 0", as_dict=True))
	dong += list(frappe.db.sql(cot + "item_name = %s lock in share mode", (ten,), as_dict=True))
	dong += list(frappe.db.sql(cot + "modified > %s lock in share mode",
		(add_to_date(now_datetime(), minutes=-15),), as_dict=True))
	ra = {}
	for d in dong:
		ra[d["ma"]] = d
	return [d for ma, d in ra.items() if ma != tru and not cint(d.get("disabled"))]


def dung_chi_muc():
	"""after_migrate: câu đọc khoá theo `modified` chỉ khoá vài mã vừa sửa, không khoá cả bảng
	làm đơn mua đang ghi sổ phải chờ. Đã có thì add_index tự bỏ qua."""
	frappe.db.add_index("Item", ["modified"], "vgb_modified")


def _khoa():
	"""Khoá giữ tới khi giao dịch kết thúc: nhả sớm hơn thì người sau đọc khi mã chưa ghi xong."""
	khoa = "vgb_ma_hang_moi"
	if not frappe.db.sql("select get_lock(%s, 20)", (khoa,))[0][0]:
		frappe.throw("Đang có người tạo mã hàng khác. Đợi vài giây rồi lưu lại.")

	def nha():
		try:
			frappe.db.sql("select release_lock(%s)", (khoa,))
		except Exception:
			pass
	frappe.db.after_commit.add(nha)
	frappe.db.after_rollback.add(nha)


def tim(ten, nhom=None, tru=None):
	"""Mã trùng và mã cùng loại của một tên sắp tạo. Chỉ đọc, không khoá."""
	ds = [dict(r) for r in frappe.db.sql(
		"select name as ma, item_name as ten, item_group as nhom from `tabItem` where disabled = 0", as_dict=True)]
	return xet(ten, [d for d in ds if d["ma"] != tru], can_xet_cung_loai(nhom), nhom)


def kiem_mon(doc, method=None):
	"""Hook validate của Item."""
	if cint(doc.get("disabled")) or doc.get("variant_of") or la_ma_he_thong(doc.get("item_code")):
		return
	moi = doc.is_new()
	cu = None if moi else doc.get_doc_before_save()
	if not moi:
		if not cu:
			return
		bat_lai = cint(cu.get("disabled"))
		if not bat_lai and (cu.get("item_name") or "") == (doc.get("item_name") or ""):
			return
	ten = doc.get("item_name") or doc.get("item_code")
	if moi or (cu.get("item_name") or "") != (doc.get("item_name") or ""):
		# Bật lại mã cũ thì không soi tên: luật là ưu tiên dùng lại mã đã ngừng.
		from vagabond import ma_theo_set, quy_tac_ma
		quy_tac_ma.kiem_ten(doc, moi)
		ma_theo_set.kiem_mon(doc, moi, "" if moi else cu.get("item_name"))
	_khoa()
	kq = xet(ten, _dang_dung(ten, doc.name if not moi else None),
		moi and not (doc.get(O_LY_DO) or "").strip() and can_xet_cung_loai(doc.get("item_group")),
		doc.get("item_group"))
	if kq["trung"]:
		frappe.throw(cau_trung(kq["trung"]), title="Mã hàng này đã có")
	if kq["gan"]:
		frappe.throw(cau_gan(kq["gan"]), title="Đã có mã cùng loại")
