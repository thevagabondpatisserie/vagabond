"""Quà tặng máy tự thêm vào đơn đặt (v1161, anh Việt 28/12/2026).

Anh: "thực ra nó chỉ đơn giản là quà tặng. Rồi sau này không phải tặng cho đơn đầu tiên thì sao? Phải làm những cái gì mang
tính phổ quát chứ." Thay phần quà cho đơn đầu tiên của mùa (v1043), vốn chỉ chạy cho bánh theo mùa và khai trên Desk.

Khai ở màn Khuyến mãi, cách thức Tặng món hoặc Mua X tặng Y, bật "Máy tự thêm vào đơn đặt". Mọi điều kiện của chương trình
(món phải mua, giá trị đơn, ngày giờ, thứ, kênh, đối tượng khách, số lượt) đọc bằng đúng hàm của khuyen_mai.py.

Cách chạy, ngay trong lúc cua_don lập hoặc sửa đơn (web và Sales chung một cửa), không chờ lượt nền:
  1. xet(): chương trình nào áp cho đơn. Giờ xét là lúc đặt đơn. Đơn đã giữ lượt thì giữ tới khi huỷ hoặc không còn đủ
     điều kiện mua; hết hạn, hết lượt hay tắt chương trình không lấy lại quà của đơn đó.
  2. ap(): khoá dòng chương trình rồi mới đếm lượt, thêm dòng quà giảm 100 phần trăm (khách trả 0 đ), ghi sổ lượt
     (Vagabond CTKM Su Dung, ô Đơn đặt), trả lượt khi đơn huỷ.
Lỗi ở đây không bao giờ chặn đơn của khách: cua_don giữ đơn như chưa có quà và ghi Error Log.

Ghi sổ hoá đơn thì món quà xuất kho, giá mua vào Tài khoản chi phí biếu tặng (hach_toan_kho). Tệp này không ghi sổ cái, kho."""

import json
import re
import unicodedata

import frappe
from frappe.utils import cint, flt, getdate, now_datetime, nowdate

from vagabond import so_don_erp_thuan as S
from vagabond.khuyen_mai import CACH_TANG as CACH

KM, LUOT = "Vagabond CTKM", "Vagabond CTKM Su Dung"
# Bánh đã rời tiệm, khách đã nhận hoặc đơn đang trả về: không thêm quà mới nữa.
DA_GIAO = (S.TT_DA_GUI, 3, 4, 5)
# Dòng quà trên hoá đơn: 0 đ và có dấu hàng tặng của ERPNext, hach_toan_kho đọc dấu này để ghi chi phí biếu tặng.
DONG_TANG = {"rate": 0, "discount_percentage": 100, "is_free_item": 1}


# ---------------------------------------------------------------- phần thuần

def _gon(s):
	return " ".join(unicodedata.normalize("NFC", str(s or "")).split())


def mua_cua(items):
	"""THUẦN. Món khách MUA trong đơn: ({mã: số lượng}, tiền hàng sau giảm từng món). Quà và hàng tặng không tính làm điều kiện."""
	mua, tien = {}, 0.0
	for x in items or []:
		if x.get("qua_cho") or x.get("is_bonus_product"):
			continue
		vi = x.get("variation_info") or {}
		ma, sl = str(vi.get("display_id") or x.get("variation_id") or "").strip(), flt(x.get("quantity"))
		if ma and sl > 0:
			mua[ma] = mua.get(ma, 0) + sl
			tien += flt(vi.get("retail_price")) * sl - flt(x.get("total_discount"))
	return mua, tien


def qua_cua(km, mua, tien):
	"""THUẦN. {mã quà: số lượng} đơn này được tặng, rỗng là chưa đủ điều kiện mua.
	Tặng món: mỗi đơn một suất. Mua X tặng Y: đủ bao nhiêu bộ thì tặng bấy nhiêu."""
	if not mua or tien < flt(km.get("hd_toi_thieu")) or sum(mua.values()) < cint(km.get("sl_toi_thieu")):
		return {}
	can, qua = {}, {}
	for m in km.get("dong_mon") or []:
		o = can if m.get("vai_tro") == "Dieu kien" else qua
		o[m.get("item_code")] = o.get(m.get("item_code"), 0) + (flt(m.get("so_luong")) or 1)
	bo = min([int(mua.get(ma, 0) / sl + 0.0001) for ma, sl in can.items()] or [1])
	if km.get("cach_thuc") == "Tang mon":
		bo = min(bo, 1)
	return {ma: sl * bo for ma, sl in qua.items()} if bo > 0 else {}


def vua(km, qua, bo):
	"""THUẦN. Bớt quà cho vừa số phần còn lại (bo), không tặng nửa phần. bo None là không giới hạn."""
	from vagabond.khuyen_mai import mon_moi_bo

	co = int(sum(qua.values()) / mon_moi_bo(km) + 0.0001) if qua else 0
	if bo is None or co <= bo:
		return qua
	return {m: sl * bo / co for m, sl in qua.items()} if bo > 0 else {}


def khong_them(qua, dang_co):
	"""THUẦN. Bánh đã rời tiệm: số quà chỉ giữ hoặc bớt, không tăng thêm dù chương trình vừa đổi cách tính."""
	if not dang_co:
		return qua
	co = qua_trong_don(dang_co)
	return {m: min(sl, co[m]) for m, sl in qua.items() if co.get(m)}


def loi_khai(km, mon):
	"""THUẦN. Câu lỗi khi bật Máy tự thêm mà khai chưa chạy được, rỗng là được.
	mon: {mã: {disabled, is_sales_item}} của các món được tặng."""
	if km.get("cach_thuc") not in CACH:
		return "Máy tự thêm vào đơn đặt chỉ dùng cho cách thức Tặng món hoặc Mua X tặng Y."
	if (km.get("cach_ma") or "Khong can ma") != "Khong can ma" or cint(km.get("can_otp")):
		return "Máy tự thêm vào đơn đặt thì chọn Không cần mã và tắt Bắt buộc OTP quản lý."
	for m in km.get("dong_mon") or []:
		if m.get("vai_tro") != "Dieu kien":
			i = mon.get(m.get("item_code"))
			if not i or cint(i.get("disabled")) or not cint(i.get("is_sales_item")):
				return "Món tặng %s đang ngưng dùng hoặc chưa mở bán nên không vào được đơn." % (m.get("ten_mon") or m.get("item_code"))
	if not any(m.get("vai_tro") == "Dieu kien" for m in km.get("dong_mon") or []) and not flt(km.get("hd_toi_thieu")) \
			and not cint(km.get("sl_toi_thieu")) and not cint(km.get("so_lan_toi_da")) and not cint(km.get("so_qua_toi_da")):
		return "Mọi đơn đều được tặng: điền món Điều kiện, giá trị đơn tối thiểu, tổng số lượt hoặc tổng số món quà."
	return ""


def bo_cau(chu, ten_qua):
	"""THUẦN. Bỏ các câu có tên quà, câu khác giữ nguyên."""
	ten = _gon(ten_qua).lower()
	if not ten or ten not in _gon(chu).lower():
		return chu
	ra = []
	for dong in str(chu).split("\n"):
		if ten in _gon(dong).lower():
			dong = " ".join(c for c in re.split(r"(?<=[.!?])\s+", dong) if ten not in _gon(c).lower())
			if not dong.strip():
				continue
		ra.append(dong)
	return "\n".join(ra)


def bo_qua_het(khoi, ten_het):
	"""THUẦN. Khối trên trang khách sau khi quà đã hết: bỏ câu nhắc quà; khối mà cả tiêu đề chỉ nói về quà
	thì ẩn luôn. Không sửa danh sách đưa vào."""
	if not ten_het:
		return khoi
	ra = []
	for k in khoi or []:
		m = dict(k)
		for ten in ten_het:
			for o in ("nhan", "tieu_de", "noi_dung"):
				if isinstance(m.get(o), str):
					m[o] = bo_cau(m[o], ten)
		if str(k.get("tieu_de") or "").strip() and not str(m.get("tieu_de") or "").strip():
			continue
		ra.append(m)
	return ra


# ---------------------------------------------------------------- xét đơn

def _kenh(o):
	"""Tên kênh như chip KÊNH BÁN ở màn Khuyến mãi: đơn khách đặt trên web, còn lại là đơn Sales lên."""
	return "Website" if o.get("tu_web") else "Pancake"


def _sdt(o):
	from vagabond import nhap_khach

	so = o.get("bill_phone_number") or (o.get("shipping_address") or {}).get("phone_number")
	return nhap_khach.sdt_chuan(so) or re.sub(r"\D", "", str(so or ""))


def _dang_giu(don, khoa=False):
	"""{chương trình: tên dòng lượt} đơn này đang giữ."""
	if not don:
		return {}
	return {r[1]: r[0] for r in frappe.db.sql("select name, ctkm from `tab%s` where don = %%s and ifnull(da_tra, 0) = 0%s"
		% (LUOT, " for update" if khoa else ""), (don,)) if r[1]}


def _ma_cua_luot(luot):
	return frappe.db.get_value(LUOT, luot, "voucher") if luot else None


def _hop_le(km, o, luc, khoa):
	"""Điều kiện ngoài món mua: thời gian theo lúc đặt, kênh, đối tượng khách, số lượt."""
	from vagabond import khuyen_mai as K
	from vagabond import nhap_khach

	if not K._hop_thoi_gian(km, luc)[0] or not K._hop_kenh(km, _kenh(o), "")[0]:
		return False
	sdt = _sdt(o)
	if (km.get("doi_tuong") or "Moi khach") != "Moi khach" and not K._hop_doi_tuong(km, nhap_khach.tim_theo_sdt(sdt) or None, sdt)[0]:
		return False
	return K._hop_han_muc(dict(km, lan_moi_ca=0), sdt=sdt, khoa=khoa)[0]


def xet(o, luc, don=None, khoa=False, chi=None):
	"""Quà của một đơn: [{km, qua: {mã: số lượng}, luot}]. luot rỗng là lần này mới được tặng.
	khoa: khoá chương trình trước khi đếm lượt, dùng lúc ghi. chi: chỉ xét các chương trình này (ca kiểm)."""
	from vagabond import khuyen_mai as K

	giu = _dang_giu(don)
	loc = {"bat": 1, "tu_them": 1, "cach_thuc": ["in", CACH]}
	if chi is None:
		chi = getattr(frappe.flags, "vgb_chi_ctkm", None)
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	dang_chay = set(frappe.get_all(KM, filters=loc, pluck="name", limit_page_length=0))
	mua, tien = mua_cua(o.get("items"))
	tt = cint(o.get("status"))
	if tt in S.DA_HUY or not mua:
		return []
	# v1218: mã tặng món khách đã bấm Dùng cho đơn kế tiếp trong Ví quà. Chỉ đơn mới; đơn đang giữ lượt thì đi như mọi quà khác.
	from vagabond import qua_qr

	chon = None if don or tt in DA_GIAO else qua_qr.cho_don(o)
	if chon and (chi is not None and chon.ctkm not in chi or chon.ctkm in dang_chay):
		chon = None
	giu_banh = _con_hang(o, mua, tien, chon) if chon else None
	if giu_banh is None:
		chon = None  # hết hàng: đơn vẫn đi, quà ở lại ví
	if not (giu or dang_chay or chon):
		return []
	ten = set(giu) | (set() if tt in DA_GIAO else dang_chay) | ({chon.ctkm} if chon else set())
	if khoa:
		# Khoá chương trình trước, dòng lượt sau, mọi đường cùng thứ tự: đơn cũ đang sửa và đơn mới không chờ vòng nhau.
		K.khoa_ctkm(ten)
		giu = _dang_giu(don, True)
		ten |= set(giu)
	ma_cua = lambda x: chon.name if chon and x == chon.ctkm else _ma_cua_luot(giu.get(x))  # noqa: E731
	ds = sorted((K.doc_ctkm_cua_ma(x, ma_cua(x)) for x in ten if frappe.db.exists(KM, x)), key=lambda k: (k["name"] not in giu, bool(chon) and k["name"] == chon.ctkm, cint(k.get("uu_tien")), k["name"]))
	ra = []
	for km in ds:
		cua_vi = bool(chon) and km["name"] == chon.ctkm
		qua = qua_cua(km, mua, tien)
		if not qua or cua_vi and not cint(km.get("bat")):
			continue
		if km["name"] not in giu:
			# Hai chương trình tặng cùng đơn chỉ khi cả hai cho cộng dồn.
			if any(not (cint(km.get("cong_don")) and cint(x["km"].get("cong_don"))) for x in ra) or not _hop_le(km, o, luc, khoa):
				continue
		qua = vua(km, qua, _bo_cho(km, giu.get(km["name"]), khoa))
		if tt in DA_GIAO:
			qua = khong_them(qua, [x for x in o.get("items") or [] if x.get("qua_cho") == km["name"]])
		if qua:
			ra.append({"km": km, "qua": qua, "luot": giu.get(km["name"]) or "", "voucher": chon.name if cua_vi else "", "giu": giu_banh if cua_vi else None})
	return ra


def _con_hang(o, mua, tien, chon):
	"""Quà khách chọn trong ví còn hàng cho ngày nhận không, None là không (qua_qr.con_hang). Xét trước khi khoá chương trình, cùng thứ tự khoá với đơn web."""
	from vagabond import qua_qr
	from vagabond.khuyen_mai import doc_ctkm_cua_ma

	qua = qua_cua(doc_ctkm_cua_ma(chon.ctkm, chon.name), mua, tien)
	return qua_qr.con_hang(o, qua) if qua else None


def _tieu_ma(x, o):
	"""Tiêu mã trong ví dưới khoá, sau khi đọc lại khách còn chọn mã đó. Quầy vừa dùng mất thì đơn này không có quà."""
	from vagabond import qua_qr
	from vagabond.khuyen_mai import giu_ma_mot_lan

	lai = qua_qr.ma_da_chon(qua_qr._khach_cua_sdt(_sdt(o)), khoa_ma=x["voucher"])
	return bool(lai) and giu_ma_mot_lan(x["voucher"], "Đơn đặt")


def _bo_cho(km, luot, khoa=False):
	"""Đơn này lấy được mấy phần quà. Đơn đang giữ lượt không bao giờ mất phần đã giữ, ít nhất một phần."""
	from vagabond import khuyen_mai as K

	bo = K.bo_con(km, K.qua_con(km, khoa, luot))
	return max(1, bo) if bo is not None and luot else bo


def _bo_dang_giu(km, luot, da_di=False):
	"""Số phần quà sổ lượt đang ghi cho đơn, None là chương trình không giới hạn theo món. Dựng hoá đơn chỉ đọc số này, không tự
	lấy thêm phần đang trống: hai hoá đơn cùng thấy một phần trống là tặng quá trần (Codex #1180). Cấp thêm chỉ ở soat_don_cu, dưới khoá.
	da_di: đơn đã rời tiệm thì luôn theo số đang giữ, kể cả chương trình không giới hạn."""
	from vagabond import khuyen_mai as K

	return None if K.qua_con(km) is None and not da_di else max(1, K.bo_con(km, K.luot_qua(km["name"]).get(luot, 0)))


def _san_pham(cac_ma):
	ma = sorted({m for m in cac_ma if m})
	return {r.name: {"ten": r.item_name or r.name, "gia": r.standard_rate or 0, "anh": r.image or ""} for r in frappe.get_all("Item",
		filters={"name": ["in", ma], "disabled": 0, "is_sales_item": 1}, fields=["name", "item_name", "standard_rate", "image"], limit_page_length=0)} if ma else {}


def ap(o, luc, don=None):
	"""Đặt quà vào đơn sắp ghi. Trả (đơn, [dòng lượt vừa giữ]). Gọi dưới khoá của cua_don, không tự commit."""
	if don and cint(o.get("status")) not in S.DA_HUY and da_ghi_so(don):
		return o, []  # hoá đơn đã khoá: thêm hay bớt món ở đơn thì hoá đơn và sổ kho không theo nữa
	ds = xet(o, luc, don, khoa=True)
	cu = {x["variation_id"]: {"ten": x["variation_info"]["name"], "gia": x["variation_info"]["retail_price"],
		"anh": (x["variation_info"].get("images") or [""])[0]} for x in o.get("items") or [] if x.get("qua_cho")}
	sp = dict(_san_pham([m for x in ds for m in x["qua"]]), **cu)
	# Món tặng vừa ngưng dùng: đơn khách vẫn đi, chỉ không có phần quà đó.
	ds = [x for x in ds if all(m in sp for m in x["qua"])]
	ds = [x for x in ds if not x.get("voucher") or _tieu_ma(x, o)]
	for x in ds:
		if x.get("giu") and o.get("don_web"):
			from vagabond import qua_qr

			qua_qr.giu_cho_qua(o["don_web"], x["giu"])
	con, moi = {x["km"]["name"] for x in ds}, []
	for km, luot in _dang_giu(don, True).items():
		if km not in con:
			_tra(luot, km)
	for x in ds:
		tien, so_qua = sum(flt(sp[m]["gia"]) * sl for m, sl in x["qua"].items()), sum(x["qua"].values())
		if x["luot"]:
			frappe.db.set_value(LUOT, x["luot"], {"tien_giam": tien, "so_qua": so_qua}, update_modified=False)
		else:
			moi.append(ghi_luot(x["km"], don, _kenh(o), _sdt(o), o.get("bill_full_name"), tien, so_qua=so_qua, voucher=x.get("voucher") or ""))
	return S.dat_qua(o, [(m, sl, x["km"]["name"]) for x in ds for m, sl in x["qua"].items()], sp), moi


def da_ghi_so(don):
	"""Hoá đơn của đơn đã ghi sổ (kể cả đã huỷ ghi sổ, máy không dựng lại) thì phần quà của đơn không đổi nữa."""
	return frappe.db.exists("Sales Invoice", {"custom_pancake_id": don, "docstatus": ["in", [1, 2]]})


def ghi_luot(km, don, kenh, sdt, khach, tien, luc=None, so_qua=1, voucher=""):
	"""km: chương trình đã đọc (dict) hoặc chứng từ Vagabond CTKM (bản vá), nên chỉ đọc bằng .get."""
	luc = luc or now_datetime()
	d = frappe.get_doc({"doctype": LUOT, "ngay": str(getdate(luc)), "luc": luc, "loai": "CTKM", "ctkm": km.get("name"), "ten_ctkm": km.get("ten"),
		"tien_giam": tien, "so_qua": so_qua, "thu_ngan": frappe.session.user, "kenh": kenh, "khach": str(khach or "")[:140], "sdt": sdt,
		"cach_duyet": "Khách chọn trong ví" if voucher else "Máy tự thêm", "voucher": voucher, "don": don or "", "ghi_chu": "Quà kèm đơn đặt"}).insert(ignore_permissions=True)
	frappe.db.sql("update `tab%s` set da_dung = ifnull(da_dung, 0) + 1 where name = %%s" % KM, (km.get("name"),))
	return d.name


def _tra(luot, km):
	"""Trả lượt, không xoá dòng (QT-20). Gọi khi đã khoá dòng lượt."""
	frappe.db.set_value(LUOT, luot, "da_tra", 1)
	ma = frappe.db.get_value(LUOT, luot, "voucher")
	if ma:
		from vagabond.khuyen_mai import tra_ma_mot_lan

		tra_ma_mot_lan(ma, "Đơn đặt đã huỷ hoặc bớt món, mã về lại ví")
	frappe.db.sql("update `tab%s` set da_dung = greatest(ifnull(da_dung, 0) - 1, 0) where name = %%s" % KM, (km,))


def gan_don(cac_luot, don):
	"""Đơn mới có mã sau khi ghi: nối các lượt vừa giữ với mã đó."""
	for x in cac_luot or []:
		frappe.db.set_value(LUOT, x, "don", don, update_modified=False)


# ---------------------------------------------------------------- các chỗ đọc

def cho_the(p, don=None):
	"""Dòng quà cho thẻ Tạo đơn, Sửa đơn, tính lại mỗi lần món trên thẻ đổi. p: nội dung thẻ (mon, sdt).
	Hỏng thì thẻ không có dòng quà, vẫn lên đơn được."""
	from vagabond import cua_don
	from vagabond import khuyen_mai as K

	try:
		# Đơn còn nằm bên Pancake không đi qua cua_don nên máy không thêm quà: đừng hiện.
		if not (S.la_ma(don) if don else cua_don.bat()):
			return []
		r = frappe.db.get_value(S.DT, don, ["creation", "du_lieu"], as_dict=True) if don else None
		cu = json.loads(r.du_lieu or "{}") if r else {}
		o = dict(cu, bill_phone_number=p.get("sdt"), items=[{"variation_id": m.get("ma"), "quantity": m.get("sl"), "total_discount": m.get("giam"),
			"is_bonus_product": bool(cint(m.get("qua"))), "variation_info": {"retail_price": m.get("gia")}} for m in p.get("mon") or []])
		ds = xet(o, r.creation if r else now_datetime(), don)
		sp, ra = _san_pham([m for x in ds for m in x["qua"]]), []
		for x in ds:
			tran, con_mon = cint(x["km"].get("so_lan_toi_da")), K.qua_con(x["km"])
			for m, sl in x["qua"].items():
				if m in sp:
					ra.append({"ma": m, "ten": sp[m]["ten"], "anh": sp[m]["anh"], "sl": cint(sl) if sl == cint(sl) else sl, "ct": x["km"].get("ten") or "",
						"mua": 1 if any(d.get("vai_tro") == "Dieu kien" and d.get("item_code") == m for d in x["km"].get("dong_mon") or []) else 0,
						"da_giu": 1 if x["luot"] else 0, "con": max(0, tran - _da_dung(x["km"]["name"])) if tran else None,
						"con_mon": con_mon})
		return ra
	except Exception:
		frappe.log_error(title="Vagabond: thẻ Tạo đơn không đọc được quà tặng kèm", message=frappe.get_traceback())
		return []


def doi_mon_tay(p, ds, da):
	"""THUẦN. Sales tự thêm món đang được tặng thì chính món đó là quà: bớt khỏi phần tính tiền, mỗi món một lần. Lần thêm sau là
	khách mua thêm. Món vừa phải mua vừa được tặng (mua 2 tặng 1 cùng món) thì không đụng. Trả (món còn lại, [{ma, ten, sl}])."""
	tang = {}
	for x in ds or []:
		if not x.get("da_giu") and not x.get("mua") and x["ma"] not in (da or []):
			tang[x["ma"]] = tang.get(x["ma"], 0) + cint(x["sl"])
	mon, doi = [], []
	for m in p.get("mon") or []:
		n = min(cint(m.get("sl")), tang.pop(m.get("ma"), 0)) if flt(m.get("gia")) > 0 else 0
		if n:
			doi.append({"ma": m["ma"], "ten": m.get("ten") or m["ma"], "sl": n})
		if cint(m.get("sl")) > n:
			mon.append(dict(m, sl=cint(m["sl"]) - n))
	return mon, doi


def thieu_qua(tay, co):
	"""THUẦN. Phần món Sales đã chọn, máy đã đổi sang quà mà giờ không có quà thay: [{ma, sl}]. co: {mã: số quà đang có}."""
	return [{"ma": x["ma"], "sl": cint(x["sl"]) - cint(co.get(x["ma"], 0))} for x in tay or [] if cint(x["sl"]) > cint(co.get(x["ma"], 0))]


def qua_trong_don(items):
	"""THUẦN. {mã: số quà máy đã đặt} trong đơn."""
	co = {}
	for x in items or []:
		if x.get("qua_cho"):
			co[x["variation_id"]] = co.get(x["variation_id"], 0) + cint(x["quantity"])
	return co


def tra_mon_tay(p, thieu):
	"""THUẦN, sửa thẳng vào p. Đưa món Sales đã chọn trở lại phần tính tiền: không món nào được mất lặng lẽ."""
	for x in thieu:
		cu = next((m for m in p["mon"] if m["ma"] == x["ma"] and not cint(m.get("qua"))), None)
		if cu:
			cu["sl"] = cint(cu["sl"]) + x["sl"]
		else:
			p["mon"].append(dict(x))
	bot = {x["ma"]: x["sl"] for x in thieu}
	p["qua_tay"] = [dict(x, sl=x["sl"] - bot.get(x["ma"], 0)) for x in p.get("qua_tay") or [] if x["sl"] > bot.get(x["ma"], 0)]


def so_theo_ma(ds):
	"""THUẦN. {mã: tổng số} của các dòng quà. Hai chương trình cộng dồn tặng cùng một món là hai dòng cùng mã (Codex #1160)."""
	co = {}
	for x in ds or []:
		co[x["ma"]] = co.get(x["ma"], 0) + cint(x["sl"])
	return co


def thay_mon_tay(p, doc_gia=None):
	"""Thẻ Tạo đơn: đổi món quà Sales lỡ thêm tay sang quà 0 đ, sửa thẳng vào p. Bỏ phần tính tiền rồi mà đơn không còn đủ
	điều kiện tặng thì giữ nguyên. Đã đổi mà sau đó đơn không còn được tặng (hết lượt, bỏ hộp) thì đưa món trở lại phần tính tiền.
	doc_gia(giỏ): đọc lại giá của giỏ vừa đổi số cái TRƯỚC khi xét mức tiền, vì giá sỉ theo bậc số lượng (Codex #1160).
	Trả (các dòng quà, [món vừa đổi], [món vừa đưa lại])."""
	doc_gia = doc_gia or (lambda gio: gio)
	ds = cho_the(p)
	lai = thieu_qua(p.get("qua_tay"), so_theo_ma(ds))
	if lai:
		tra_mon_tay(p, lai)
		p["qua_da"] = [m for m in p.get("qua_da") or [] if m not in {x["ma"] for x in lai}]
		doc_gia(p)
		return cho_the(p), [], lai
	mon, doi = doi_mon_tay(p, ds, p.get("qua_da"))
	if not doi:
		return ds, [], []
	moi = cho_the(doc_gia(dict(p, mon=mon)))
	con = so_theo_ma(moi)
	if any(con.get(x["ma"], 0) < x["sl"] for x in doi):
		return ds, [], []
	p["mon"] = mon
	p["qua_da"] = list(p.get("qua_da") or []) + [x["ma"] for x in doi]
	p["qua_tay"] = list(p.get("qua_tay") or []) + [{"ma": x["ma"], "sl": x["sl"]} for x in doi]
	return moi, doi, []


def mon_theo_don(cac_ma):
	"""{mã đơn: [món quà máy đã thêm]} của các đơn ERP. Thẻ Tạo đơn lưu bản riêng không có dòng này, nên bảng xem đơn
	trong Chat và trang đơn của khách đọc thêm ở đây."""
	ma, ra = [m for m in cac_ma or [] if S.la_ma(m)], {}
	for ten, du_lieu in (frappe.db.sql("select name, du_lieu from `tab%s` where name in %%s and du_lieu like %%s" % S.DT, (ma, "%qua_cho%")) if ma else ()):
		ra[ten] = [{"ten": x["variation_info"]["name"], "sl": cint(x["quantity"]), "anh": (x["variation_info"].get("images") or [""])[0], "gia": 0, "qua": 1}
			for x in json.loads(du_lieu or "{}").get("items") or [] if x.get("qua_cho")]
	return ra


def _da_dung(km):
	from vagabond.khuyen_mai import _dem_da_dung

	return _dem_da_dung(km)


def _con_tang(km):
	return bool(cint(km.get("bat"))) and not (km.get("den_ngay") and getdate(nowdate()) > getdate(km["den_ngay"])) \
		and not (cint(km.get("so_lan_toi_da")) and _da_dung(km["name"]) >= cint(km["so_lan_toi_da"])) \
		and _bo_cho(km, None) != 0


def tinh_trang(cac_mon):
	"""Các chương trình tặng quà kèm những món này, cho đầu màn Kiểm bánh theo mùa."""
	if not cac_mon:
		return []
	ten = frappe.db.sql("select distinct parent from `tabVagabond CTKM Mon` where vai_tro = 'Dieu kien' and item_code in %s", (list(cac_mon),), pluck=True)
	from vagabond.khuyen_mai import luot_qua

	return [{"ten": k.ten, "da": _da_dung(k.name), "so": cint(k.so_lan_toi_da), "da_mon": sum(luot_qua(k.name).values()), "so_mon": cint(k.so_qua_toi_da), "den_ngay": str(k.den_ngay or ""), "con": 1 if _con_tang(k) else 0}
		for k in frappe.get_all(KM, filters={"name": ["in", ten or [""]], "tu_them": 1, "cach_thuc": ["in", CACH]},
			fields=["name", "ten", "bat", "cach_thuc", "so_lan_toi_da", "so_qua_toi_da", "den_ngay"], order_by="uu_tien asc, name asc", limit_page_length=0)]


def ten_qua_het(chi=None):
	"""Tên quà đã hết lượt, hết hạn hoặc chương trình đã tắt, để trang khách bỏ câu nhắc. Còn chương trình khác tặng cùng tên thì giữ."""
	loc = {"tu_them": 1, "ten_qua_web": ["is", "set"]}
	if chi is not None:
		loc["name"] = ["in", chi]
	con, het = set(), {}
	for k in frappe.get_all(KM, filters=loc, fields=["name", "bat", "cach_thuc", "so_lan_toi_da", "so_qua_toi_da", "den_ngay", "ten_qua_web"], limit_page_length=0):
		ten = _gon(k.ten_qua_web)
		con.add(ten.lower()) if _con_tang(k) else het.setdefault(ten.lower(), ten)
	return [ten for k, ten in het.items() if k not in con]


def khoi_cho_web(khoi):
	"""Dùng ở noi_dung_web.cong_khai. Hỏng thì giữ nguyên khối, trang khách không được trắng vì phần quà."""
	try:
		return bo_qua_het(khoi, ten_qua_het())
	except Exception:
		frappe.log_error(title="Vagabond: không đọc được quà tặng kèm", message=frappe.get_traceback())
		return khoi


# ---------------------------------------------------------------- hoá đơn, đơn Pancake cũ

def tang_tay(o, cac_ma):
	"""THUẦN. {mã quà: số Sales đã tự gõ vào đơn Pancake để tặng}. Tặng là dòng 0 đ, hoặc dòng có giá mà phần giảm cấp đơn đủ bù
	(Sales gõ khăn 68.000 đ rồi giảm đơn 68.000 đ). Dòng có giá không được giảm bù là khách mua thêm, không tính."""
	from vagabond.gia_pancake import dong_gia

	co, giam = {}, flt((o or {}).get("total_discount"))
	for x in (o or {}).get("items") or []:
		vi = x.get("variation_info") or {}
		ma, sl = str(vi.get("display_id") or "").strip(), flt(x.get("quantity"))
		if ma not in cac_ma or sl <= 0:
			continue
		gia = 0 if x.get("is_bonus_product") else flt(dong_gia(flt(vi.get("retail_price")), x)["gia_ban"])
		so = sl if gia <= 0 else min(sl, int(giam / gia + 0.0001))
		giam -= so * gia
		co[ma] = co.get(ma, 0) + so
	return co


def _qua_con_thieu(o):
	"""[(mã, số lượng, món)] quà đơn CŨ bên Pancake đang giữ mà trong đơn chưa có. MỘT nguồn cho hoá đơn và vận đơn.
	Đơn ERP đã có sẵn dòng quà trong đơn."""
	don = str((o or {}).get("id") or "").strip()
	if not don or (o or {}).get("so_don_erp") or S.la_ma(don):
		return []
	giu = _dang_giu(don)
	if not giu:
		return []
	from vagabond.khuyen_mai import doc_ctkm_cua_ma

	mua, tien = mua_cua(o.get("items"))
	qua = []
	for km in (doc_ctkm_cua_ma(x, _ma_cua_luot(giu[x])) for x in sorted(giu)):
		qua += vua(km, qua_cua(km, mua, tien), _bo_dang_giu(km, giu[km["name"]], cint(o.get("status")) in DA_GIAO)).items()
	co, thieu = tang_tay(o, {m for m, _sl in qua}), []
	for m, sl in qua:
		bot = min(sl, co.get(m, 0))
		co[m] = co.get(m, 0) - bot
		if sl > bot:
			thieu.append((m, sl - bot))
	sp = _san_pham([m for m, _sl in thieu])
	return [(m, sl, sp[m]) for m, sl in thieu if m in sp]


def dong_hoa_don(o):
	"""Dòng món quà cho hoá đơn và đơn đặt trước."""
	return [dict(DONG_TANG, item_code=m, qty=sl, price_list_rate=x["gia"]) for m, sl, x in _qua_con_thieu(o)]


def mon_van_don(o):
	"""Dòng món quà cho bảng món của vận đơn, để người soạn hàng thấy đúng số. Hỏng thì vận đơn vẫn có đủ món khách mua."""
	try:
		return [{"ma_hang": m, "ten": x["ten"], "so_luong": flt(sl), "gia": flt(x["gia"]), "tang": 1, "ghi_chu": ""} for m, sl, x in _qua_con_thieu(o)]
	except Exception:
		frappe.log_error(title="Vagabond: chưa thêm được quà vào vận đơn", message=frappe.get_traceback())
		return []


def soat_don_cu(dons):
	"""Đơn Pancake cũ đang giữ lượt: huỷ hoặc bỏ món phải mua thì trả lượt, đổi số món mua thì đếm lại số quà. Đơn giữ lượt
	trước được trước. dons: đơn lượt đồng bộ vừa đọc. Trả số lượt đã trả."""
	from vagabond.khuyen_mai import doc_ctkm_cua_ma, khoa_ctkm

	theo = {str(o.get("id")): o for o in dons or [] if o.get("id") and not S.la_ma(o.get("id"))}
	if not theo:
		return 0
	n, loc = 0, "from `tab%s` where don in %%s and ifnull(da_tra, 0) = 0 and ifnull(hoa_don, '') = ''" % LUOT
	khoa_ctkm(frappe.db.sql("select distinct ctkm " + loc, (list(theo),), pluck=True))
	for r in frappe.db.sql("select name, ctkm, don, so_qua " + loc + " order by luc, name for update", (list(theo),), as_dict=True):
		if not r.ctkm:
			continue
		o, km = theo[r.don], doc_ctkm_cua_ma(r.ctkm, _ma_cua_luot(r.name))
		qua = {} if cint(o.get("status")) in S.DA_HUY else qua_cua(km, *mua_cua(o.get("items")))
		if not qua:
			_tra(r.name, r.ctkm)
			n += 1
			continue
		# Đơn đã rời tiệm: số quà chỉ giữ hoặc bớt, hoá đơn phải đúng số đã đi (Codex #1180).
		da_di = cint(o.get("status")) in DA_GIAO
		so = sum(vua(km, qua, _bo_dang_giu(km, r.name, True) if da_di else _bo_cho(km, r.name, True)).values())
		if so != flt(r.so_qua):
			frappe.db.set_value(LUOT, r.name, "so_qua", so, update_modified=False)
	return n


def khi_ghi_so_hoa_don(doc, method=None):
	"""Hook Sales Invoice on_submit: nối lượt tặng của đơn với hoá đơn để báo cáo khuyến mãi truy được. Không chặn ghi sổ."""
	try:
		ma = [str(x).strip() for x in (doc.get("custom_pancake_id"), doc.get("custom_pancake_display_id")) if str(x or "").strip()]
		if ma and not doc.get("is_return"):
			frappe.db.sql("update `tab%s` set hoa_don = %%s where don in %%s and ifnull(hoa_don, '') = '' and ifnull(da_tra, 0) = 0" % LUOT, (doc.name, ma))
			frappe.db.sql("update `tabVagabond Voucher` v join `tab%s` s on s.voucher = v.name set v.hoa_don = %%s, v.tien_giam = s.tien_giam "
				"where s.don in %%s and ifnull(s.da_tra, 0) = 0 and v.trang_thai = 'Da dung' and v.hoa_don is null" % LUOT, (doc.name, ma))
	except Exception:
		frappe.log_error(title="Vagabond: chưa nối lượt quà tặng với hoá đơn", message=frappe.get_traceback())
