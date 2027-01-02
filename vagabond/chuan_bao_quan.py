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


def _tt(moc, bq, gio, dung=(), khach=(), dan="", **chang):
	return {"moc": moc, "bao_quan": bq, "chang": dict(chang, chinh=gio), "dung": list(dung), "khach": list(khach), "khac": {"khach": dan} if dan else {}}


_NUONG_LAI = "Nướng lại thẳng từ tủ đông rồi ăn ngay. Bánh nhận lúc đã nướng nóng thì dùng trong %s, không cấp đông lại"
# (mã, tên, khung an toàn)
CHUAN = {
	"lanh": ("Bánh kem, mousse, cheesecake, bánh crepe", _tt("hoan_thien", "mat", 72, ["hop_nap", "xa_mui"], ["an_lanh"], ngoai_tu=1, ngon_nhat=24)),
	"dong_nhan": ("Bánh nướng có nhân kem, phô mai, thịt, trứng, trái cây tươi", _tt("ra_lo", "dong", 720, ["hop_nap"], ["khong_vi_song"], _NUONG_LAI % "4 giờ", trung_bay=4)),
	"dong": ("Croissant, chocolatine không nhân ướt", _tt("ra_lo", "dong", 720, ["hop_nap"], ["khong_vi_song"], _NUONG_LAI % "ngày", trung_bay=-1)),
	"nuong": ("Bánh mì, brioche, bông lan không nhân ướt", _tt("ra_lo", "phong", 24, ["tranh_nang"], ["ham_lo", "khong_vi_song", "trong_ngay"])),
	"canele": ("Canelé", _tt("ra_lo", "phong", 48, ["tranh_nang"], ["ham_lo", "khong_vi_song"], ngon_nhat=24)),
	"bong_lan": ("Madeleine, financier không nhân ướt", _tt("ra_lo", "hop_kin", 72, ["hop_nap", "tranh_nang"], ngon_nhat=24)),
	"kho": ("Cookie, biscotti, tuile, palmier trong hũ", _tt("ra_lo", "hop_kin", 1080, ["hop_nap", "tranh_nang"])),
	"panettone": ("Panettone", _tt("ra_lo", "phong", 72, ["boc_mang", "tranh_nang"], dong=720, sau_ra_dong=24)),
	"banh_tet": ("Bánh Tết nhỏ có nhân mứt", _tt("ra_lo", "phong", 168, ["hop_nap", "tranh_nang"])),
	"sot": ("Sốt, kem chấm, pate trong hũ", _tt("nau_xong", "mat", 48, ["hop_nap"], ngoai_tu=1)),
}

NHOM_LANH = ("Bánh ổ sinh nhật", "Bánh lạnh")
NHOM = NHOM_LANH + ("Bánh nướng", "Bánh khô", "Bánh Wholesale", "Hộp bánh theo mùa", "Topping cho món bánh")
# Không phải bánh ăn được, hoặc hàng mùa cũ đã hết: không đoán.
_BO = re.compile(r"chon banh mau|trung thu|banh deo|ba trang|moongarden|moonlapis|nam 202[0-6]|chi chuong")
_LANH = re.compile(r"cheesecake|basque|mille|crepe|buche|verrine|tartelette")
_KHO = re.compile(r"cookie|biscotti|tuile|palmier.*\bhu\b|hon hop hat")
_LOP = re.compile(r"croissant|chocolatine|pain au chocolat")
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
		return "dong_nhan"
	if _LOP.search(t):
		return "dong"
	if "canele" in t:
		return "canele"
	return "bong_lan" if _BONG.search(t) else "nuong"


def de_xuat(ten, nhom):
	"""THUẦN: phần hệ thống đề xuất cho món theo nhóm của nó, None là không có nhóm nào hợp. Người lập, Bếp thấy số này rồi mới sửa; không ai sửa thì dùng luôn."""
	loai = phan_loai(ten, nhom)
	if not loai:
		return None
	t, tt = CHUAN[loai]
	return {"ten": t, "moc_han": tt["moc"], "bao_quan": tt["bao_quan"], "han_gio": tt["chang"]["chinh"], "chuan": 1}


def soan(ten, nhom, du, thanh_phan="", khai=(), han_khai=0, bq_khai="", moc_khai=""):
	"""THUẦN: phần an toàn theo chuẩn cho một món, None là ngoài phạm vi. du: kết quả an_toan_mon.di_ung_mon.

	Công thức đủ nhãn thì dị ứng lấy đúng theo công thức. Chưa có công thức, hoặc còn nguyên liệu chưa gắn nhãn,
	thì nhận theo nền chung của bánh cộng tên món, thành phần: thà báo dư còn hơn sót.
	khai, han_khai, bq_khai: nhóm dị ứng, số giờ, cách giữ người đề xuất đã khai trên phiếu. Nhóm đã khai luôn được tính,
	đủ cả số giờ và cách giữ thì theo người khai; khai dở thì hạn lấy số ngắn hơn, cách giữ lấy loại lạnh hơn."""
	loai = phan_loai(ten, nhom)
	if not loai:
		return None
	tt = dict(CHUAN[loai][1], vet=list(VET), chuan=1, an_kieng=[])
	if (han_khai or 0) > 0 and bq_khai:
		if bq_khai != tt["bao_quan"]:
			# Cách giữ khác chuẩn thì lời dặn và các chặng của chuẩn không còn đúng nữa.
			tt.update(chang={}, khach=[], dung=["hop_nap"], khac={})
		tt.update(moc=moc_khai or tt["moc"], bao_quan=bq_khai, chang=dict(tt["chang"], chinh=han_khai))
	elif (han_khai or 0) > 0:
		tt["chang"] = dict(tt["chang"], chinh=min(han_khai, tt["chang"]["chinh"]))
	if at.lanh_hon(bq_khai, tt["bao_quan"]):
		tt["bao_quan"] = bq_khai
	la = [x.get("ten") or "" for x in du.get("la") or []]
	chua = du.get("chua_gan") or []
	if chua or not du.get("co_cong_thuc"):
		co = set(khai) | (set() if loai == "sot" else set(NEN_BANH))
		for x in [ten] + re.split(r"[,;\n]", str(thanh_phan or "")) + [y.get("ten") for y in chua]:
			co |= set(at.goi_y_di_ung_nl(x))
		if loai == "sot" and not co:
			return None
		tt["co_xn"] = [m for m in at.MA_DI_UNG if m in co]
	elif khai:
		tt["co_xn"] = [m for m in at.MA_DI_UNG if m in khai]
	chu = " ".join(" %s " % at._bo_dau(x) for x in la + [ten, thanh_phan])
	if re.search(r"ruou|\brum\b|liqueur|bailey|kahlua|tiramisu|tira-missing", chu):
		tt["an_kieng"].append("ruou")
	if "gelatin" in chu:
		tt["an_kieng"].append("gelatin")
	return tt


def chon(cu, moi, bq_cu=""):
	"""THUẦN: bản cần ghi, None là giữ nguyên. cu: phần an toàn đang có (gồm số giờ ở ô cũ của tem); bq_cu: ô bảo quản cũ.

	Số giờ hay mục nào người đã khai, kể cả gõ ở ô cũ trên Desk trước hoặc sau khi áp chuẩn, thì giữ nguyên.
	Bánh đổi sang cách giữ khác thì lấy số giờ ngắn hơn. Đổi số giờ trong CHUAN thì phải kèm bản vá riêng.
	Ô cũ đang ghi giữ lạnh hơn chuẩn (tủ mát, tủ đông) thì giữ theo ô cũ.
	Người lưu dở dù chỉ một mục (lẫn vết, lời dặn) cũng là đã khai: không ghi đè, màn vẫn nhắc phần còn thiếu."""
	if not moi:
		return None
	moi = at.chuan_hoa(moi)
	cu_la = at.MA_TU_O_CU.get(bq_cu or "", "")
	if at.lanh_hon(cu_la, moi["bao_quan"]):
		moi["bao_quan"] = cu_la
	if not cu.get("chuan"):
		return moi if at.chuan_hoa(cu) == at.doc_o("") else None
	gio = cu["chang"].get("chinh")
	if gio is not None:
		cung = (cu.get("moc"), cu.get("bao_quan")) == (moi["moc"], moi["bao_quan"])
		moi["chang"]["chinh"] = gio if cung else min(gio, moi["chang"]["chinh"])
	return None if moi == cu else moi


# ------------------------------------------------------------- phần chạm Frappe

def _phieu(ma):
	"""{mã món: phần đã khai trên các phiếu Đề xuất mã hàng}, đủ mọi size: mã đầu ở phiếu, các mã còn lại ở bảng size."""
	import frappe

	size = {}
	for r in frappe.get_all("Vagabond De Xuat Mon Size", filters={"ma_mon": ["in", ma], "parenttype": "Vagabond De Xuat Mon"}, fields=["parent", "ma_mon"], limit_page_length=0):
		size.setdefault(r.parent, []).append(r.ma_mon)
	phieu, ra = {}, {}
	for loc in ({"ma_mon": ["in", ma]}, {"name": ["in", list(size) or [""]]}):
		for r in frappe.get_all("Vagabond De Xuat Mon", filters=loc, fields=["name", "ma_mon", "thanh_phan", "di_ung", "han_gio", "bao_quan", "moc_han"], limit_page_length=0):
			phieu[r.name] = r
	for r in phieu.values():
		for m in {r.ma_mon, *size.get(r.name, [])}:
			x = ra.setdefault(m, {"thanh_phan": "", "khai": [], "han_khai": 0, "bq_khai": "", "moc_khai": ""})
			x["thanh_phan"] = "\n".join(c for c in (x["thanh_phan"], r.thanh_phan) if c)
			x["khai"] += at.doc_nhan_nl(r.di_ung) or []
			gio = [g for g in (x["han_khai"], r.han_gio) if g and g > 0]
			x["han_khai"] = min(gio) if gio else 0
			if r.bao_quan and (not x["bq_khai"] or at.lanh_hon(r.bao_quan, x["bq_khai"])):
				x["bq_khai"] = r.bao_quan
			x["moc_khai"] = x["moc_khai"] or r.moc_han or ""
	return ra


def ap(ma=None):
	"""Áp chuẩn cho các món đang bán (ma: chỉ các mã này). Trả số món vừa ghi. Chạy lại không đổi gì thì không ghi."""
	import frappe

	if not at._co_o(at.O_AN_TOAN):
		return 0
	loc = {"disabled": 0, "is_sales_item": 1, "item_group": ["in", NHOM]}
	if ma is not None:
		loc["name"] = ["in", list(ma) or [""]]
	n = 0
	ds = frappe.get_all("Item", filters=loc, fields=["name", "item_name", "item_group"], order_by="name asc", limit_page_length=0)
	tp = _phieu([x.name for x in ds] or [""])
	doc = at.doc_nhieu([x.name for x in ds])
	for r in ds:
		diem = "vgb_chuan_bq"
		frappe.db.savepoint(diem)
		try:
			d = doc[r.name]
			moi = chon(d["tt"], soan(r.item_name, r.item_group, d["di_ung"], **tp.get(r.name, {})), d["bao_quan_cu"])
			if moi:
				at.ghi_mon(r.name, moi)
				n += 1
		except Exception:
			frappe.db.rollback(save_point=diem)
			frappe.log_error(frappe.get_traceback(), "chuan_bao_quan: %s" % r.name)
	return n
