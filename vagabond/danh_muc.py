# -*- coding: utf-8 -*-
"""Danh muc san pham: mo mot ma hang moi trong 7 quyet dinh (anh Viet 12/08/2026).

Man Item goc cua ERPNext co hon 80 truong. Ke toan, thu mua va giam doc mo
ra la khong biet bat dau tu dau, nen ket qua la 1.428 ma hang voi 30 nhom,
33 tien to, 27 ma khong theo khuon nao, va co ma ERPNext tu sinh kieu
"9ZKKL9YXG7BU" - dau vet cua nhung lan tao voi giua gio.

Man nay chi hoi BAY thu anh Viet chot:

  1. Nhom mon        2. Loai hang       3. Ten mat hang
  4. Quy cach / size 5. Gia ban         6. Bep hoac vi tri (neu can)
  7. Mo ta ngan (neu da co)

Con lai may tu dat theo LOAI HANG, dung luat anh Viet soan:

  Thanh pham       cho ban,  quan ly ton kho
  Nguyen vat lieu  cho mua,  quan ly ton kho
  Ban thanh pham   khong mua khong ban, quan ly ton kho
  Dich vu          khong quan ly ton kho

Ma hang KHONG go tay. May doc tien to dang dung THAT cua nhom do roi cap
so tiep theo. Khong cai cung bang tien to trong ma nguon: danh muc that
dang co 33 tien to, cai cung la vua sai vua phai deploy moi them duoc nhom.
"""

import json
import re
import unicodedata

import frappe
from frappe.model.naming import getseries
from frappe.utils import cint, flt

from vagabond import bao_bi as mua_bao_bi
from vagabond import diem_ban, ma_trung

QUYEN_TAO = {
	"System Manager",
	"Accounts Manager",
	"Sales Manager",
	"Item Manager",
	"Purchase Manager",
	"Purchase User",
	"Stock Manager",
}

SO_CHU_SO = 5
MAU_MA = re.compile(r"^([A-Z]{2,6})(\d{4,6})$")

# Luat anh Viet soan ngay 12/08/2026. "mua", "ban", "ton" la ba co
# is_purchase_item, is_sales_item, is_stock_item cua ERPNext.
LOAI_HANG = [
	{
		"k": "thanh_pham",
		"ten": "Thành phẩm",
		"mo": "Bánh, nước, món bán cho khách.",
		"mua": 0, "ban": 1, "ton": 1,
	},
	{
		"k": "nvl",
		"ten": "Nguyên vật liệu",
		"mo": "Bột, bơ, trái cây, bao bì - hàng mua về để làm.",
		"mua": 1, "ban": 0, "ton": 1,
	},
	{
		"k": "btp",
		"ten": "Bán thành phẩm",
		"mo": "Nhân, cốt, sốt bếp tự làm rồi để dùng tiếp.",
		"mua": 0, "ban": 0, "ton": 1,
	},
	{
		"k": "dich_vu",
		"ten": "Dịch vụ",
		"mo": "Phí giao hàng, phí trang trí - không có gì để đếm tồn.",
		"mua": 0, "ban": 1, "ton": 0,
	},
]


def _loai(k):
	for x in LOAI_HANG:
		if x["k"] == k:
			return x
	return LOAI_HANG[0]


def _kiem_quyen():
	from vagabond.ban_hang import _kiem_quyen as kq

	kq()


def _duoc_tao():
	return bool(QUYEN_TAO & set(frappe.get_roles()))


# --------------------------------------------------------------- ten va ma


def khong_dau(s):
	s = unicodedata.normalize("NFD", str(s or ""))
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return s.replace("đ", "d").replace("Đ", "D")


def chuan_ten(s):
	"""Ten ve dang de so sanh: bo dau, bo dau cau, gop khoang trang."""
	s = khong_dau(s).lower()
	s = re.sub(r"[^a-z0-9]+", " ", s)
	return " ".join(s.split())


def _tien_to_khai(nhom):
	"""Tiền tố khai ở ô Mã master của nhóm hàng, một nguồn cho mọi đường cấp mã (v992).
	Khai sai khuôn (có dấu, có gạch) thì coi như chưa khai."""
	if not _co_truong("Item Group", "custom_ma_master"):
		return ""
	tt = str(frappe.db.get_value("Item Group", nhom, "custom_ma_master") or "").strip().upper()
	return tt if re.match(r"^[A-Z]{2,6}$", tt) else ""


def tien_to_nhom(nhom):
	"""Tien to ma cua mot nhom hang: o Ma master cua nhom truoc, chua khai thi
	doc tien to dang dung THAT.

	Doc tu chinh danh muc chu khong tra bang cai cung: danh muc that dang
	co 33 tien to, ma nguon chi biet 13. Nhom nao chua co ma nao thi tra ve
	rong, luc do man hinh hoi nguoi dung go tien to mot lan.
	"""
	khai = _tien_to_khai(nhom)
	if khai:
		return khai
	try:
		rows = frappe.get_all(
			"Item", filters={"item_group": nhom}, fields=["name"], limit_page_length=0
		)
	except Exception:
		return ""
	dem = {}
	for r in rows:
		m = MAU_MA.match((r.get("name") or "").strip().upper())
		if m:
			dem[m.group(1)] = dem.get(m.group(1), 0) + 1
	if not dem:
		return ""
	return sorted(dem.items(), key=lambda x: (-x[1], x[0]))[0][0]


def _series_hien(tt):
	"""Bo dem hien tai cua mot tien to.

	tabSeries la BANG THUAN, khong phai DocType - frappe.db.get_value
	("Series", ...) tra ve loi "Khong tim thay DocType Series". Phai doc
	thang bang SQL.
	"""
	try:
		r = frappe.db.sql("select `current` from `tabSeries` where name = %s", (tt,))
		return cint(r[0][0]) if r else 0
	except Exception:
		return 0


def _moc_lon_nhat(tt):
	"""So lon nhat da dung that trong danh muc cho tien to nay."""
	try:
		rows = frappe.db.sql("select name from `tabItem` where name like %s", (tt + "%",))
	except Exception:
		return 0
	mx = 0
	for r in rows:
		m = MAU_MA.match((r[0] or "").strip().upper())
		if m and m.group(1) == tt:
			mx = max(mx, cint(m.group(2)))
	return mx


def _so_ke_tiep(tt):
	return max(_series_hien(tt), _moc_lon_nhat(tt)) + 1


def _dong_bo_series(tt):
	"""Keo bo dem len bang so lon nhat da dung that.

	tabSeries co the chua he co dong nao cho tien to nay: 1.428 ma hang
	hien tai duoc tao bang nhieu duong khac nhau, co ma tao tay. Khong keo
	bo dem len truoc thi getseries tra ve 1, dam thang vao ma da co - ma
	vong thu lai vai chuc lan cung khong du de vuot qua mot nhom hai tram
	mon.
	"""
	mx = _moc_lon_nhat(tt)
	if mx <= _series_hien(tt):
		return
	try:
		frappe.db.sql(
			"insert into `tabSeries` (name, `current`) values (%s, %s) "
			"on duplicate key update `current` = greatest(`current`, %s)",
			(tt, mx, mx),
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "danh_muc: khong dong bo duoc bo dem %s" % tt)


def _ma_moi(tt):
	"""Ma tiep theo cua mot tien to.

	getseries dem trong bang tabSeries, cung bo dem ma naming series cua
	ERPNext dang dung, nen khong dam vao day ma da cap. Van kiem lai su ton
	tai: bo dem co the tut lai sau neu ai do tung tao ma tay.
	"""
	tt = str(tt or "").strip().upper()
	if not tt:
		frappe.throw("Chưa biết tiền tố mã của nhóm này. Vui lòng điền một lần.")
	_dong_bo_series(tt)
	for _ in range(60):
		ma = "%s%s" % (tt, getseries(tt, SO_CHU_SO))
		if not frappe.db.exists("Item", ma):
			return ma
	frappe.throw("Không cấp được mã mới cho tiền tố %s, vui lòng thử lại." % tt)


def _ten_day_du(loai, ten, quy_cach):
	"""Ten hien tren bill va bao cao.

	Quy cach chi duoc gan vao ten cua hang BAN RA. O hang mua vao, quy cach
	la bao bi cua nha cung cap: hom 04/08 Fuji doi tu tui 1 kg sang hai tui
	500 gram, san pham khong doi ma ten mon lap tuc thanh sai. Ben hang ban
	ra thi nguoc lai, con so chinh la san pham: banh 110 gram khac banh 150
	gram (anh Viet chot 04/08/2026).
	"""
	ten = " ".join(str(ten or "").split())
	qc = " ".join(str(quy_cach or "").split())
	if qc and loai["ban"]:
		return "%s, %s" % (ten, qc)
	return ten


# --------------------------------------------------------------- man app


@frappe.whitelist()
def cai_dat():
	"""Cửa đọc CDSP; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	ma_o = 'CDSP'
	kiem_doc_o(ma_o, lambda: _kiem_quyen())
	from vagabond.ban_hang import QUYEN_BAN_HANG
	if dang_ap(ma_o) and not bool(QUYEN_BAN_HANG & set(frappe.get_roles())):
		return {"chi_doc": 1, "dong": [{"ten": r["name"], "tt": "Nhóm sản phẩm"}
		    for r in frappe.get_all("Item Group", filters={"is_group": 0}, fields=["name"], order_by="name asc", limit_page_length=0)],
		    "an": "ô tạo mã và đồng bộ sản phẩm. Chỉ người có quyền bán hàng xem được."}
	return _doc_cai_dat()


def _doc_cai_dat():
	_kiem_quyen()
	nhom = frappe.get_all(
		"Item Group",
		filters={"is_group": 0},
		fields=["name", "custom_bep_phu_trach"],
		order_by="name asc",
		limit_page_length=0,
	)
	# v525 (Codex #365 v3): nhóm "CCDC dùng ngay" của v524 ngừng dùng nhưng
	# giữ lại (không xoá dữ liệu), nên không bày ra cho người chọn nữa.
	from vagabond.ccdc_dung_ngay import NHOM_V524
	return {
		"nhom": [
			{"ten": r["name"], "bep": r.get("custom_bep_phu_trach") or ""} for r in nhom
			if r["name"] != NHOM_V524
		],
		"loai": LOAI_HANG,
		"ly_do": [{"k": k, "mo": m} for k, m in ma_trung.LY_DO],
		"tao_duoc": 1 if _duoc_tao() else 0,
		"co_bep": 1 if _co_truong("Item", "custom_bep_phu_trach") else 0,
		# v631: điểm có bảng giá riêng (NVH): ô giá riêng ngay lúc tạo món.
		"diem_gia": diem_ban.diem_co_gia_rieng(),
		# v1013: danh sách cho khung Thông tin mua bao bì.
		"bao_bi": mua_bao_bi.cai_dat(),
	}


def _co_truong(dt, fieldname):
	try:
		return bool(frappe.get_meta(dt).get_field(fieldname))
	except Exception:
		return False


def _dvt_quen(nhom):
	"""Don vi tinh dang dung nhieu nhat trong nhom, de goi y."""
	try:
		rows = frappe.get_all(
			"Item", filters={"item_group": nhom}, fields=["stock_uom"], limit_page_length=0
		)
	except Exception:
		return ""
	dem = {}
	for r in rows:
		u = (r.get("stock_uom") or "").strip()
		if u:
			dem[u] = dem.get(u, 0) + 1
	if not dem:
		return ""
	return sorted(dem.items(), key=lambda x: (-x[1], x[0]))[0][0]


def _loi_ten_loai(nhom, ten, thuong_hieu=None):
	"""v1004: câu báo tên sai khuôn của loại mã, cùng phép kiểm với hook của Item."""
	from vagabond import quy_tac_ma
	if nhom not in quy_tac_ma.NHOM_AP:
		return ""
	loi = quy_tac_ma.loi_ten(nhom, ten, quy_tac_ma.ds_hang({"custom_thuong_hieu": thuong_hieu}))
	return quy_tac_ma.cau_loi(nhom, ten, loi) if loi else ""


@frappe.whitelist()
def xem_truoc(nhom=None, loai=None, ten=None, quy_cach=None, thuong_hieu=None):
	"""Ma va ten may se dat, kem canh bao - hien ngay khi nguoi dung dang go.

	Chi XEM, khong cap ma that: cap ma o day thi moi lan go them mot chu la
	dot mat mot so trong day, ngay lam viec la thung mot khoang lon.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('CDSP', lambda: _kiem_quyen())
	_kiem_quyen()
	nhom = str(nhom or "").strip()
	l = _loai(loai)
	tt = tien_to_nhom(nhom) if nhom else ""
	so = _so_ke_tiep(tt) if tt else 0
	canh_bao = []
	if nhom and not tt:
		canh_bao.append(
			'Nhóm "%s" chưa có mã hàng nào theo khuôn nên máy chưa đoán được tiền tố. Vui lòng điền tiền tố một lần, các món sau tự theo.' % nhom
		)
	from vagabond.ccdc_dung_ngay import NHOM_CCDC

	if nhom in NHOM_CCDC:
		# v525: mã mới trong nhóm CCDC tự được tick "Đi 242", nên dù chọn loại
		# nào thì mã cũng không quản kho. Nói trước để màn và kho không lệch.
		canh_bao.append(
			'Mã mới trong nhóm "%s" tự được tick "Đi 242": hoá đơn mua vào thẳng 242, không quản kho, không cần phiếu nhập kho.' % nhom
		)
	qc = " ".join(str(quy_cach or "").split())
	trung = tim_trung(ten=ten, quy_cach=quy_cach, nhom=nhom, loai=loai)
	ten_moi = _ten_day_du(l, ten, qc)
	kq = ma_trung.tim(ten_moi, nhom) if len(chuan_ten(ten_moi)) >= 3 else {"trung": [], "gan": []}
	chan, gan = kq["trung"], kq["gan"]
	loi = _loi_ten_loai(nhom, ten_moi, thuong_hieu) if len(chuan_ten(ten_moi)) >= 3 else ""
	if loi:
		canh_bao.append(loi)
	if gan:
		ma_gan = {g["ma"] for g in gan}
		trung = [t for t in trung if t["muc"] >= 3] + [
			{"ma": g["ma"], "ten": g["ten"], "nhom": g.get("nhom") or "", "tat": 0, "muc": 2, "vi_sao": "cùng loại"}
			for g in gan] + [t for t in trung if t["muc"] < 3 and t["ma"] not in ma_gan]
		trung = trung[:8]
	return {
		"tien_to": tt,
		"ma_du_kien": ("%s%s" % (tt, str(so).zfill(SO_CHU_SO))) if (tt and so) else "",
		"ten_day_du": _ten_day_du(l, ten, qc),
		"dvt_goi_y": _dvt_quen(nhom) if nhom else "",
		"canh_bao": canh_bao,
		"trung": trung,
		# v992: có mã cùng loại thì phải chọn vì sao cần mã riêng; trùng y hệt tên thì không tạo.
		"can_ly_do": 1 if gan and not chan else 0,
		"chan": 1 if chan or loi else 0,
		# v1013: mã bao bì chép sẵn thông tin mua của mã cùng tên mùa trước.
		"bao_bi": mua_bao_bi.goi_y(ten) if nhom == mua_bao_bi.NHOM and l["mua"] and len(chuan_ten(ten)) >= 3 else None,
	}


@frappe.whitelist()
def tim_trung(ten=None, quy_cach=None, nhom=None, loai=None, so_dong=8):
	"""Mon da co ten gan giong. Ra TRUOC khi nguoi dung bam Tao.

	Danh muc that dang co 172 cap ten chuan hoa giong het nhau. Bat o day
	re hon nhieu so voi gop ma sau: gop ma la phai keo theo moi hoa don,
	phieu nhap kho va lich su ban hang da tro toi.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('CDSP', lambda: _kiem_quyen())
	_kiem_quyen()
	return _tim_trung(ten=ten, quy_cach=quy_cach, nhom=nhom, loai=loai, so_dong=so_dong)


def _tim_trung(ten=None, quy_cach=None, nhom=None, loai=None, so_dong=8):
	"""Than cua tim_trung, khong kiem cong ban hang: v732 de_xuat_mon goi cho
	moi tai khoan (anh Viet 07/12/2026: ai cung gui de xuat mon moi duoc)."""
	day_du = _ten_day_du(_loai(loai), ten, quy_cach)
	goc = chuan_ten(day_du)
	if len(goc) < 3:
		return []
	tu = [t for t in goc.split() if len(t) > 2]
	if not tu:
		tu = goc.split()
	# Loc so bo o may chu bang mot tu dai nhat, roi so khop chinh xac o day.
	moi = sorted(tu, key=len, reverse=True)[0]
	try:
		rows = frappe.db.sql(
			"""
			select name, item_name, item_group, disabled
			from `tabItem`
			where item_name like %s
			limit 400
			""",
			("%" + moi + "%",),
			as_dict=True,
		)
	except Exception:
		return []
	ra = []
	for r in rows:
		c = chuan_ten(r.get("item_name"))
		if not c:
			continue
		if c == goc:
			muc, vi = 3, "trùng y hệt tên"
		elif goc in c or c in goc:
			muc, vi = 2, "tên nằm gọn trong nhau"
		else:
			chung = set(c.split()) & set(goc.split())
			if len(chung) < max(2, len(goc.split()) - 1):
				continue
			muc, vi = 1, "gần giống"
		ra.append(
			{
				"ma": r["name"],
				"ten": r.get("item_name") or r["name"],
				"nhom": r.get("item_group") or "",
				"tat": 1 if cint(r.get("disabled")) else 0,
				"muc": muc,
				"vi_sao": vi,
			}
		)
	ra.sort(key=lambda x: (-x["muc"], x["ten"]))
	return ra[: max(1, min(30, cint(so_dong) or 8))]


@frappe.whitelist()
def tao(
	nhom=None,
	loai=None,
	ten=None,
	quy_cach=None,
	gia_ban=None,
	bep=None,
	mo_ta=None,
	dvt=None,
	tien_to=None,
	ly_do=None,
	gia_diem=None,
	thuong_hieu=None,
	bao_bi=None,
):
	"""Mo mot ma hang moi. ly_do (v992): vì sao cần mã riêng, khi đã có mã cùng loại.

	gia_diem (v631): {ma diem: gia} cho cac diem co bang gia rieng; o trong
	nghia la diem do ban gia chung."""
	_kiem_quyen()
	if not _duoc_tao():
		frappe.throw("Chỉ kế toán, thu mua hoặc giám đốc mới mở được mã hàng mới.")
	kq = mo_ma(nhom=nhom, loai=loai, ten=ten, quy_cach=quy_cach, gia_ban=gia_ban, bep=bep, mo_ta=mo_ta,
		dvt=dvt, tien_to=tien_to, ly_do=ly_do, gia_diem=gia_diem, thuong_hieu=thuong_hieu, bao_bi=bao_bi)
	frappe.db.commit()
	return kq


def _bang_gia_ban_chung(doc):
	"""Bảng giá ERPNext dùng cho Giá bán chuẩn của món mới (như Item.add_price):
	bảng giá mặc định của dòng Item Defaults, không có thì Selling Settings, rồi
	Standard Selling."""
	for d in getattr(doc, "item_defaults", None) or []:
		if getattr(d, "default_price_list", None):
			return d.default_price_list
	ra = frappe.db.sql("select value from `tabSingles` where doctype='Selling Settings' and field='selling_price_list'")
	if ra and ra[0][0]:
		return ra[0][0]
	return frappe.db.get_value("Price List", "Standard Selling", "name")


def _dat_gia_chung(doc, gia):
	"""Giá bán chung của món vừa mở mã: một dòng Item Price và ô standard_rate.
	Tạo bằng ignore_permissions vì nơi gọi mo_ma đã tự kiểm vai."""
	bl = _bang_gia_ban_chung(doc)
	if bl:
		import erpnext
		frappe.get_doc({"doctype": "Item Price", "price_list": bl, "item_code": doc.name, "uom": doc.stock_uom,
			"currency": erpnext.get_default_currency(), "price_list_rate": gia}).insert(ignore_permissions=True)
	frappe.db.set_value("Item", doc.name, "standard_rate", gia, update_modified=False)
	doc.standard_rate = gia


def mo_ma(
	nhom=None,
	loai=None,
	ten=None,
	quy_cach=None,
	gia_ban=None,
	bep=None,
	mo_ta=None,
	dvt=None,
	tien_to=None,
	ly_do=None,
	gia_diem=None,
	anh=None,
	thuong_hieu=None,
	bao_bi=None,
):
	"""Than mo mot ma hang moi, MOT nguon cho moi duong cap ma thanh pham.

	Khong kiem vai va khong commit: noi goi tu kiem vai cua minh (tao o tren:
	ke toan, thu mua, giam doc; v732 de_xuat_mon.duyet: Ke toan duyet de xuat
	mon moi) va de giao dich cua minh quyet. anh (v732): anh mon nguoi de xuat
	da tai len, gan vao o image cua ma."""
	nhom = str(nhom or "").strip()
	if not nhom:
		frappe.throw("Chưa chọn nhóm món.")
	if not frappe.db.exists("Item Group", nhom):
		frappe.throw("Không có nhóm món \"%s\"." % nhom)
	if cint(frappe.db.get_value("Item Group", nhom, "is_group")):
		frappe.throw(
			'"%s" là nhóm cha, không gắn món thẳng vào được. Vui lòng chọn nhóm con.'
			% nhom
		)

	l = _loai(loai)
	ten = " ".join(str(ten or "").split())
	if len(ten) < 3:
		frappe.throw("Tên mặt hàng ngắn quá, vui lòng gõ đủ tên.")
	qc = " ".join(str(quy_cach or "").split())
	day_du = _ten_day_du(l, ten, qc)

	# v992: cùng phép kiểm với hook của Item, chạy sớm để chưa cấp số đã báo.
	ly_do = str(ly_do or "").strip()
	if ly_do and ly_do not in [k for k, _m in ma_trung.LY_DO]:
		frappe.throw("Lý do cần mã riêng không có trong danh sách. Tải lại màn rồi chọn lại.")
	loi = _loi_ten_loai(nhom, day_du, thuong_hieu)
	if loi:
		frappe.throw(loi)
	kq = ma_trung.tim(day_du, nhom)
	if kq["trung"]:
		frappe.throw(ma_trung.cau_trung(kq["trung"]))
	if kq["gan"] and not ly_do:
		frappe.throw(ma_trung.cau_gan(kq["gan"]))

	# v1013: thông tin mua bao bì, đọc trước khi cấp số.
	khai_bb = {}
	if bao_bi and nhom == mua_bao_bi.NHOM and l["mua"]:
		khai_bb = mua_bao_bi.khai_cho_ma_moi(bao_bi)

	khai = _tien_to_khai(nhom)
	tt = str(tien_to or "").strip().upper() or tien_to_nhom(nhom)
	if khai and tt != khai:
		frappe.throw("Nhóm \"%s\" dùng tiền tố %s, không đặt tiền tố khác được." % (nhom, khai))
	if not tt:
		frappe.throw(
			'Nhóm "%s" chưa có tiền tố mã. Vui lòng điền tiền tố (2 đến 6 chữ in hoa không dấu) một lần.' % nhom
		)
	if not re.match(r"^[A-Z]{2,6}$", tt):
		frappe.throw("Tiền tố mã chỉ gồm 2 đến 6 chữ in hoa không dấu, ví dụ BAWS.")

	# ERPNext co the dang duoc dat "Dat ten hang hoa theo" = Day so. Luc do
	# no de len ma minh vua cap va tra ve mot ma khac han - nguoi tao nhin
	# man hinh thay mot ma, trong kho lai la ma khac.
	if str(frappe.db.get_default("item_naming_by") or "").strip() == "Naming Series":
		frappe.throw(
			'Thiết lập kho đang để "Đặt tên hàng hoá theo" = Dãy số, nên ERPNext sẽ đè lên mã hệ thống vừa cấp. Nhờ anh chị đổi về Mã hàng trong Thiết lập kho rồi quay lại.'
		)

	# v631: đọc giá riêng TRƯỚC khi mở mã, gõ sai thì chặn khi chưa tạo gì.
	if isinstance(gia_diem, str):
		gia_diem = json.loads(gia_diem or "{}")
	gia_rieng = {}
	for ma_diem, v in (gia_diem or {}).items():
		try:
			g = diem_ban.doc_gia(v)
		except ValueError as e:
			frappe.throw(str(e))
		if not g:
			continue
		d_diem = diem_ban.theo_ma(ma_diem)
		if not d_diem or not d_diem.get("bang_gia"):
			frappe.throw("Điểm %s đang bán giá chung, không khai giá riêng được. Tải lại màn rồi thử lại." % ma_diem)
		if not l["ban"]:
			frappe.throw("Loại hàng này không bán nên không có giá riêng theo điểm. Để trống các ô đó.")
		gia_rieng[d_diem["ma"]] = (d_diem, g)

	ma = _ma_moi(tt)
	dv = str(dvt or "").strip() or _dvt_quen(nhom) or "Cái"
	if not frappe.db.exists("UOM", dv):
		frappe.throw("Chưa có đơn vị tính \"%s\" trong hệ thống." % dv)

	doc = frappe.new_doc("Item")
	doc.item_code = ma
	doc.item_name = day_du
	doc.item_group = nhom
	doc.stock_uom = dv
	if ly_do:
		doc.set(ma_trung.O_LY_DO, ly_do)
	doc.is_stock_item = l["ton"]
	doc.is_sales_item = l["ban"]
	doc.is_purchase_item = l["mua"]
	doc.description = str(mo_ta or "").strip() or day_du
	if qc and not l["ban"]:
		# Quy cach cua hang mua vao khong vao ten thi phai nam o mot cho doc
		# duoc, khong thi mat luon thong tin nguoi tao vua go.
		doc.description = ("%s\nQuy cách: %s" % (doc.description, qc)).strip()
	if l["mua"]:
		# v1004: hãng và quy cách đã chốt nằm ở ô riêng để Thu mua mua đúng, không vào tên.
		for o, v in (("custom_quy_cach", qc), ("custom_thuong_hieu", " ".join(str(thuong_hieu or "").split()))):
			if v and _co_truong("Item", o):
				doc.set(o, v)
	# v732 (bench #672): KHÔNG đặt standard_rate trước insert. after_insert của ERPNext
	# (Item.add_price) tự tạo Item Price mà không bỏ qua quyền, nên người có vai Kế toán
	# không có quyền tạo Item Price bị lỗi Không đủ quyền giữa chừng. Giá bán chung đặt
	# sau insert ở _dat_gia_chung, cùng bảng giá ERPNext sẽ chọn.
	if bep and _co_truong("Item", "custom_bep_phu_trach"):
		doc.set("custom_bep_phu_trach", bep)
	if anh:
		doc.image = str(anh).strip()
	for o, v in khai_bb.items():
		doc.set(o, v)
	doc.flags.ignore_permissions = True
	doc.insert()
	if flt(gia_ban):
		_dat_gia_chung(doc, flt(gia_ban))
	for d_diem, g in gia_rieng.values():
		diem_ban.dat_gia_diem(d_diem, doc.name, g)
	if doc.name != ma:
		# Khong im lang: ma tren man hinh va ma trong kho phai la mot.
		frappe.msgprint(
			"ERPNext đặt mã <b>%s</b> chứ không phải %s như hệ thống dự kiến. Vui lòng kiểm tra lại Thiết lập kho." % (doc.name, ma)
		)

	return {
		"ma": doc.name,
		"ten": doc.item_name,
		"nhom": doc.item_group,
		"dvt": doc.stock_uom,
		"gia_ban": flt(doc.standard_rate),
		"gia_diem": {k: g for k, (_d, g) in gia_rieng.items()},
		"ban": cint(doc.is_sales_item),
		"mua": cint(doc.is_purchase_item),
		"ton": cint(doc.is_stock_item),
	}


@frappe.whitelist(methods=["POST"])
def day_sang_pancake(item_code, cho_phep_gia_0=0):
	"""Nut Dong bo Pancake tren man Danh muc san pham."""
	_kiem_quyen()
	if not _duoc_tao():
		frappe.throw("Chỉ kế toán, thu mua hoặc giám đốc mới đẩy mã sang Pancake được.")
	from vagabond import pancake_sp

	return pancake_sp.tao_tren_pancake(item_code, cho_phep_gia_0=cho_phep_gia_0)


@frappe.whitelist(methods=["POST"])
def kiem_ma_tren_pancake(item_code):
	"""Nút "Kiểm lại": tra tình trạng một mã bên Pancake, KHÔNG tạo gì.

	Có cửa này vì bản gia cố 05/09/2026 trả về trạng thái "chưa rõ" khi lệnh
	tạo đã gửi mà không nghe được trả lời. Lúc đó việc đúng là đi kiểm, chứ
	không phải bấm tạo lần nữa.
	"""
	_kiem_quyen()
	if not _duoc_tao() or not frappe.has_permission("Item", "write"):
		frappe.throw("Chỉ người có quyền đẩy mã được kiểm và ghi kết quả đối soát Pancake.")
	from vagabond import pancake_sp

	return pancake_sp.trang_thai_tren_pancake(item_code)


@frappe.whitelist()
def gan_day(so_dong=30, tim="", trang=1):
	"""Tìm mã để đẩy sang Pancake. Mặc định là mấy mã vừa mở gần đây.

	VÌ SAO PHẢI CÓ Ô TÌM (Codex nêu 05/09/2026)
	--------------------------------------------
	Bản cũ chỉ trả về mấy mã mới nhất, trần 200. Mã cũ hơn thì không có
	đường nào mở lại để đẩy.

	Và bản cũ chưa được màn hình nào gọi tới, nên trên app chỉ đẩy được đúng
	cái mã VỪA tạo trong phiên đó: tải lại trang là nút biến mất. Uyên tạo
	mã hôm trước, hôm sau muốn đẩy thì không có cửa nào.

	Nay: gõ mã hoặc gõ tên để tìm bất kỳ mã nào, có phân trang.

	Mã ngừng dùng hoặc không phải hàng bán vẫn hiện ra để người ta biết nó
	tồn tại, nhưng mang cờ `day_duoc = 0`. Máy chủ chốt cờ đó chứ không để
	màn hình tự đoán, và `pancake_sp` chặn lần nữa lúc đẩy thật.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('CDSP', lambda: _kiem_quyen())
	_kiem_quyen()
	from vagabond import pancake_ket_qua as pkq

	moi_trang = max(1, min(200, cint(so_dong) or 30))
	trang = max(1, cint(trang) or 1)
	tu = (tim or "").strip()

	from vagabond import tim_kiem

	truong = ["name", "item_name", "item_group", "stock_uom", "standard_rate",
		"disabled", "is_sales_item", "image"]
	# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
	rows = frappe.get_all("Item", filters=tim_kiem.them_loc(None, "Item", tu, ["name", "item_name"]), fields=truong,
		order_by="creation desc, name asc", limit_start=(trang - 1) * moi_trang,
		limit_page_length=moi_trang + 1)
	con_nua = len(rows) > moi_trang
	rows = rows[:moi_trang]

	duoc_day = _duoc_tao() and frappe.has_permission("Item", "write")
	for r in rows:
		r["day_duoc"] = 1 if duoc_day and pkq.duoc_xuat_ban(r.get("disabled"), r.get("is_sales_item")) else 0
	# v644: trạng thái trên web của bánh chứa mã này (Chờ ảnh, Đang hiện, Đã ẩn, rỗng
	# là chưa đưa lên web), để nút Đưa lên web biết mã nào còn thiếu.
	from vagabond import banh_web

	tt = banh_web.trang_thai_theo_ma(rows)
	for r in rows:
		r["web"] = tt.get(r["name"], "")

	return {
		"mon": rows,
		"tao_duoc": 1 if duoc_day else 0,
		"trang": trang,
		"moi_trang": moi_trang,
		"con_nua": 1 if con_nua else 0,
		"tim": tu,
	}
