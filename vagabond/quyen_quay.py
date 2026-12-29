"""Quyen cua thu ngan tai quay (anh Viet 12/08/2026).

Fabi chia quyen bo mon lam ba muc, va anh Viet chot hoc theo:

  tu_do    - thu ngan tu bo mon, ke ca sau khi da in tam tinh
  gioi_han - bo mon thoai mai TRUOC khi in tam tinh; in tam tinh roi thi
             khong duoc bot mon nua va khong duoc them khuyen mai/giam gia,
             muon lam van duoc nhung phai co ma OTP cua quan ly ca
  duyet    - moi thay doi tren bill da luu deu phai co OTP quan ly

MAC DINH la "duyet" vi do dung la cach he dang chay tu truoc den gio. Noi
long quyen la viec cua nguoi chu, khong phai viec cua ban cap nhat phan
mem: mot ban deploy khong duoc tu nhien lam quay de bo mon hon hom qua.

Vi sao lay moc la "da in tam tinh": luc bam In tam tinh la may da luu hoa
don voi vgb_tam_tinh=1 va to phieu da nam trong tay khach. Tu do tro di
mon bien mat khoi bill la lech voi to khach dang cam.
"""

import frappe
from frappe.utils import cint, flt

from vagabond.lib import cfg, cfg_o

TRUONG = "vgb_quyen_bo_mon"
MAC_DINH = "duyet"

from vagabond.vai_cua_hang import VAI_QLCH

QUYEN_SUA = {"System Manager", "Accounts Manager", "Sales Manager", VAI_QLCH}

MUC = [
	{
		"k": "tu_do",
		"ten": "Thu ngân bỏ món tự do",
		"mo": "Bỏ món lúc nào cũng được, kể cả sau khi đã in tạm tính đưa khách. "
		"Nhanh nhất, nhưng không còn dấu vết ai bớt món của bill nào.",
	},
	{
		"k": "gioi_han",
		"ten": "Giới hạn: in tạm tính rồi thì thôi",
		"mo": "Trước khi in tạm tính thì thu ngân sửa thoải mái. In tạm tính rồi "
		"thì không bớt món và không thêm khuyến mãi được nữa - vẫn làm được nếu "
		"quản lý ca cho mã OTP.",
	},
	{
		"k": "duyet",
		"ten": "Mọi thay đổi cần quản lý duyệt",
		"mo": "Bill đã lưu thì mọi lần sửa món, giảm giá hay phương thức thanh "
		"toán đều phải xin mã OTP của quản lý ca. Chặt nhất.",
	},
]


def muc():
	m = str((cfg_o(TRUONG) or "")).strip()
	return m if m in {x["k"] for x in MUC} else MAC_DINH


def _tien_phi_giao(rows):
	"""Tong tien cac dong phi giao (qty * rate), khong phu thuoc cach chia dong."""
	from vagabond import phi_giao

	tong = 0.0
	for r in rows or []:
		g = r.get if isinstance(r, dict) else (lambda k, _r=r: getattr(_r, k, None))
		if phi_giao.la_phi_giao(g("item_code")):
			tong += flt(g("qty") or 0) * flt(g("rate") or 0)
	return tong


def _theo_ma(rows):
	"""Gom so luong theo ma hang.

	Gom theo MA HANG chu khong theo tung dong: thu ngan tach mot dong 2 cai
	thanh hai dong 1 cai (vi mot cai them ghi chu) thi khong phai la bo mon,
	khong duoc bat nham thanh vi pham.
	"""
	ra = {}
	for r in rows or []:
		if isinstance(r, dict):
			ma = (r.get("item_code") or "").strip()
			sl = flt(r.get("qty") or 0)
		else:
			ma = (getattr(r, "item_code", "") or "").strip()
			sl = flt(getattr(r, "qty", 0) or 0)
		if not ma:
			continue
		ra[ma] = ra.get(ma, 0.0) + sl
	return ra


def can_otp(si, items=None, giam_gia=None):
	"""Lan sua nay co phai xin OTP quan ly khong. Tra (can, vi_sao)."""
	m = muc()
	if m == "duyet":
		return True, "hệ đang đặt mức chặt nhất: bill đã lưu thì mọi thay đổi cần quản lý duyệt"
	if m == "tu_do":
		return False, ""

	# gioi_han
	if not cint(si.get("vgb_tam_tinh")):
		return False, ""
	if items is not None:
		cu = _theo_ma(si.get("items"))
		moi = _theo_ma(items)
		bot = [ma for ma, sl in cu.items() if moi.get(ma, 0.0) < sl - 0.0001]
		if bot:
			ten = frappe.db.get_value("Item", bot[0], "item_name") or bot[0]
			return True, (
				"bill này đã in tạm tính đưa khách rồi, bớt \"%s\" thì cần quản lý ca duyệt" % ten
			)
		# PHI GIAO la khoan tien, khong dem cai (v510, Codex PR #347): hai ben
		# deu qty 1 nen so so luong khong thay gi, phai so TIEN. Ha phi giao
		# tren bill da in tam tinh la bot tien thu cua khach, xin OTP nhu bot mon.
		tien_cu, tien_moi = _tien_phi_giao(si.get("items")), _tien_phi_giao(items)
		if tien_moi < tien_cu - 0.5:
			return True, (
				"bill này đã in tạm tính đưa khách rồi, hạ phí giao từ %s xuống %s thì cần quản lý ca duyệt"
				% ("{:,.0f}".format(tien_cu).replace(",", "."), "{:,.0f}".format(tien_moi).replace(",", "."))
			)
	if them_giam_gia(si, giam_gia):
		return True, "bill này đã in tạm tính đưa khách rồi, thêm giảm giá thì cần quản lý ca duyệt"
	return False, ""


def them_giam_gia(si, giam_gia):
	"""Co phai dang THEM giam gia vao mot bill DA IN TAM TINH khong.

	Tach rieng khoi can_otp vi duong pos_chot phai xet rieng: bill CHUA in
	tam tinh ma chot kem khuyen mai la nghiep vu thuong ngay, ba muc quyen
	deu cho qua. Neu dung chung can_otp o do thi muc "duyet" se doi OTP cho
	moi bill co khuyen mai - dung ngay giua gio dong khach.
	"""
	if giam_gia is None:
		return False
	if not cint(si.get("vgb_tam_tinh")):
		return False
	if muc() == "tu_do":
		return False
	# BO PHAN GIAM DEN TU DIEM ra khoi ve phai.
	#
	# giam_gia man hinh gui len la phan GIAM TAY cua thu ngan, con
	# discount_amount tren to nay da gom ca phan cua diem. Khong tru ra thi
	# mot luot tru diem 50.000 d se lam moi khoan giam tay duoi 50.000 d
	# lot qua ma khong ai duyet - tuc la them tinh nang tru diem lai vo
	# tinh MO mot cua o cho khac. Tru ra thi phep so quay ve dung nhu truoc
	# khi co tru diem.
	#
	# Chieu nguoc lai cung dung y: khach tieu diem cua chinh minh khong phai
	# la nhan nhuong cua quan nen khong bat goi quan ly ca duyet. Luot tru
	# diem da co lop xac thuc rieng va manh hon - ma gui thang toi dien
	# thoai cua khach.
	diem = flt(si.get("vgb_giam_diem") or 0)
	# v643: ưu đãi khách tự chọn tại bàn cũng là phần riêng (khách đã xác
	# minh Zalo, máy tính theo chương trình), không phải giảm tay của quầy.
	diem += flt(si.get("vgb_giam_ud") or 0)
	return flt(giam_gia) > flt(si.get("discount_amount") or 0) - diem + 0.5


# ------------------------------------------------------------------ man app


@frappe.whitelist()
def cai_dat():
	"""Cửa đọc CDQQ; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	from vagabond.ban_hang import _kiem_quyen
	ma_o = 'CDQQ'
	kiem_doc_o(ma_o, lambda: _kiem_quyen())
	from vagabond.ban_hang import QUYEN_BAN_HANG
	if dang_ap(ma_o) and not bool(QUYEN_BAN_HANG & set(frappe.get_roles())):
		dang = muc()
		return {"chi_doc": 1, "dong": [{"ten": r["ten"], "phu": r["mo"],
		    "tt": "Đang áp dụng" if r["k"] == dang else "Không áp dụng"} for r in MUC],
		    "an": "thao tác đổi quyền. Chỉ quản lý hoặc kế toán được thay đổi."}
	return _doc_cai_dat()


def _doc_cai_dat():
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	return {
		"muc": muc(),
		"ds": MUC,
		"sua_duoc": 1 if QUYEN_SUA & set(frappe.get_roles()) else 0,
	}


@frappe.whitelist()
def luu(muc_moi=None):
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not QUYEN_SUA & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới đổi được quyền tại quầy.")
	m = str(muc_moi or "").strip()
	if m not in {x["k"] for x in MUC}:
		frappe.throw("Không có mức quyền %s." % (m or "(trống)"))
	cu = muc()
	frappe.db.set_single_value("Vagabond Settings", TRUONG, m)
	frappe.db.commit()
	if m != cu:
		_ghi_vet("Đổi quyền bỏ món tại quầy: %s -> %s" % (cu, m))
	return _doc_cai_dat()


def _ghi_vet(viec):
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Vagabond Settings",
				"reference_name": "Vagabond Settings",
				"content": "%s - %s" % (viec, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		pass
