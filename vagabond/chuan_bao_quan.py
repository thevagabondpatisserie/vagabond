# -*- coding: utf-8 -*-
"""Chuẩn chung về bảo quản, hạn dùng, dị ứng cho mọi bánh (v1390).

Anh Việt 02/01/2027: "phần dị ứng bảo quản hạn dùng thì em tự tra cứu các tài liệu lớn về bảo quản bánh
ngọt đi, rồi làm tổng quát luôn cho bếp, áp hết lên luôn đi, chứ bếp cũng không có chuyên môn đâu về phần này."

Mỗi loại bánh một dòng trong CHUAN. Nguồn và lý do từng số: docs/nghiep-vu/chuan-bao-quan-banh.md.
Hệ thống ghi lên Món qua cửa duy nhất `an_toan_mon.ghi_mon`, kèm dấu `chuan`. Món người nào đã tự chọn
(không có dấu `chuan`) thì không bao giờ bị ghi đè. Món mới và món đổi công thức được soát lại mỗi ngày.
"""
import re

from vagabond import an_toan_mon as at

# Hạt và nhóm khác có mặt trong bếp: bánh nào cũng có thể lẫn vết.
VET = ["gluten", "trung", "sua", "dau_phong", "dau_nanh", "me", "hanh_nhan", "hat_phi", "hat_dieu", "ho_tran"]
NEN_BANH = ["gluten", "trung", "sua"]


def _tt(moc, bq, gio, dung=(), khach=(), **chang):
	return {"moc": moc, "bao_quan": bq, "chang": dict(chang, chinh=gio), "dung": list(dung), "khach": list(khach)}


# (mã, tên, khung an toàn)
CHUAN = {
	"lanh": ("Bánh kem, mousse, cheesecake, bánh crepe", _tt("hoan_thien", "mat", 48, ["hop_nap", "xa_mui"], ["an_lanh"], ngoai_tu=1, ngon_nhat=24)),
	"nuong_nhan": ("Bánh nướng có nhân kem, phô mai, thịt, trứng, trái cây tươi", _tt("hoan_thien", "mat", 24, ["hop_nap"], ["khong_vi_song"], trung_bay=4, ngoai_tu=1)),
	"nuong": ("Croissant, bánh mì, canelé, bông lan không nhân ướt", _tt("ra_lo", "phong", 24, ["tranh_nang"], ["ham_lo", "khong_vi_song", "trong_ngay"])),
	"bong_lan": ("Madeleine, financier không nhân ướt", _tt("ra_lo", "hop_kin", 72, ["hop_nap", "tranh_nang"], ngon_nhat=24)),
	"kho": ("Cookie, biscotti, tuile, palmier trong hũ", _tt("ra_lo", "hop_kin", 360, ["hop_nap", "tranh_nang"])),
	"panettone": ("Panettone", _tt("ra_lo", "phong", 72, ["boc_mang", "tranh_nang"], dong=720, sau_ra_dong=24)),
	"banh_tet": ("Bánh Tết nhỏ có nhân mứt", _tt("ra_lo", "phong", 168, ["hop_nap", "tranh_nang"])),
	"sot": ("Sốt, kem chấm, pate trong hũ", _tt("nau_xong", "mat", 48, ["hop_nap"], ngoai_tu=1)),
}

NHOM_LANH = ("Bánh ổ sinh nhật", "Bánh lạnh")
NHOM = NHOM_LANH + ("Bánh nướng", "Bánh khô", "Bánh Wholesale", "Hộp bánh theo mùa", "Topping cho món bánh")
# Không phải bánh ăn được, hoặc hàng mùa cũ đã hết: không đoán.
_BO = re.compile(r"chon banh mau|trung thu|banh deo|ba trang|moongarden|moonlapis|nam 202[0-6]|chi chuong")
_LANH = re.compile(r"cheesecake|basque|mille|crepe|buche|verrine|tartelette")
_KHO = re.compile(r"cookie|biscotti|tuile|palmier|hon hop hat")
_BONG = re.compile(r"madeleine|financier")
_NHAN = re.compile(r"\bkem\b|cream|cheese|pho mai|thit|mortadella|pa ?te|xa xiu|lap xuong|cha bong|trung muoi|avocado|trai bo\b|tiramisu|cherry|danish|suisse|\btart\b"
	r"|banh gan|custard|pesto|mummy|black pink|sau rieng|durian|green cinnamon|red cinnamon")
_TET = re.compile(r"\b(35|40) ?gr\b|tet")


def phan_loai(ten, nhom):
	"""THUẦN: mã loại bánh trong CHUAN, None là ngoài phạm vi."""
	t = at._bo_dau(ten)
	if nhom not in NHOM or _BO.search(t):
		return None
	if nhom in NHOM_LANH or _LANH.search(t):
		return "lanh"
	if re.search(r"tt?one\b", t) and "sot" not in t:
		return "panettone"
	if _KHO.search(t):
		return "kho"
	if nhom == "Topping cho món bánh":
		return "sot"
	if nhom == "Hộp bánh theo mùa":
		return "banh_tet" if _TET.search(t) else None
	if _NHAN.search(t):
		return "nuong_nhan"
	return "bong_lan" if _BONG.search(t) else "nuong"


def soan(ten, nhom, du, thanh_phan=""):
	"""THUẦN: phần an toàn theo chuẩn cho một món, None là ngoài phạm vi. du: kết quả an_toan_mon.di_ung_mon.

	Công thức đủ nhãn thì dị ứng lấy đúng theo công thức. Chưa có công thức, hoặc còn nguyên liệu chưa gắn nhãn,
	thì nhận theo nền chung của bánh cộng tên món, thành phần: thà báo dư còn hơn sót."""
	loai = phan_loai(ten, nhom)
	if not loai:
		return None
	tt = dict(CHUAN[loai][1], vet=list(VET), chuan=1, an_kieng=[])
	la = [x.get("ten") or "" for x in du.get("la") or []]
	chua = du.get("chua_gan") or []
	if chua or not du.get("co_cong_thuc"):
		co = set() if loai == "sot" else set(NEN_BANH)
		for x in [ten] + re.split(r"[,;\n]", str(thanh_phan or "")) + [y.get("ten") for y in chua]:
			co |= set(at.goi_y_di_ung_nl(x))
		if loai == "sot" and not co:
			return None
		tt["co_xn"] = [m for m in at.MA_DI_UNG if m in co]
	chu = " ".join(" %s " % at._bo_dau(x) for x in la + [ten, thanh_phan])
	if re.search(r"ruou|\brum\b|liqueur|bailey|kahlua|tiramisu|tira-missing", chu):
		tt["an_kieng"].append("ruou")
	if "gelatin" in chu:
		tt["an_kieng"].append("gelatin")
	return tt


# ------------------------------------------------------------- phần chạm Frappe

def ap(ma=None):
	"""Áp chuẩn cho các món đang bán (ma: chỉ các mã này). Trả số món vừa ghi. Chạy lại không đổi gì thì không ghi."""
	import frappe

	if not at._co_o(at.O_AN_TOAN):
		return 0
	loc = {"disabled": 0, "is_sales_item": 1, "item_group": ["in", NHOM]}
	if ma is not None:
		loc["name"] = ["in", list(ma) or [""]]
	tp, n = {}, 0
	ds = frappe.get_all("Item", filters=loc, fields=["name", "item_name", "item_group", at.O_AN_TOAN], order_by="name asc", limit_page_length=0)
	for r in frappe.get_all("Vagabond De Xuat Mon", filters={"ma_mon": ["in", [x.name for x in ds] or [""]], "thanh_phan": ["is", "set"]}, fields=["ma_mon", "thanh_phan"], limit_page_length=0):
		tp[r.ma_mon] = r.thanh_phan
	for r in ds:
		diem = "vgb_chuan_bq"
		frappe.db.savepoint(diem)
		try:
			cu = at.doc_mon(r.name)["tt"] if r.get(at.O_AN_TOAN) else None
			if cu and not cu.get("chuan") and (cu.get("moc") or cu.get("bao_quan") or cu.get("co_xn") is not None):
				continue
			moi = soan(r.item_name, r.item_group, at.di_ung_mon(r.name), tp.get(r.name, ""))
			if not moi or (cu and at.chuan_hoa(moi) == cu):
				continue
			at.ghi_mon(r.name, moi)
			n += 1
		except Exception:
			frappe.db.rollback(save_point=diem)
			frappe.log_error(frappe.get_traceback(), "chuan_bao_quan: %s" % r.name)
	return n
