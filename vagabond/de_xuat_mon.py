# -*- coding: utf-8 -*-
"""Đề xuất món mới: ai cũng gửi, Kế toán duyệt là máy cấp mã (v732, anh Việt 07/12/2026).

Vì sao có tệp này
-----------------
Món mới trước nay đi qua nhóm Zalo "VGB - VH - Tạo code món mới": Bếp hoặc
Marketing nhắn tên món, nhóm món, thành phần; Kế toán gõ tay mã (kiểu
BANU00038) và giá rồi nhắn lại, tag Sales. Không có chỗ tra lại ai xin, ai
tạo, lúc nào; thông tin món rải trong tin nhắn.

Anh Việt duyệt ảnh 07/12/2026:
1. MỌI tài khoản app gửi được đề xuất (ô "Đề xuất món mới" ở Bán hàng mục
   Menu, cùng ô đó ở Sản xuất và Khách hàng & Marketing).
2. Người đề xuất CHỐT giá bán; hệ thống gợi ý giá theo món cùng nhóm và món
   gần tên (goi_y_gia).
3. Kế toán nhận ở Việc cần làm, bấm "Duyệt và tạo mã": máy cấp mã theo nhóm
   bằng CHÍNH bộ cấp mã của màn Danh mục sản phẩm (danh_muc.mo_ma), đặt giá,
   gắn ảnh. Hoặc Trả lại kèm lý do. Kế toán sửa được nhóm, KHÔNG sửa giá.
4. Máy báo Zalo nhóm Bán hàng, Marketing và bộ phận của người đề xuất.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
import re

from vagabond.bo_loc_luu import dk_sql

# ------------------------------------------------------------ phần thuần

DT = "Vagabond De Xuat Mon"

TT_CHO = "Chờ Kế toán"
TT_TRA = "Trả lại"
TT_XONG = "Đã tạo mã"
TT_HUY = "Đã huỷ"
TRANG_THAI = (TT_CHO, TT_TRA, TT_XONG, TT_HUY)

# Màu chip từng dòng theo luật màn hình 2b điều 3: vàng chờ, đỏ cần xử, xanh
# xong, xám huỷ. Màu luôn đi kèm chữ.
MAU_TT = {TT_CHO: "vang", TT_TRA: "do", TT_XONG: "xanh", TT_HUY: "xam"}

# Ai NHẬN việc duyệt ở màn Việc cần làm: Kế toán giá thành (vai Quản lý công
# thức), kế toán trưởng, người giữ danh mục hàng. Giám đốc không bị bày việc này
# (chế độ giám đốc của Việc cần làm) nhưng vẫn duyệt được khi mở phiếu.
VAI_QLCT = "VGB - Quản lý công thức"
VAI_NHAN_VIEC = {VAI_QLCT, "Accounts Manager", "Item Manager"}
VAI_DUYET = VAI_NHAN_VIEC | {"System Manager", "AP Giám đốc", "Giám đốc"}

# Bước làm tròn giá gợi ý: giá bán của tiệm đều chẵn 5.000 đ.
BUOC_GIA = 5000
TOI_DA_TEN = 140
TOI_DA_CHU = 1000

# Mã tin Zalo (kenh_zalo.TIN). Một mã một bộ phận.
TIN_CHO = "kt_mon_moi_cho"
TIN_BO_PHAN = {"Bán hàng, cửa hàng": "bh_mon_moi", "Marketing": "mkt_mon_moi", "Bếp": "bep_mon_moi"}
TIN_MAC_DINH = "bh_mon_moi"


def _gon(s, dai=None):
	t = " ".join(str(s or "").split())
	return t[:dai] if dai else t


def doc_gia(v):
	"""Giá người gõ ("85.000", "85000 đ", 85000) ra số nguyên đồng, hoặc None khi
	ô trống. Chuỗi có chữ cái khác "đ", "vnd" thì ValueError. THUẦN."""
	if v is None:
		return None
	if isinstance(v, (int, float)):
		return int(round(v))
	t = str(v).strip().lower()
	if not t:
		return None
	t = re.sub(r"(vnđ|vnd|đ|₫)$", "", t).strip()
	t = t.replace(".", "").replace(",", "").replace(" ", "")
	if not t.isdigit():
		raise ValueError("Giá bán chỉ gồm chữ số, ví dụ 85.000.")
	return int(t)


def chuan_phieu(d):
	"""Đọc dữ liệu màn gửi lên. Trả (phiếu sạch, danh sách lỗi). THUẦN.

	Giá 0 là lỗi chứ không phải "chưa điền": món bán ra không có giá 0 (đọc
	bằng is None, luật 14)."""
	d = d or {}
	loi = []
	ten = _gon(d.get("ten_mon"), TOI_DA_TEN)
	if len(ten) < 3:
		loi.append("Gõ đủ tên món (ít nhất 3 chữ).")
	nhom = _gon(d.get("nhom"))
	if not nhom:
		loi.append("Chọn nhóm món.")
	try:
		gia = doc_gia(d.get("gia_ban"))
	except ValueError as e:
		gia = None
		loi.append(str(e))
	else:
		if gia is None:
			loi.append("Ghi giá bán. Bấm Dùng giá gợi ý nếu chưa chắc.")
		elif gia <= 0:
			loi.append("Giá bán phải lớn hơn 0 đ.")
	sach = {
		"ten_mon": ten,
		"nhom": nhom,
		"quy_cach": _gon(d.get("quy_cach"), 60),
		"gia_ban": gia,
		"anh": _gon(d.get("anh"), 300),
		"thanh_phan": str(d.get("thanh_phan") or "").strip()[:TOI_DA_CHU],
		"mo_ta": str(d.get("mo_ta") or "").strip()[:TOI_DA_CHU],
	}
	return sach, loi


def lam_tron(gia, buoc=BUOC_GIA):
	"""Làm tròn tới bội gần nhất của buoc (nửa thì lên). THUẦN."""
	if gia is None:
		return None
	return int((float(gia) + buoc / 2.0) // buoc * buoc)


def _trung_vi(ds):
	ds = sorted(ds)
	n = len(ds)
	if not n:
		return None
	return ds[n // 2] if n % 2 else (ds[n // 2 - 1] + ds[n // 2]) / 2.0


def _phan_vi(ds, p):
	ds = sorted(ds)
	if not ds:
		return None
	i = (len(ds) - 1) * p
	a = int(i)
	b = min(a + 1, len(ds) - 1)
	return ds[a] + (ds[b] - ds[a]) * (i - a)


def goi_y_gia(gia_nhom, mon_gan=None, so_mon_gan=3):
	"""Giá gợi ý cho món mới. THUẦN.

	gia_nhom: giá bán các món đang bán cùng nhóm (số > 0).
	mon_gan: [{"ma","ten","gia","muc"}] món có tên gần giống (danh_muc._tim_trung),
	muc càng cao càng giống.

	Có món gần tên mang giá thì lấy trung vị giá của tối đa so_mon_gan món giống
	nhất (món cùng loại bánh khác vị thường cùng giá, như hai Cinnamon Roll
	85.000 đ). Không có thì lấy trung vị cả nhóm. Khoảng thấp, cao là phân vị 25
	và 75 của nhóm (dưới 3 món thì lấy thấp nhất, cao nhất). Không có dữ liệu thì
	None: màn nói rõ là chưa gợi ý được, không bịa số."""
	nhom = [float(g) for g in (gia_nhom or []) if g is not None and float(g) > 0]
	gan = [m for m in (mon_gan or []) if m.get("gia") is not None and float(m.get("gia")) > 0]
	gan.sort(key=lambda m: (-int(m.get("muc") or 0), str(m.get("ten") or "")))
	gan = gan[:max(1, int(so_mon_gan or 3))]
	if gan:
		goc, nguon = _trung_vi([float(m["gia"]) for m in gan]), "gan"
	elif nhom:
		goc, nguon = _trung_vi(nhom), "nhom"
	else:
		return None
	if len(nhom) >= 3:
		thap, cao = _phan_vi(nhom, 0.25), _phan_vi(nhom, 0.75)
	elif nhom:
		thap, cao = min(nhom), max(nhom)
	else:
		thap = cao = None
	return {
		"gia": lam_tron(goc),
		"nguon": nguon,
		"thap": lam_tron(thap),
		"cao": lam_tron(cao),
		"so_mon_nhom": len(nhom),
		"mon_gan": [{"ma": m.get("ma"), "ten": m.get("ten"), "gia": int(float(m["gia"]))} for m in gan],
	}


def quyen(tt, la_duyet, cua_toi):
	"""Nút nào hiện trên phiếu cho người đang xem. THUẦN.

	tt None là phiếu mới chưa gửi. Người đề xuất sửa và gửi lại khi bị Trả lại,
	huỷ khi còn chờ hoặc bị trả. Kế toán duyệt hoặc trả lại khi phiếu chờ."""
	moi = tt is None
	return {
		"sua": bool(moi or (cua_toi and tt == TT_TRA)),
		"gui": bool(moi or (cua_toi and tt == TT_TRA)),
		"huy": bool(cua_toi and tt in (TT_CHO, TT_TRA)),
		"duyet": bool(la_duyet and tt == TT_CHO),
		"tra": bool(la_duyet and tt == TT_CHO),
	}


def ma_viec(tt, la_nhan_viec, cua_toi):
	"""Phiếu này có thành một dòng Việc cần làm cho người xem không. THUẦN."""
	if tt == TT_CHO:
		return bool(la_nhan_viec)
	if tt == TT_TRA:
		return bool(cua_toi)
	return False


def tin_cho_bo_phan(bo_phan):
	"""Mã tin Zalo cho bộ phận của người đề xuất (chuong.bo_phan_cua). THUẦN.

	bo_phan là tuple bộ phận hoặc TAT_CA ("*"). Không thuộc ba bộ phận có tin
	món mới thì về nhóm Bán hàng, nơi đọc tin này nhiều nhất."""
	if isinstance(bo_phan, str):
		bo_phan = (bo_phan,)
	for bp in ("Bếp", "Marketing", "Bán hàng, cửa hàng"):
		if bp in (bo_phan or ()):
			return TIN_BO_PHAN[bp]
	return TIN_MAC_DINH


def tin_da_duyet(bo_phan_nguoi_de_xuat):
	"""Các mã tin khi Kế toán đã tạo mã: Bán hàng, Marketing, và bộ phận người đề
	xuất nếu khác hai bộ phận đó. Không trùng. THUẦN."""
	ra = ["bh_mon_moi", "mkt_mon_moi"]
	rieng = tin_cho_bo_phan(bo_phan_nguoi_de_xuat)
	if rieng not in ra:
		ra.append(rieng)
	return ra


def dong_tin_cho(p, ten_nguoi):
	"""Dòng tin Zalo gửi Kế toán khi có đề xuất mới (Kế toán được xem tiền). THUẦN."""
	dong = ["Món: %s%s" % (p.get("ten_mon") or "", (", " + p["quy_cach"]) if p.get("quy_cach") else ""),
		"Nhóm: %s" % (p.get("nhom") or ""),
		"Giá người đề xuất chốt: %s đ" % tien(p.get("gia_ban")),
		"Người đề xuất: %s" % (ten_nguoi or "")]
	if p.get("thanh_phan"):
		dong.append("Thành phần: %s" % _gon(p["thanh_phan"], 200))
	return dong


def dong_tin_xong(p, ma, ten_nguoi):
	"""Dòng tin báo Bán hàng, Marketing khi món đã có mã. KHÔNG mang số tiền: tin
	của các bộ phận này bị cấm hiện tiền (kenh_zalo.BO_PHAN_DUOC_TIEN). THUẦN."""
	return ["%s · %s" % (ma, p.get("ten_mon") or ""),
		"Nhóm: %s" % (p.get("nhom") or ""),
		"Người đề xuất: %s" % (ten_nguoi or ""),
		"Giá bán và ảnh xem trên app, màn Đề xuất món mới."]


def tien(v):
	"""85000 -> "85.000". THUẦN."""
	try:
		return "{:,}".format(int(v or 0)).replace(",", ".")
	except (TypeError, ValueError):
		return "0"


def doc_json(s):
	if isinstance(s, dict):
		return s
	try:
		v = json.loads(s or "{}")
	except (TypeError, ValueError):
		v = {}
	return v if isinstance(v, dict) else {}


# ============================================================ PHẦN CHẠM HỆ

import frappe
from frappe.utils import cint, flt, getdate, now_datetime


def _vai():
	return set(frappe.get_roles())


def la_duyet(vai=None):
	return bool(VAI_DUYET & (vai if vai is not None else _vai()))


def la_nhan_viec(vai=None):
	return bool(VAI_NHAN_VIEC & (vai if vai is not None else _vai()))


def _kiem_dang_nhap():
	"""Mọi tài khoản dùng app (anh Việt 07/12/2026), trừ khách và tài khoản web."""
	u = frappe.session.user
	if not u or u == "Guest" or frappe.db.get_value("User", u, "user_type") != "System User":
		frappe.throw("Đăng nhập tài khoản nhân viên để gửi đề xuất món mới.", frappe.PermissionError)


def _kiem_duyet():
	if not la_duyet():
		frappe.throw("Chỉ Kế toán hoặc giám đốc duyệt được đề xuất món mới.", frappe.PermissionError)


def _doc_khoa(name):
	"""Đọc phiếu SAU khi khoá dòng: hai người bấm cùng lúc không cùng đi qua."""
	if not name or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (name,)):
		frappe.throw("Không thấy phiếu đề xuất %s." % (name or ""))
	return frappe.get_doc(DT, name)


def _luu(doc):
	doc.flags.vgb_de_xuat_mon = True
	if doc.is_new():
		doc.insert(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)


def _ten(user):
	if not user:
		return ""
	return frappe.db.get_value("User", user, "full_name") or user


def _nhom_ban_ra():
	"""Nhóm lá dưới "Bán ra" (cây nhóm 3 tầng): chỉ món bán cho khách."""
	from vagabond.ccdc_dung_ngay import NHOM_V524
	goc = frappe.db.get_value("Item Group", "Bán ra", ["lft", "rgt"], as_dict=True)
	loc = {"is_group": 0}
	if goc:
		loc.update({"lft": [">", goc.lft], "rgt": ["<", goc.rgt]})
	return [r.name for r in frappe.get_all("Item Group", filters=loc, fields=["name"], order_by="name asc",
		limit_page_length=0) if r.name != NHOM_V524]


def _kiem_nhom(nhom):
	if nhom not in set(_nhom_ban_ra()):
		frappe.throw('Nhóm "%s" không phải nhóm món bán ra. Chọn lại trong danh sách.' % nhom)


def _gia_nhom(nhom):
	"""Giá bán chung (Standard Selling) các món đang bán trong nhóm. Đọc hết, không
	LIMIT: nhóm lớn nhất của tiệm vài trăm món."""
	rows = frappe.db.sql("""
		select ip.price_list_rate from `tabItem Price` ip
		join `tabItem` i on i.name = ip.item_code
		where ip.selling = 1 and ip.price_list = 'Standard Selling' and ip.price_list_rate > 0
			and i.item_group = %s and i.disabled = 0 and i.is_sales_item = 1""", (nhom,))
	return [flt(r[0]) for r in rows]


def _gia_ma(ds_ma):
	if not ds_ma:
		return {}
	rows = frappe.get_all("Item Price", filters={"item_code": ["in", list(ds_ma)], "selling": 1,
		"price_list": "Standard Selling"}, fields=["item_code", "price_list_rate"], limit_page_length=0)
	return {r.item_code: flt(r.price_list_rate) for r in rows}


def _cho_man(doc, vai=None):
	vai = vai if vai is not None else _vai()
	cua_toi = doc.nguoi_de_xuat == frappe.session.user
	d = {
		"name": doc.name, "ten_mon": doc.ten_mon, "nhom": doc.nhom, "quy_cach": doc.quy_cach or "",
		"gia_ban": cint(doc.gia_ban), "gia_goi_y": cint(doc.gia_goi_y), "anh": doc.anh or "",
		"thanh_phan": doc.thanh_phan or "", "mo_ta": doc.mo_ta or "", "trang_thai": doc.trang_thai,
		"mau": MAU_TT.get(doc.trang_thai, "xam"), "ly_do_tra": doc.ly_do_tra or "", "ma_mon": doc.ma_mon or "",
		"nguoi_de_xuat": _ten(doc.nguoi_de_xuat), "nguoi_duyet": _ten(doc.nguoi_duyet),
		"ngay_gui": str(doc.ngay_gui or "")[:16], "ngay_duyet": str(doc.ngay_duyet or "")[:16],
		"quyen": quyen(doc.trang_thai, la_duyet(vai), cua_toi),
	}
	if d["quyen"]["duyet"]:
		d.update(_du_kien(doc.nhom))
	return d


def _du_kien(nhom):
	"""Tiền tố và mã máy sẽ cấp cho nhóm này (chỉ để xem, lúc Duyệt mới cấp thật)."""
	from vagabond import danh_muc
	tt = danh_muc.tien_to_nhom(nhom) if nhom else ""
	so = danh_muc._so_ke_tiep(tt) if tt else 0
	return {"tien_to": tt or "",
		"ma_du_kien": ("%s%s" % (tt, str(so).zfill(danh_muc.SO_CHU_SO))) if (tt and so) else ""}


# ------------------------------------------------------------ cửa cho màn

@frappe.whitelist()
def cai_dat():
	_kiem_dang_nhap()
	return {"nhom": _nhom_ban_ra(), "la_duyet": 1 if la_duyet() else 0, "trang_thai": list(TRANG_THAI)}


@frappe.whitelist()
def goi_y(nhom=None, ten=None, quy_cach=None):
	"""Giá gợi ý và món trùng tên, gọi khi người đề xuất gõ tên hay đổi nhóm."""
	_kiem_dang_nhap()
	from vagabond import danh_muc
	nhom = _gon(nhom)
	ten = _gon(ten)
	trung = danh_muc._tim_trung(ten=ten, quy_cach=quy_cach, nhom=nhom, loai="thanh_pham") if len(ten) >= 3 else []
	gia = _gia_ma([t["ma"] for t in trung])
	for t in trung:
		t["gia"] = gia.get(t["ma"])
	return {
		"gia": goi_y_gia(_gia_nhom(nhom) if nhom else [], [t for t in trung if not t.get("tat")]),
		"trung": trung,
	}


@frappe.whitelist()
def danh_sach(trang_thai=None, nhom=None, ky=None, tu=None, den=None, tim=None, trang=1, so_dong=30):
	"""Danh sách đề xuất. Kế toán và giám đốc thấy hết; người khác thấy phiếu của mình.
	Đếm chip trạng thái và nhóm bằng SQL trên CẢ sổ theo các bộ lọc còn lại, không
	đếm trên trang đang hiện."""
	_kiem_dang_nhap()
	from frappe.utils import nowdate
	from vagabond.khung.cong_cu_ds import khoang_ky
	tu, den = khoang_ky(ky, nowdate(), tu, den)
	vai = _vai()
	dk, ts = ["1=1"], []
	if not la_duyet(vai):
		dk.append("nguoi_de_xuat=%s")
		ts.append(frappe.session.user)
	if tu:
		dk.append("date(ngay_gui) >= %s")
		ts.append(str(getdate(tu)))
	if den:
		dk.append("date(ngay_gui) <= %s")
		ts.append(str(getdate(den)))
	tim = _gon(tim)
	if tim:
		dk.append("(ten_mon like %s or ifnull(ma_mon,'') like %s or name like %s)")
		ts += ["%" + tim + "%"] * 3
	nen, ts_nen = " and ".join(dk), list(ts)

	def dem(cot, them, ts_them):
		rows = frappe.db.sql("select %s, count(*) from `tab%s` where %s group by %s" % (cot, DT, " and ".join([nen] + them), cot),
			tuple(ts_nen + ts_them))
		return {r[0]: cint(r[1]) for r in rows}

	m, v = dk_sql("nhom", nhom)
	them_nhom, ts_nhom = ([m], [v]) if m else ([], [])
	m, v = dk_sql("trang_thai", trang_thai, TRANG_THAI)
	them_tt, ts_tt = ([m], [v]) if m else ([], [])
	dem_tt = dem("trang_thai", them_nhom, ts_nhom)
	dem_nhom = dem("nhom", them_tt, ts_tt)
	so = max(1, min(100, cint(so_dong) or 30))
	trang = max(1, cint(trang) or 1)
	rows = frappe.db.sql("select name from `tab%s` where %s order by field(trang_thai,%%s,%%s,%%s,%%s), modified desc limit %%s offset %%s"
		% (DT, " and ".join([nen] + them_nhom + them_tt)),
		tuple(ts_nen + ts_nhom + ts_tt + [TT_TRA, TT_CHO, TT_XONG, TT_HUY, so + 1, (trang - 1) * so]))
	ten = [r[0] for r in rows]
	ds = [_cho_man(frappe.get_doc(DT, n), vai) for n in ten[:so]]
	return {"ds": ds, "con_nua": 1 if len(ten) > so else 0, "dem_tt": dem_tt, "dem_nhom": dem_nhom,
		"la_duyet": 1 if la_duyet(vai) else 0}


@frappe.whitelist()
def chi_tiet(name):
	_kiem_dang_nhap()
	doc = frappe.get_doc(DT, name)
	if not la_duyet() and doc.nguoi_de_xuat != frappe.session.user:
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	return _cho_man(doc)


@frappe.whitelist()
def ma_du_kien(nhom):
	"""Kế toán đổi nhóm trên phiếu: mã dự kiến của nhóm mới."""
	_kiem_duyet()
	_kiem_nhom(nhom)
	return _du_kien(nhom)


@frappe.whitelist(methods=["POST"])
def gui(du_lieu=None, name=None):
	"""Gửi Kế toán: phiếu mới, hoặc gửi lại phiếu bị Trả lại (chỉ người đề xuất)."""
	_kiem_dang_nhap()
	p, loi = chuan_phieu(doc_json(du_lieu))
	if not loi:
		try:
			_kiem_nhom(p["nhom"])
		except frappe.ValidationError as e:
			loi.append(str(e))
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	if name:
		doc = _doc_khoa(name)
		if doc.nguoi_de_xuat != frappe.session.user or doc.trang_thai != TT_TRA:
			frappe.throw("Chỉ người đề xuất gửi lại được phiếu đang Trả lại.")
	else:
		doc = frappe.new_doc(DT)
		doc.nguoi_de_xuat = frappe.session.user
	doc.update(p)
	try:
		g = goi_y_gia(_gia_nhom(p["nhom"]))
		doc.gia_goi_y = (g or {}).get("gia") or 0
	except Exception:
		doc.gia_goi_y = 0
	doc.trang_thai = TT_CHO
	doc.ngay_gui = now_datetime()
	_luu(doc)
	from vagabond import kenh_zalo, viec_tu_dong as vtd
	kenh_zalo.bao_hoac_ghi_loi("viec", "ban_hang", "Đề xuất món mới chờ tạo mã", dong_tin_cho(p, _ten(doc.nguoi_de_xuat)),
		link=vtd._url("/de-xuat-mon-moi"), khoa="dxm_cho:%s:%s" % (doc.name, doc.modified), nguon=doc.name, ma_tin="kt_mon_moi_cho")
	return _cho_man(doc)


def _bo_phan_nguoi(user):
	from vagabond import chuong, nguoi_dung
	return chuong.bo_phan_cua(nguoi_dung._bo_phan_cua(user))


def _bao_bo_phan(ma_tin, loai, tieu_de, dong, khoa, nguon, nguoi=None):
	"""Một tin cho nhóm Bán hàng, Marketing hoặc Bếp. Mỗi nhánh ghi mã tin bằng chữ:
	ca thu_tin_zalo_604 dò mã nguồn để chốt mỗi tin có nơi phát thật.
	nguoi (v1232): người đề xuất, tin Marketing trả lại báo đúng người đó; trống thì mọi người Marketing."""
	from vagabond import kenh_zalo, nguoi_giu, viec_tu_dong as vtd
	link = vtd._url("/de-xuat-mon-moi")
	if ma_tin == "bep_mon_moi":
		return kenh_zalo.bao_hoac_ghi_loi(loai, "ban_hang", tieu_de, dong, link=link, khoa=khoa, nguon=nguon, ma_tin="bep_mon_moi")
	if ma_tin == "mkt_mon_moi":
		return kenh_zalo.bao_hoac_ghi_loi(loai, "ban_hang", tieu_de, dong, link=link, khoa=khoa, nguon=nguon, ma_tin="mkt_mon_moi",
			nguoi_giu=[nguoi] if nguoi else nguoi_giu.nhom_marketing())
	return kenh_zalo.bao_hoac_ghi_loi(loai, "ban_hang", tieu_de, dong, link=link, khoa=khoa, nguon=nguon, ma_tin="bh_mon_moi")


@frappe.whitelist(methods=["POST"])
def duyet(name, nhom=None, tien_to=None):
	"""Kế toán duyệt: máy cấp mã bằng danh_muc.mo_ma (một nguồn với màn Danh mục sản
	phẩm), giá là giá người đề xuất chốt, ảnh của phiếu. Nhóm Kế toán đổi được."""
	_kiem_duyet()
	doc = _doc_khoa(name)
	if doc.trang_thai != TT_CHO:
		frappe.throw("Phiếu này đang %s, không còn chờ duyệt. Tải lại màn." % doc.trang_thai)
	nhom = _gon(nhom) or doc.nhom
	_kiem_nhom(nhom)
	from vagabond import danh_muc
	kq = danh_muc.mo_ma(nhom=nhom, loai="thanh_pham", ten=doc.ten_mon, quy_cach=doc.quy_cach,
		gia_ban=cint(doc.gia_ban), mo_ta=doc.mo_ta, tien_to=tien_to, anh=doc.anh)
	doc.nhom = nhom
	doc.ma_mon = kq["ma"]
	doc.trang_thai = TT_XONG
	doc.nguoi_duyet = frappe.session.user
	doc.ngay_duyet = now_datetime()
	_luu(doc)
	p = {"ten_mon": kq["ten"], "nhom": nhom}
	for ma_tin in tin_da_duyet(_bo_phan_nguoi(doc.nguoi_de_xuat)):
		_bao_bo_phan(ma_tin, "thong_bao", "Món mới đã có mã", dong_tin_xong(p, kq["ma"], _ten(doc.nguoi_de_xuat)),
			"dxm_xong:%s:%s" % (doc.name, ma_tin), doc.name)
	ra = _cho_man(doc)
	ra["vua_tao"] = kq
	return ra


@frappe.whitelist(methods=["POST"])
def tra_lai(name, ly_do=None):
	_kiem_duyet()
	ly_do = str(ly_do or "").strip()[:TOI_DA_CHU]
	if not ly_do:
		frappe.throw("Ghi rõ người đề xuất cần sửa gì.")
	doc = _doc_khoa(name)
	if doc.trang_thai != TT_CHO:
		frappe.throw("Chỉ trả lại được phiếu đang Chờ Kế toán.")
	doc.trang_thai = TT_TRA
	doc.ly_do_tra = ly_do
	doc.nguoi_duyet = frappe.session.user
	_luu(doc)
	_bao_bo_phan(tin_cho_bo_phan(_bo_phan_nguoi(doc.nguoi_de_xuat)), "viec", "Kế toán trả lại đề xuất món %s" % doc.ten_mon,
		[ly_do, "Người đề xuất: %s" % _ten(doc.nguoi_de_xuat)], "dxm_tra:%s:%s" % (doc.name, doc.modified), doc.name,
		nguoi=doc.nguoi_de_xuat)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def huy(name):
	_kiem_dang_nhap()
	doc = _doc_khoa(name)
	if doc.nguoi_de_xuat != frappe.session.user or doc.trang_thai not in (TT_CHO, TT_TRA):
		frappe.throw("Chỉ người đề xuất huỷ được phiếu chưa tạo mã.")
	doc.trang_thai = TT_HUY
	_luu(doc)
	return _cho_man(doc)


def viec(vai, nguoi=None):
	"""Dòng Việc cần làm: Kế toán thấy phiếu Chờ Kế toán; người đề xuất thấy phiếu
	của mình bị Trả lại. Lọc ngay trong câu đọc, không lọc sau LIMIT."""
	from vagabond import viec_tu_dong as vtd
	nguoi = nguoi or frappe.session.user
	nhan = la_nhan_viec(set(vai or ()))
	loc = [{"trang_thai": TT_TRA, "nguoi_de_xuat": nguoi}]
	if nhan:
		loc.append({"trang_thai": TT_CHO})
	dong = []
	for f in loc:
		dong += frappe.get_all(DT, filters=f, fields=["name", "ten_mon", "nhom", "trang_thai", "nguoi_de_xuat", "modified"],
			order_by="modified asc", limit_page_length=0)
	ra = []
	for r in sorted(dong, key=lambda r: str(r.modified)):
		if not ma_viec(r.trang_thai, nhan, r.nguoi_de_xuat == nguoi):
			continue
		d = vtd.dong_viec("de_xuat_mon", r.name, r.trang_thai,
			"%s · %s · %s" % (r.ten_mon or "", r.nhom or "", _ten(r.nguoi_de_xuat)), str(r.modified)[:10], False)
		d["ben_cho"] = "Kế toán" if r.trang_thai == TT_CHO else ""
		ra.append(d)
	return ra


def co_viec(nguoi, vai):
	"""Người này có dòng Việc cần làm loại món mới không (cổng vào màn cho người
	không mang vai bán hàng)."""
	if la_nhan_viec(set(vai or ())):
		return True
	return bool(frappe.db.exists(DT, {"trang_thai": TT_TRA, "nguoi_de_xuat": nguoi}))
