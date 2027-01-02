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

v1307 (anh Việt 31/12/2026): một phiếu nhiều size, mỗi size một giá, duyệt ra mỗi size
một mã. Size chọn trong khuôn (size_mon), không gõ tự do; size, giá, thành phần gợi ý
từ các món tương tự đang bán.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import json
import re

from vagabond import an_toan_mon, chuan_bao_quan, ma_theo_set, size_mon
from vagabond.bo_loc_luu import dk_sql

# ------------------------------------------------------------ phần thuần

DT = "Vagabond De Xuat Mon"
DT_SIZE = "Vagabond De Xuat Mon Size"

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
TOI_DA_VI = 300
KENH = (("quay", "Tại quầy"), ("web", "Trang đặt bánh"), ("app_giao", "GrabFood, ShopeeFood"))
O_KHACH = ("cau_vi", "di_ung", "moc_han", "bao_quan", "kenh_ban")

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

	Mô tả không còn ô gõ (v1307): mã mới lấy tên món làm mô tả như trước nay.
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
	k_ten = size_mon.tach_ten(ten)[1]
	# Tên ghi "hộp 6 cái" là bán theo set: gui() báo cách khai combo, không mời chuyển xuống mục Size.
	if k_ten and not ma_theo_set.doc_nhom(nhom, ten):
		loi.append("Tên món đang ghi %s. Tên chỉ ghi tên món, còn size thì chọn ở mục Size và giá." % size_mon.ngan(k_ten).lower())
	dong, loi_size = doc_cac_size(d)
	loi += loi_size
	gia = [x["gia_ban"] for x in dong if x["gia_ban"] is not None]
	sach = {
		"ten_mon": ten,
		"nhom": nhom,
		"quy_cach": quy_cach_gon(dong),
		"gia_ban": min(gia) if gia else None,
		"cac_size": dong,
		"anh": _gon(d.get("anh"), 300),
		"thanh_phan": "; ".join(size_mon.tach_thanh_phan(d.get("thanh_phan")))[:TOI_DA_CHU],
	}
	ngay = _gon(d.get("ngay_ban"), 10)
	if ngay:
		try:
			sach["ngay_ban"] = datetime.date.fromisoformat(ngay)
		except ValueError:
			loi.append("Chọn lại ngày mở bán.")
	else:
		sach["ngay_ban"] = None
	# Phần khách đọc: không bắt buộc. Đủ thì hệ thống tự đưa bánh lên web đúng ngày mở bán (mon_moi_web.py).
	sach["cau_vi"] = _gon(d.get("cau_vi"), TOI_DA_VI)
	sach["anh_web"] = 1 if str(d.get("anh_web") or "0") not in ("0", "false", "False") and sach["anh"] else 0
	try:
		sach.update(an_toan_mon.chuan_xac_nhan(d))
	except ValueError as e:
		loi.append(str(e))
	sach["kenh_ban"] = chuan_kenh(d.get("kenh_ban"))
	return sach, loi


def chuan_kenh(s):
	"""THUẦN: các kênh bán món này. Trống, hoặc đủ mọi kênh, là bán mọi kênh."""
	co = {x.strip() for x in str(s or "").split(",")}
	ra = [k for k, _t in KENH if k in co]
	return "" if len(ra) == len(KENH) else ",".join(ra)


def ban_o(kenh_ban, kenh):
	"""THUẦN: món có bán ở kênh này không."""
	return not (kenh_ban or "").strip() or kenh in kenh_ban.split(",")


def quy_cach_gon(dong):
	"""Ô quy cách của phiếu: một size thì đúng chữ gắn vào tên mã, nhiều size thì chữ gọn. THUẦN."""
	return size_mon.nhan(dong[0]["k"]) if len(dong) == 1 else size_mon.gop_ngan([x["k"] for x in dong])


def doc_cac_size(d):
	"""Đọc các dòng size và giá. Trả ([{"k","gia_ban"}] từ nhỏ tới lớn, danh sách lỗi). THUẦN.

	Bản app cũ còn mở gửi một ô quy_cach và một giá: đọc ra đúng một size thì nhận, gộp
	nhiều size hay không đọc được thì báo tải lại app."""
	loi, dong = [], d.get("cac_size")
	if dong is None:
		ds = size_mon.doc(d.get("quy_cach"))
		if ds is None or len(ds) > 1:
			return [], ["Mỗi size là một dòng với giá riêng. Tải lại app rồi chọn từng size."]
		dong = [{"k": ds[0] if ds else size_mon.MOT_CO, "gia_ban": d.get("gia_ban")}]
	dong = [x for x in dong if isinstance(x, dict)] if isinstance(dong, list) else []
	if not dong:
		loi.append("Chọn ít nhất một size, hoặc Một cỡ.")
	if len(dong) > size_mon.TOI_DA_SIZE:
		loi.append("Một phiếu tối đa %d size." % size_mon.TOI_DA_SIZE)
	ra, co = [], set()
	for x in dong[:size_mon.TOI_DA_SIZE]:
		k = size_mon.khoa(x.get("k"))
		if k is None:
			loi.append("Có size không đúng khuôn. Bỏ dòng đó rồi chọn lại.")
			continue
		dau = size_mon.ngan(k) + ": " if len(dong) > 1 else ""
		if k in co:
			loi.append("%s bị chọn hai lần." % size_mon.ngan(k))
			continue
		co.add(k)
		gia = None
		try:
			gia = doc_gia(x.get("gia_ban"))
		except ValueError as e:
			loi.append(dau + str(e))
		else:
			if gia is None:
				loi.append(dau + "Ghi giá bán. Bấm giá gợi ý nếu chưa chắc.")
			elif gia <= 0:
				loi.append(dau + "Giá bán phải lớn hơn 0 đ.")
		ra.append({"k": k, "gia_ban": gia})
	if size_mon.MOT_CO in co and len(co) > 1:
		loi.append("Đã chọn size thì bỏ dòng Một cỡ.")
	ra.sort(key=lambda x: size_mon.thu_tu(x["k"]))
	return ra, loi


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
	size = p.get("cac_size") or []
	nhieu = len(size) > 1
	qc = p.get("quy_cach") if not nhieu else ""
	dong = ["Món: %s%s" % (p.get("ten_mon") or "", (", " + qc) if qc else ""), "Nhóm: %s" % (p.get("nhom") or "")]
	if nhieu:
		dong.append("%d size, giá người đề xuất chốt:" % len(size))
		dong += ["- %s: %s đ" % (size_mon.ngan(x["k"]), tien(x["gia_ban"])) for x in size]
	else:
		dong.append("Giá người đề xuất chốt: %s đ" % tien(p.get("gia_ban")))
	dong.append("Người đề xuất: %s" % (ten_nguoi or ""))
	if p.get("thanh_phan"):
		dong.append("Thành phần: %s" % _gon(p["thanh_phan"], 200))
	return dong


def dong_tin_xong(p, ma, ten_nguoi):
	"""Dòng tin báo Bán hàng, Marketing khi món đã có mã. KHÔNG mang số tiền: tin
	của các bộ phận này bị cấm hiện tiền (kenh_zalo.BO_PHAN_DUOC_TIEN). THUẦN.

	ma: một mã, hoặc danh sách (mã, tên) khi phiếu có nhiều size."""
	cac = ma if isinstance(ma, (list, tuple)) else [(ma, p.get("ten_mon") or "")]
	return ["%s · %s" % (m, t) for m, t in cac] + [
		"Nhóm: %s" % (p.get("nhom") or ""),
		"Người đề xuất: %s" % (ten_nguoi or ""),
		"Giá bán và ảnh xem trên app, màn Đề xuất món mới."]


def tien(v):
	"""85000 -> "85.000". THUẦN."""
	try:
		return "{:,}".format(int(v or 0)).replace(",", ".")
	except (TypeError, ValueError):
		return "0"


def doc_ds(s):
	"""Danh sách từ chuỗi JSON, hỏng thì rỗng. THUẦN."""
	if isinstance(s, str):
		try:
			s = json.loads(s or "[]")
		except ValueError:
			s = []
	return s if isinstance(s, list) else []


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
		limit_page_length=0) if r.name not in (NHOM_V524, ma_theo_set.NHOM_COMBO)]


def _kiem_nhom(nhom):
	if nhom not in set(_nhom_ban_ra()):
		frappe.throw('Nhóm "%s" không phải nhóm món bán ra. Chọn lại trong danh sách.' % nhom)


def _mon_ban():
	"""Mọi mã đang bán kèm giá bán chung, mới nhất trước: một lần đọc cho mọi gợi ý. Không
	LIMIT, danh mục bán ra vài trăm tới một nghìn mã."""
	rows = frappe.db.sql("""
		select i.name as ma, i.item_name as ten, i.item_group as nhom, i.image as anh,
			(select max(ip.price_list_rate) from `tabItem Price` ip where ip.item_code = i.name
				and ip.selling = 1 and ip.price_list = 'Standard Selling') as gia
		from `tabItem` i where i.disabled = 0 and i.is_sales_item = 1
		order by i.creation desc, i.name desc""", as_dict=True)
	return [dict(r, gia=flt(r.gia)) for r in rows]


def _da_co(ten, mon):
	"""{khoá size: mã} các size của đúng tên món này đã có mã đang bán."""
	from vagabond.tim_kiem import chuan
	goc = chuan(size_mon.tach_ten(ten)[0])
	ra = {}
	for d in mon if len(goc) >= 3 else ():
		t, k = size_mon.tach_ten(d["ten"])
		if chuan(t) == goc:
			ra.setdefault(k, d["ma"])
	return ra


def _gia_goi_y(ten, nhom, mon):
	"""(món cùng nhóm xếp theo độ giống, giá gợi ý từng size, giá gợi ý chung). Một nguồn
	cho màn và cho ô giá gợi ý lưu lúc gửi."""
	cung = [d for d in mon if nhom and d["nhom"] == nhom]
	giong = size_mon.xep_giong(size_mon.tach_ten(ten)[0], size_mon.gom_mon(cung))
	return giong, size_mon.gia_tung_size(giong), goi_y_gia([d["gia"] for d in cung])


def _dong_size(doc):
	"""Các dòng size của phiếu cho màn. Phiếu trước v1307 không có bảng con: đọc ô quy cách.

	k là None khi chữ cũ không đọc ra size ("30 x 11 cm"). gop = 1 khi phiếu cũ chưa duyệt
	ghi gộp nhiều size với một giá: tách dòng cho người đề xuất ghi giá, chưa duyệt được."""
	if doc.get("cac_size"):
		return [{"k": x.khoa_size or size_mon.MOT_CO, "nhan": x.quy_cach or "", "ngan": size_mon.ngan(x.khoa_size),
			"gia_ban": cint(x.gia_ban), "gia_goi_y": cint(x.gia_goi_y), "ma_mon": x.ma_mon or ""} for x in doc.cac_size], 0
	ds = size_mon.doc(doc.quy_cach)
	if ds and len(ds) > 1 and doc.trang_thai in (TT_CHO, TT_TRA):
		return [{"k": k, "nhan": size_mon.nhan(k), "ngan": size_mon.ngan(k), "gia_ban": None, "gia_goi_y": 0, "ma_mon": ""}
			for k in sorted(ds, key=size_mon.thu_tu)], 1
	k = size_mon.MOT_CO if ds == [] else (ds[0] if ds and len(ds) == 1 else None)
	return [{"k": k, "nhan": size_mon.nhan(k) or doc.quy_cach or "", "ngan": size_mon.ngan(k) if k is not None else doc.quy_cach,
		"gia_ban": cint(doc.gia_ban), "gia_goi_y": cint(doc.gia_goi_y), "ma_mon": doc.ma_mon or ""}], 0


def _cho_man(doc, vai=None):
	vai = vai if vai is not None else _vai()
	cua_toi = doc.nguoi_de_xuat == frappe.session.user
	size, gop = _dong_size(doc)
	d = {
		"name": doc.name, "ten_mon": doc.ten_mon, "nhom": doc.nhom, "quy_cach": doc.quy_cach or "",
		"gia_ban": cint(doc.gia_ban), "gia_goi_y": cint(doc.gia_goi_y), "anh": doc.anh or "",
		"cac_size": size, "gop": gop, "nhac": [] if gop else size_mon.nhac_gia([x for x in size if x["k"] is not None]),
		"thanh_phan": doc.thanh_phan or "", "mo_ta": doc.mo_ta or "", "ngay_ban": str(doc.get("ngay_ban") or ""), "trang_thai": doc.trang_thai,
		"mau": MAU_TT.get(doc.trang_thai, "xam"), "ly_do_tra": doc.ly_do_tra or "", "ma_mon": doc.ma_mon or "",
		"nguoi_de_xuat": _ten(doc.nguoi_de_xuat), "nguoi_duyet": _ten(doc.nguoi_duyet),
		"ngay_gui": str(doc.ngay_gui or "")[:16], "ngay_duyet": str(doc.ngay_duyet or "")[:16],
		"quyen": quyen(doc.trang_thai, la_duyet(vai), cua_toi),
		"han_gio": cint(doc.get("han_gio")), "anh_web": cint(doc.get("anh_web")),
	}
	d.update({o: doc.get(o) or "" for o in O_KHACH})
	if doc.trang_thai == TT_XONG and (la_duyet(vai) or cua_toi):
		from vagabond import mon_moi
		d["the_mon"] = mon_moi._the_dang_ghim(doc.ten_mon) or ""
	if d["quyen"]["duyet"]:
		d.update(_du_kien(doc.nhom, len(size)))
	return d


def _du_kien(nhom, so_ma=1):
	"""Tiền tố và các mã máy sẽ cấp cho nhóm này (chỉ để xem, lúc Duyệt mới cấp thật)."""
	from vagabond import danh_muc
	tt = danh_muc.tien_to_nhom(nhom) if nhom else ""
	so = danh_muc._so_ke_tiep(tt) if tt else 0
	ds = ["%s%s" % (tt, str(so + i).zfill(danh_muc.SO_CHU_SO)) for i in range(max(1, so_ma))] if (tt and so) else []
	return {"tien_to": tt or "", "ma_du_kien": ds[0] if ds else "", "ds_ma_du_kien": ds}


# ------------------------------------------------------------ cửa cho màn

@frappe.whitelist()
def cai_dat():
	_kiem_dang_nhap()
	return {"nhom": _nhom_ban_ra(), "la_duyet": 1 if la_duyet() else 0, "trang_thai": list(TRANG_THAI),
		"size": size_mon.khuon(), "nhom_hop": ma_theo_set.NHOM_HOP_MUA, "kenh": [{"ma": a, "ten": b} for a, b in KENH], "an_toan": danh_muc_khach()}


def danh_muc_khach():
	"""Lựa chọn dị ứng, hạn dùng, bảo quản của an_toan_mon, bỏ phần Khác."""
	dm = an_toan_mon.danh_muc()
	return {"di_ung": dm["di_ung"], "moc": dm["moc"], "bao_quan": dm["bao_quan"], "gio": dm["chang"][0]["chip"]}


def _an_toan_goi_y(giong, thanh_phan, ten="", nhom=""):
	"""Dị ứng đoán theo tên thành phần; hạn dùng, bảo quản theo chuẩn của nhóm bánh, không có thì chép món giống nhất đã khai. Chỉ là gợi ý, người lập bấm mới nhận."""
	tp = {g for x in size_mon.tach_thanh_phan(thanh_phan) for g in an_toan_mon.goi_y_di_ung_nl(x)}
	ra = {"di_ung": [m for m in an_toan_mon.MA_DI_UNG if m in tp], "mon": chuan_bao_quan.de_xuat(ten, nhom)}
	if ra["mon"]:
		return ra
	cua = {x["ma"]: m["ten"] for m in giong for x in m["sizes"]}
	if cua and an_toan_mon._co_o(an_toan_mon.O_AN_TOAN):
		co = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", list(cua)], an_toan_mon.O_AN_TOAN: ["is", "set"]}, fields=["name"] + [o for o in (an_toan_mon.O_AN_TOAN, an_toan_mon.O_GIO) if an_toan_mon._co_o(o)], limit_page_length=0)}
		for ma, ten in cua.items():
			tt = an_toan_mon.doc_o(co[ma].get(an_toan_mon.O_AN_TOAN)) if ma in co else {}
			gio = an_toan_mon.gio_chinh(co[ma], tt) if tt else None
			if gio and tt["moc"] and tt["bao_quan"] and an_toan_mon.KHAC not in (tt["moc"], tt["bao_quan"]):
				ra["mon"] = {"ten": ten, "moc_han": tt["moc"], "bao_quan": tt["bao_quan"], "han_gio": gio}
				break
	return ra


def _theo_set(nhom, ten, dong):
	"""Tên món hoặc một size đang ghi nhiều cái gộp lại: trả lời chỉ dẫn mở mã một cái và khai
	combo. Cùng phép với danh_muc.mo_ma, báo sớm lúc đang gõ."""
	from vagabond import danh_muc
	loai = danh_muc._loai("thanh_pham")
	for k in [size_mon.MOT_CO] + [x["k"] for x in dong]:
		kq = ma_theo_set.xet(nhom, danh_muc._ten_day_du(loai, ten, size_mon.nhan(k)))
		if kq:
			return dict(kq, o_ten=0 if k else 1)
	return None


@frappe.whitelist()
def goi_y(nhom=None, ten=None, quy_cach=None, cac_size=None, het=0, thanh_phan=None):
	"""Mọi gợi ý của phiếu đang soạn, đọc từ các món đang bán: nhóm nên chọn, món tương tự
	kèm size và giá, size nhóm này hay bán, giá từng size, size đã có mã, thành phần hay
	dùng, và câu nhắc soát giá. het=1: trả đủ món cùng nhóm cho ô chọn món tương tự."""
	_kiem_dang_nhap()
	from vagabond import danh_muc
	nhom, ten = _gon(nhom), _gon(ten, TOI_DA_TEN)
	goc, k_ten = size_mon.tach_ten(ten)
	mon = _mon_ban()
	giong, gia_size, chung = _gia_goi_y(ten, nhom, mon)
	da_co = _da_co(ten, mon)
	trung = danh_muc._tim_trung(ten=ten, quy_cach=quy_cach, nhom=nhom, loai="thanh_pham") if len(ten) >= 3 else []
	gia = {d["ma"]: d["gia"] for d in mon}
	trung = [dict(t, gia=gia.get(t["ma"])) for t in trung if t["ma"] not in da_co.values()]
	dong = [{"k": x["k"], "gia_ban": x["gia_ban"], "gia_goi_y": (gia_size.get(x["k"]) or {}).get("gia")}
		for x in doc_cac_size({"cac_size": doc_ds(cac_size)})[0]]
	nhom_ban = set(_nhom_ban_ra())
	theo_set = _theo_set(nhom, ten, dong)
	tp = frappe.get_all(DT, filters={"nhom": nhom, "trang_thai": ["!=", TT_HUY], "thanh_phan": ["is", "set"]},
		pluck="thanh_phan", limit_page_length=0) if nhom else []
	return {
		"gia": chung,
		"trung": trung,
		"mon": [{"ten": m["ten"], "anh": m["anh"], "giong": m["giong"],
			"sizes": [{"k": x["k"], "ngan": size_mon.ngan(x["k"]), "gia": x["gia"]} for x in m["sizes"]]}
			for m in (giong if cint(het) else giong[:3])],
		"so_mon": len(giong),
		"size": [x for x in size_mon.size_quen(giong) if nhom == ma_theo_set.NHOM_HOP_MUA or not x["k"].startswith("cai:")],
		"theo_set": theo_set,
		"gia_size": gia_size,
		"da_co": da_co,
		"nhom_goi_y": [n for n in size_mon.nhom_hop(ten, [d for d in mon if d["nhom"] in nhom_ban]) if n != nhom],
		"dau_ten": size_mon.dau_ten(giong),
		"ten_goc": goc if k_ten and not theo_set else "",
		"size_ten": {"k": k_ten, "ngan": size_mon.ngan(k_ten)} if k_ten and not theo_set else None,
		"thanh_phan": size_mon.thanh_phan_hay_dung(tp),
		"nhac": size_mon.nhac_gia(dong),
		"an_toan": _an_toan_goi_y(giong, thanh_phan, ten, nhom),
	}


@frappe.whitelist()
def thanh_phan_goi_y():
	"""Tên thành phần để chọn thay vì gõ: thành phần các đề xuất trước đã ghi, rồi tên nguyên
	liệu và bán thành phẩm đang dùng. Chỉ tên, không số lượng, không giá."""
	_kiem_dang_nhap()
	from vagabond.de_xuat_cong_thuc import NHOM_NL_CONG_THUC
	truoc = frappe.get_all(DT, filters={"trang_thai": ["!=", TT_HUY], "thanh_phan": ["is", "set"]}, pluck="thanh_phan",
		limit_page_length=0)
	ten = frappe.db.sql_list("""select distinct i.item_name from `tabItem` i join `tabItem Group` g on g.name = i.item_group
		where i.disabled = 0 and exists (select 1 from `tabItem Group` c where c.name in %(goc)s
			and g.lft >= c.lft and g.rgt <= c.rgt) order by i.item_name""", {"goc": tuple(NHOM_NL_CONG_THUC)})
	return size_mon.tach_thanh_phan("\n".join(size_mon.thanh_phan_hay_dung(truoc, 500) + [t.replace(",", " ").replace(";", " ") for t in ten if t]))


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
		dk.append("(ten_mon like %s or ifnull(ma_mon,'') like %s or name like %s"
			" or name in (select parent from `tab" + DT_SIZE + "` where ma_mon like %s))")
		ts += ["%" + tim + "%"] * 4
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
def ma_du_kien(nhom, so_ma=1):
	"""Kế toán đổi nhóm trên phiếu: mã dự kiến của nhóm mới, mỗi size một mã."""
	_kiem_duyet()
	_kiem_nhom(nhom)
	return _du_kien(nhom, min(size_mon.TOI_DA_SIZE, max(1, cint(so_ma) or 1)))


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
	if p.get("ngay_ban") and p["ngay_ban"] < getdate():
		loi.append("Ngày mở bán đã qua. Chọn lại từ hôm nay trở đi.")
	if not loi:
		theo_set = _theo_set(p["nhom"], p["ten_mon"], p["cac_size"])
		if theo_set:
			loi.append(theo_set["cau"])
	mon = _mon_ban() if not loi else []
	if not loi:
		co = _da_co(p["ten_mon"], mon)
		loi += ["%s đã có mã %s. Bỏ size này, hoặc sửa tên món." % (size_mon.ngan(x["k"]), co[x["k"]]) for x in p["cac_size"] if x["k"] in co]
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	if name:
		doc = _doc_khoa(name)
		if doc.nguoi_de_xuat != frappe.session.user or doc.trang_thai != TT_TRA:
			frappe.throw("Chỉ người đề xuất gửi lại được phiếu đang Trả lại.")
	else:
		doc = frappe.new_doc(DT)
		doc.nguoi_de_xuat = frappe.session.user
	gia_size = _gia_goi_y(p["ten_mon"], p["nhom"], mon)[1]
	doc.update({k: v for k, v in p.items() if k != "cac_size"})
	doc.mo_ta = ""
	doc.set("cac_size", [{"khoa_size": x["k"], "quy_cach": size_mon.nhan(x["k"]), "gia_ban": x["gia_ban"],
		"gia_goi_y": (gia_size.get(x["k"]) or {}).get("gia") or 0} for x in p["cac_size"]])
	doc.gia_goi_y = doc.cac_size[0].gia_goi_y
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
	size, gop = _dong_size(doc)
	if gop:
		frappe.throw(size_mon.cau_gop(doc.quy_cach))
	# Mỗi size một mã, cùng một giao dịch: size nào không tạo được thì cả phiếu lùi lại,
	# không có phiếu nửa có mã nửa không.
	cac = [danh_muc.mo_ma(nhom=nhom, loai="thanh_pham", ten=doc.ten_mon, quy_cach=x["nhan"], gia_ban=x["gia_ban"],
		mo_ta=doc.mo_ta, tien_to=tien_to, anh=doc.anh) for x in size]
	for dong, kq in zip(doc.get("cac_size") or [], cac):
		dong.ma_mon = kq["ma"]
	doc.nhom = nhom
	doc.ma_mon = cac[0]["ma"]
	doc.trang_thai = TT_XONG
	doc.nguoi_duyet = frappe.session.user
	doc.ngay_duyet = now_datetime()
	_luu(doc)
	p = {"ten_mon": doc.ten_mon, "nhom": nhom}
	ma_ten = [(kq["ma"], kq["ten"]) for kq in cac]
	for ma_tin in tin_da_duyet(_bo_phan_nguoi(doc.nguoi_de_xuat)):
		_bao_bo_phan(ma_tin, "thong_bao", "Món mới đã có mã", dong_tin_xong(p, ma_ten, _ten(doc.nguoi_de_xuat)),
			"dxm_xong:%s:%s" % (doc.name, ma_tin), doc.name)
	from vagabond import mon_moi
	mon_moi.phat_an_toan(doc)
	ra = _cho_man(doc)
	ra["vua_tao"] = cac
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
	# Việc mở bán món mới của đúng người này (mon_moi.py), bấm là mở thẻ món.
	from vagabond import mon_moi
	for t, v, ten in mon_moi.viec_cua(nguoi):
		d = vtd.dong_viec("de_xuat_mon", v.name, ten, t.tieu_de, str(v.han), v.han < getdate())
		d["the_mon"] = t.name
		ra.append(d)
	return ra


def co_viec(nguoi, vai):
	"""Người này có dòng Việc cần làm loại món mới không (cổng vào màn cho người
	không mang vai bán hàng)."""
	if la_nhan_viec(set(vai or ())):
		return True
	from vagabond import mon_moi
	return bool(frappe.db.exists(DT, {"trang_thai": TT_TRA, "nguoi_de_xuat": nguoi})) or bool(mon_moi.viec_cua(nguoi))
