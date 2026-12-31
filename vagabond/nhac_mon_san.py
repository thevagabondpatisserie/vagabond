# -*- coding: utf-8 -*-
"""v1074: nhắc người trong ca tắt, mở món trên Grab, ShopeeFood theo số của Kiểm bánh (anh Việt chọn 26/12/2026,
thêm ShopeeFood cùng ngày: "hai kênh này là hai kênh mà tiệm đang bán mạnh nhất").

Khách đặt trúng bánh đã hết vì không ai tắt món. Sàn chưa cấp quyền cho hệ thống tự tắt, nên bước này:
- mỗi cửa hàng một khối nhỏ trên đúng tab Kiểm bánh của nó, mỗi sàn một danh sách: món còn từ CON_TAT trở xuống thì "Cần tắt",
  món đã tắt mà nay còn hơn CON_TAT thì "Mở lại"; tắt xong bấm một nút, có nút chung cho cả danh sách;
- chuông gộp trong app cho Sales đang trong ca, không vào nhóm Zalo.
Số chỉ để NHẮC: không chặn bán hàng, ghi sổ hay hoá đơn (QT-35).

Món nào có trên sàn: suy từ hoá đơn của sàn đó SO_NGAY ngày gần đây, không bắt ai khai. Cửa hàng chưa có hoá đơn
riêng thì dùng món bán qua sàn đó của mọi cửa hàng.
Dấu "đã tắt" theo TỪNG sàn, từng cửa hàng và chỉ có hiệu lực trong ngày: cả hai sàn đều có kiểu tắt hết hôm nay rồi
tự mở lại sang hôm sau, câu hướng dẫn trên màn bảo chọn đúng kiểu đó. Vì vậy không dùng ô Tắt web trên mặt hàng (ô đó chung mọi quầy)."""

import datetime
import json

CON_TAT = 1  # cùng mốc với web (kiem_kho.TON_AN_WEB): cái cuối dễ bị bán cùng lúc ở quầy
SO_NGAY = 60
GIAN_PHUT = 15
GIO_TU, GIO_DEN = 8, 21
KENH = {
	"grab": {"ten": "Grab", "nguon": "GrabFood", "app": "GrabMerchant", "cach": '"Hết hàng đến ngày mai"'},
	"shopee": {"ten": "ShopeeFood", "nguon": "ShopeeFood", "app": "Shopee Partner", "cach": "hết hàng trong hôm nay"},
}
DT = "Vagabond Mon Tat San"
TT_TAT, TT_MO = "Đã tắt", "Đã mở lại"
TAG = "mon-san"
KHOA_CHUONG = "vgb_nhac_mon_san_chuong:"
KHOA_MON = "vgb_nhac_mon_san_mon"


# ------------------------------------------------------------------ THUẦN

def can_lam(con, mon_san, da_tat):
	"""THUẦN: (mã cần tắt, mã cần mở lại, mã đang tắt đúng). con: {mã: số còn}; mã không có trong bảng thì không nhắc."""
	tat = sorted(m for m, so in con.items() if so <= CON_TAT and m in mon_san and m not in da_tat)
	mo = sorted(m for m in da_tat if con.get(m, 0) > CON_TAT)
	return tat, mo, sorted(m for m in da_tat if m not in mo)


def mon_cua_diem(theo_diem, ma):
	"""THUẦN: món bán qua một sàn của một cửa hàng; cửa hàng chưa có hoá đơn riêng thì lấy của mọi cửa hàng."""
	return set(theo_diem.get(ma) or ()) or {m for ds in theo_diem.values() for m in ds}


def nen_rung(viec, da_bao, lan_cuoi, bay_gio):
	"""THUẦN: (có rung không, việc đã báo cần nhớ). Chỉ rung khi có việc MỚI; việc xong rồi thì quên, để lần hết sau
	còn báo lại. Ngoài giờ hoặc chưa đủ GIAN_PHUT thì chưa nhớ việc mới, tới nhịp sau mới rung."""
	con_lai = set(da_bao) & set(viec)
	if not set(viec) - con_lai or not GIO_TU <= bay_gio.hour < GIO_DEN:
		return False, con_lai
	if lan_cuoi and bay_gio - lan_cuoi < datetime.timedelta(minutes=GIAN_PHUT):
		return False, con_lai
	return True, set(viec)


def chu(ten, viec):
	"""THUẦN: (tiêu đề, thân) của chuông. viec: [(tên sàn, số món cần tắt, số món mở lại được)]."""
	phan = []
	for san, tat, mo in viec:
		so = (["%d món cần tắt" % tat] if tat else []) + (["%d món mở lại được" % mo] if mo else [])
		if so:
			phan.append("%s %s" % (san, ", ".join(so)))
	return "Món trên sàn", "%s: %s." % (ten, "; ".join(phan))


def chon_nguoi(sales, dang_lam):
	"""THUẦN: Sales đang trong ca. Không ai trong ca thì không rung: người nghỉ không làm được gì."""
	return [u for u in sales if u in dang_lam]


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import add_days, cint, get_datetime, getdate, now_datetime, nowdate


def cua_hang():
	"""[(điểm bán, [mã sàn])]: điểm có cửa hàng trên sàn, khai trong đối soát của sàn hoặc nhận nguồn đơn của sàn."""
	from vagabond import diem_ban
	from vagabond.doi_soat_mau import GRAB_DIEM, SHOPEE_DIEM

	co = {k: set(khai.values()) | set(diem_ban.diem_cua_nguon(KENH[k]["nguon"]))
		for k, khai in (("grab", GRAB_DIEM), ("shopee", SHOPEE_DIEM))}
	ra = [(d, [k for k in KENH if d["ma"] in co[k]]) for d in diem_ban.ds(chi_bat=True)]
	return [(d, ds) for d, ds in ra if ds]


def _diem(diem):
	"""(điểm, [mã sàn]) của tab đang mở. Trống là tab Kiểm bánh ngày, tức cửa hàng không có quầy."""
	ma = str(diem or "").strip().upper()
	for d, ds in cua_hang():
		if (d["ma"] == ma) if ma else not d["quay"]:
			return d, ds
	return None, []


def _con(d, ngay):
	if d["quay"]:
		from vagabond import kiem_kho

		return kiem_kho.con_lai(d["ma"], ngay)
	return {r.ma_hang: cint(r.co_the_ban) for r in frappe.db.sql("""select g.ma_hang, g.co_the_ban
		from `tabKiem Banh Dong` g join `tabKiem Banh Ngay` p on p.name = g.parent and g.parenttype = 'Kiem Banh Ngay'
		where p.ngay = %s""", getdate(ngay), as_dict=True)}


def _doc_mon_san(chi=None):
	"""{mã sàn: {mã điểm: [mã hàng]}} đã bán qua từng sàn trong SO_NGAY ngày. chi: chỉ xét các hoá đơn này (ca kiểm trên bench)."""
	from vagabond import diem_ban
	from vagabond.ban_hang import NGUON_CU

	cua = {v["nguon"]: k for k, v in KENH.items()}
	cua.update({cu: cua[moi] for cu, moi in NGUON_CU.items() if moi in cua})
	ra = {}
	for nguon, quay, ma in frappe.db.sql("""select distinct si.custom_nguon, ifnull(si.vgb_quay, ''), sii.item_code
		from `tabSales Invoice` si join `tabSales Invoice Item` sii on sii.parent = si.name
		where si.docstatus < 2 and ifnull(si.vgb_huy, 0) = 0 and si.custom_nguon in %(nguon)s and si.posting_date >= %(tu)s
			""" + ("" if chi is None else " and si.name in %(chi)s"),
			{"nguon": tuple(cua), "chi": tuple(chi or ("",)), "tu": add_days(nowdate(), -SO_NGAY)}):
		if ma and nguon in cua:  # MariaDB so chữ không phân biệt hoa thường
			ra.setdefault(cua[nguon], {}).setdefault(diem_ban.ma_theo_quay(quay), []).append(ma)
	return ra


def _mon_san():
	co = frappe.cache.get_value(KHOA_MON)
	if co is None:
		co = _doc_mon_san()
		frappe.cache.set_value(KHOA_MON, co, expires_in_sec=1800)
	return co


def _da_tat(kenh, ma_diem, ngay):
	return {r.ma_hang: r for r in frappe.get_all(DT, filters={"kenh": kenh, "diem": ma_diem, "ngay": getdate(ngay), "trang_thai": TT_TAT},
		fields=["ma_hang", "luc"], limit_page_length=0, ignore_permissions=True)}


def _tinh(d, ds_kenh, ngay):
	"""(số còn, [(mã sàn, dấu đã tắt, ba nhóm việc)])"""
	con, mon, ra = _con(d, ngay), _mon_san(), []
	for k in ds_kenh:
		tat = _da_tat(k, d["ma"], ngay)
		ra.append((k, tat, can_lam(con, mon_cua_diem(mon.get(k) or {}, d["ma"]), tat)))
	return con, ra


def _duoc():
	from vagabond.quyen_kiem_banh import phien_sua_bep_lam

	return phien_sua_bep_lam()


@frappe.whitelist()
def bang(diem=None):
	"""Việc trên các sàn của tab đang mở, luôn tính cho HÔM NAY. hien = 0: tab không có cửa hàng trên sàn hoặc người xem không
	phải bên bán hàng."""
	d, ds_kenh = _diem(diem)
	if not d or not _duoc():
		return {"hien": 0}
	from vagabond.kiem_kho import _ho_so_hang, ma_an_con

	con, viec = _tinh(d, ds_kenh, nowdate())
	# Buổi tối món chưa đếm: vẫn nhắc tắt, mở để không cản bán, chỉ không in số còn (kiem_kho.an_con).
	an = ma_an_con(d["ma"], nowdate()) if d["quay"] else ()
	ho_so = _ho_so_hang([m for _, _, nhom in viec for ds in nhom for m in ds])

	def dong(m, da):
		h = ho_so.get(m) or {}
		return {"ma": m, "ten": h.get("ten") or m, "hinh": h.get("hinh") or "", "con": None if m in an else con.get(m),
			"luc": str(da[m].luc)[11:16] if m in da else ""}

	return {"hien": 1, "diem": d["ma"], "ten": d["ten_ngan"], "kenh": [
		dict({"k": k, "ten": KENH[k]["ten"], "app": KENH[k]["app"], "cach": KENH[k]["cach"]},
			**{o: sorted((dong(m, da) for m in ds), key=lambda x: x["ten"]) for o, ds in zip(("tat", "mo", "da_tat"), nhom)})
		for k, da, nhom in viec]}


@frappe.whitelist(methods=["POST"])
def danh_dau(diem=None, kenh=None, ds_ma=None, tat=1):
	"""Ghi "đã tắt" hay "đã mở lại" trên một sàn cho các món của một cửa hàng. Bấm lại không đổi gì."""
	if not _duoc():
		frappe.throw("Phần món trên sàn do bên Sales làm.", frappe.PermissionError)
	d, ds_kenh = _diem(diem)
	if not d or kenh not in ds_kenh:
		frappe.throw("Điểm bán này không có cửa hàng trên sàn đó.")
	ds = json.loads(ds_ma) if isinstance(ds_ma, str) else ds_ma
	if not isinstance(ds, list) or not ds or len(ds) > 300:
		frappe.throw("Chưa chọn món nào.")
	# Xếp theo mã: hai người bấm cùng lúc khoá các dòng theo cùng thứ tự.
	for ma in sorted({str(m).strip() for m in ds}):
		_ghi(kenh, d["ma"], ma, cint(tat))
	return bang(diem)


def _ghi(kenh, ma_diem, ma, tat):
	if not frappe.db.exists("Item", ma):
		frappe.throw("Không có mã hàng %s." % ma)
	ngay, moi = nowdate(), TT_TAT if tat else TT_MO
	ten = "%s-%s-%s-%s" % (kenh, ma_diem, ngay, ma)
	if tat and not frappe.db.exists(DT, ten):
		frappe.get_doc({"doctype": DT, "name": ten, "kenh": kenh, "diem": ma_diem, "ngay": ngay, "ma_hang": ma, "trang_thai": TT_TAT,
			"luc": now_datetime(), "nguoi": frappe.session.user}).insert(ignore_permissions=True, ignore_if_duplicate=True, set_name=ten)
	cu = frappe.db.get_value(DT, ten, "trang_thai", for_update=True)
	if cu and cu != moi:
		frappe.db.set_value(DT, ten, {"trang_thai": moi, "luc": now_datetime(), "nguoi": frappe.session.user})


# --------------------------------------------------------------------- chuông

def _dang_lam():
	from vagabond import chuong_chat

	return chuong_chat._dang_lam(now_datetime())


def quet():
	"""Lịch 5 phút: cửa hàng nào có việc mới thì báo Sales đang trong ca. Nhớ TRƯỚC khi gửi để lỗi gửi không rung dồn."""
	from vagabond import chuong_chat, thong_bao

	bay_gio, ngay, n, nguoi = now_datetime(), nowdate(), 0, None
	for d, ds_kenh in cua_hang():
		try:
			viec = [(k, nhom[0], nhom[1]) for k, _, nhom in _tinh(d, ds_kenh, ngay)[1]]
			khoa_viec = ["%s:%s:%s" % (k, loai, m) for k, tat, mo in viec for loai, ds in (("t", tat), ("m", mo)) for m in ds]
			khoa = KHOA_CHUONG + d["ma"]
			cu = frappe.cache.get_value(khoa) or {}
			if cu.get("ngay") != ngay:
				cu = {}
			lan_cuoi = get_datetime(cu["luc"]) if cu.get("luc") else None
			rung, nho = nen_rung(khoa_viec, cu.get("viec") or [], lan_cuoi, bay_gio)
			if rung:
				if nguoi is None:
					nguoi = chon_nguoi(chuong_chat._sales(), _dang_lam())
				if not nguoi:
					continue
			frappe.cache.set_value(khoa, {"ngay": ngay, "viec": sorted(nho), "luc": str(bay_gio) if rung else cu.get("luc")})
			if rung:
				tieu_de, than = chu(d["ten_ngan"], [(KENH[k]["ten"], len(tat), len(mo)) for k, tat, mo in viec])
				for u in nguoi:
					n += (thong_bao.gui(u, tieu_de, than, "/kiem-banh?diem=" + d["ma"], TAG + "-" + d["ma"]) or {}).get("gui", 0)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "nhac_mon_san: quet " + d["ma"])
	return n
