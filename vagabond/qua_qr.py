"""Quà trên mã QR, Le Petit Cadeau (v1218, #760 mục 1): phần chạm hệ thống. Phần quyết định ở qua_qr_thuan.

Khai ở phiếu Chương trình khuyến mãi, mục Quà trên mã QR. Ba nấc: Tắt, Mô phỏng (chỉ tính sẽ cấp bao nhiêu, không ai thấy mã),
Tự chạy. Đường đi:

  1. cap(): đơn trả đủ tiền sinh ĐÚNG MỘT quyền nhận quà. Khoá dòng chương trình rồi mới cộng ngân sách.
  2. Mã QR ở cuối bill quầy, link ở trang đơn và biên nhận của khách. Mã là chuỗi ngẫu nhiên, không mang mã đơn.
  3. nhan(): khách xác minh số điện thoại, quà vào Ví (Vagabond Voucher gắn đúng người). Quét lại ra đúng quà cũ.
  4. chon(): khách bấm Dùng cho đơn kế tiếp. Đơn đặt: qua_tang_don.xet thêm món 0 đ. Tại quầy: màn tính tiền hỏi qua_cho_quay,
     tự áp mã và tự thêm món. Mã trong ví là một, nên quầy và web cùng lúc chỉ một bên dùng được.
  5. quet(): 15 phút một lần bù đơn còn sót, hết hạn, thu hồi khi đơn gốc huỷ, đối chiếu giá vốn thật trên sổ kho.

Tệp này không ghi sổ cái, không ghi kho: món quà đi trong hoá đơn của khách như mọi món tặng đang có. Lỗi ở đây không chặn đơn."""

import re
import secrets

import json

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, add_to_date, cint, flt, get_datetime, getdate, now_datetime, nowdate

from vagabond import ho_chieu_thuan as H
from vagabond import phi_giao
from vagabond import qua_qr_thuan as T
from vagabond import so_don_erp_thuan as S

DT, KM, VC = "Vagabond Qua QR", "Vagabond CTKM", "Vagabond Voucher"
RE_MA = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
SO_NGAY_BU = 3        # đơn trả tiền trong bấy nhiêu ngày mà chưa có quyền thì bù
SO_NGAY_THEO = 60     # quà ĐÃ DÙNG còn theo dõi đơn gốc và giá vốn trong bấy nhiêu ngày; quà chưa dùng thì theo tới khi hết hạn
SO_NGAY_KHO = 2       # hoá đơn đã ghi sổ quá bấy nhiêu ngày mà món quà chưa trừ kho thì là ngoại lệ
COT = ["name", "ctkm", "ten_ctkm", "don", "ma", "trang_thai", "han_quet", "cau_qua", "mon_hua", "so_mon", "gia_von_uoc", "muc_don", "khach", "khach_goc",
	"voucher", "luc", "ngoai_le", "gia_von_that"]


# ---------------------------------------------------------------- chương trình, giá vốn

def _chi():
	"""Ca kiểm chỉ xét chương trình của ca, cùng cờ với quà tặng kèm đơn."""
	return getattr(frappe.flags, "vgb_chi_ctkm", None)


def _cac_ct():
	"""Tên các chương trình đang mở mã QR. Tự chạy trước Mô phỏng."""
	loc = {"bat": 1, "qr_che_do": ["in", ["Mo phong", "Tu chay"]], "cach_thuc": "Tang mon", "cach_ma": "Ma dung mot lan"}
	if _chi() is not None:
		loc["name"] = ["in", list(_chi()) or [""]]
	ds = frappe.get_all(KM, filters=loc, fields=["name", "qr_che_do", "uu_tien"], limit_page_length=0)
	return [k.name for k in sorted(ds, key=lambda k: (k.qr_che_do != "Tu chay", cint(k.uu_tien), k.name))]


def gia_von_mon(ma):
	"""Giá vốn một đơn vị kho của món, 0 là chưa biết. Lấy số CAO hơn giữa sổ kho và công thức để ngân sách không bị vượt."""
	r = frappe.db.sql("select sum(stock_value), sum(actual_qty) from `tabBin` where item_code = %s and actual_qty > 0", (ma,))[0]
	kho = flt(r[0]) / flt(r[1]) if flt(r[1]) > 0 else 0.0
	ct = 0.0
	if frappe.db.exists("BOM", {"item": ma, "is_active": 1, "docstatus": 1}):
		khoa = "vgb_qua_qr_von:%s" % ma
		cu = frappe.cache().get_value(khoa)
		if cu is None:
			from vagabond import bon_so_lai

			cu = flt((bon_so_lai.gia_von() or {}).get(ma))
			frappe.cache().set_value(khoa, cu, expires_in_sec=3600)
		ct = flt(cu)
	return max(kho, ct) or flt(frappe.db.get_value("Item", ma, "last_purchase_rate"))


def _mon(km):
	return [{"ma": m.get("item_code"), "sl": flt(m.get("so_luong")) or 1, "ten": frappe.db.get_value("Item", m.get("item_code"), "item_name") or m.get("item_code")}
		for m in km.get("dong_mon") or [] if m.get("vai_tro") != "Dieu kien"]


def _von_phan(mon):
	"""Giá vốn một phần quà. Một món chưa biết giá vốn là cả phần chưa biết."""
	von = [gia_von_mon(m["ma"]) * m["sl"] for m in mon]
	return sum(von) if von and all(v > 0 for v in von) else 0.0


def con_ngan_sach(ten, km, von, chay, khoa=True):
	"""Còn đủ ngân sách và lượt cho thêm một phần quà không. Khoá chương trình rồi mới cộng: hai đơn cùng tranh phần cuối thì đơn sau
	thấy đơn trước. Mô phỏng cộng riêng, không ăn vào ngân sách thật. khoa False chỉ để hiện lên trang, không dùng để cấp."""
	from vagabond import khuyen_mai as K

	if khoa:
		K.khoa_ctkm([ten])
	giu = frappe.db.sql("select gia_von_uoc, so_mon, trang_thai from `tab%s` where ctkm = %%s and trang_thai in %%s%s" % (DT, " for update" if khoa else ""), (ten, T.GIU_TIEN + (T.MO_PHONG,)), as_dict=True)
	giu = [r for r in giu if (r.trang_thai != T.MO_PHONG) == bool(chay)]
	return T.vua_ngan_sach(km.get("qr_ngan_sach"), sum(flt(r.gia_von_uoc) for r in giu), von) and T.con_luot(km, len(giu), sum(flt(r.so_mon) for r in giu), K.mon_moi_bo(km))


def con_luot_khach(km, khach, tt=T.DA_NHAN, khoa=True):
	"""Khách còn được hứa thêm một phần quà của chương trình không: quyền đã thu hồi không tính. Mô phỏng và đối chứng đếm riêng, theo khách của
	đơn gốc vì chưa ai nhận. Nơi cấp giữ khoá hồ sơ khách trước khi hỏi; khoa False chỉ để hiện lên trang."""
	tran = cint(km.get("lan_moi_khach"))
	loc = "khach = %s and trang_thai != %s" if tt == T.DA_NHAN else "khach_goc = %s and trang_thai = %s"
	return not tran or cint(frappe.db.sql("select count(*) from `tab" + DT + "` where ctkm = %s and " + loc + (" for update" if khoa else ""),
		(km["name"], khach, T.THU_HOI if tt == T.DA_NHAN else tt))[0][0]) < tran


def tao_ma(km, khach, sdt, han, nguon_ma, mon_hua):
	"""Mã trong ví của đúng một khách. mon_hua: các món và số lượng đã hứa (khuyen_mai.ghi_hua), sửa phiếu sau đó không làm đổi. Trả mã."""
	from vagabond import khuyen_mai as K
	from vagabond.zalo_kich_ban import cat

	vc = K._sinh_ma_moi(1)[0]
	frappe.get_doc({"doctype": VC, "ma": vc, "ctkm": km["name"], "ten_ctkm": cat(km.get("ten"), 140), "trang_thai": "Chua dung", "han_dung": han,
		"khach": cat(frappe.db.get_value("Customer", khach, "customer_name"), 140), "sdt": sdt, "danh_cho": khach, "gui_cho": nguon_ma, "mon_hua": mon_hua,
		"chi_nguoi_nhan": 1}).insert(ignore_permissions=True)
	return vc


# ---------------------------------------------------------------- đơn gốc

def _tien_banh(o):
	"""Tiền bánh khách thật trả của đơn ERP: trừ mọi giảm giá, kể cả phần trả bằng điểm (cua_don ghi riêng ở giam_diem)."""
	from vagabond.qua_tang_don import mua_cua

	mon = [x for x in o.get("items") or [] if not phi_giao.la_phi_giao((x.get("variation_info") or {}).get("display_id"))]
	return mua_cua(mon)[1] - flt(o.get("total_discount")) - flt(o.get("giam_diem"))


def _khach_cua_sdt(sdt):
	"""Khách đúng một hồ sơ mang số này. Nhiều hồ sơ hay không có thì rỗng, không tự gộp."""
	from vagabond import nhap_khach, thanh_vien

	so = nhap_khach.sdt_chuan(sdt)
	kh, _ly = thanh_vien._khach_cua_so(so) if so else (None, "")
	return (kh or {}).get("name") or ""


def _bot_phi(where):
	"""SQL: tiền bánh sau giảm giá của các hoá đơn theo điều kiện, không gồm phí giao (dòng phí riêng, giá đã có thuế)."""
	return """select sum(s.grand_total - ifnull((select sum(i.amount) from `tabSales Invoice Item` i where i.parent = s.name and i.item_code = %s), 0))
		from `tabSales Invoice` s where """ + where


def _tien_hd(si):
	return flt(frappe.db.sql(_bot_phi("s.name = %s"), (phi_giao.MA_PHI_GIAO, si))[0][0])


def _da_tra_lai(si):
	"""Tiền bánh đã trả lại khách trên một hoá đơn, số âm. Hoàn một phần tiền hay trả hàng đều lập hoá đơn trả."""
	return flt(frappe.db.sql(_bot_phi("s.return_against = %s and s.is_return = 1 and s.docstatus = 1"), (phi_giao.MA_PHI_GIAO, si))[0][0])


def nguon(don):
	"""Đơn gốc của một quyền: {don, tien (tiền bánh khách trả), khach, luc, xong (đã trả đủ), huy}. None là không có đơn."""
	from vagabond import khuyen_mai as K
	from vagabond.gia_si_don import khach_si

	don = str(don or "").strip()
	if S.la_ma(don):
		d = frappe.db.get_value(S.DT, don, ["trang_thai", "phai_tra", "da_tra", "sdt", "nguon", "creation", "du_lieu"], as_dict=True)
		if not d:
			return None
		o = frappe.parse_json(d.du_lieu or "{}")
		tt = cint(d.trang_thai)
		# Hoàn tiền đi trên hoá đơn của đơn, sổ đơn không đổi theo.
		tra = sum(_da_tra_lai(si) for si in frappe.get_all("Sales Invoice", filters={"custom_pancake_id": don, "is_return": 0, "docstatus": 1}, pluck="name"))
		return {"don": don, "tien": _tien_banh(o) + tra, "khach": _khach_cua_sdt(d.sdt), "luc": d.creation, "huy": tt in S.DA_HUY or tt in (4, 5),
			"xong": not khach_si(_khach_cua_sdt(d.sdt)) and flt(d.phai_tra) > 0 and (flt(d.da_tra) >= flt(d.phai_tra) - 0.5 or tt == S.TT_DA_NHAN) and (d.nguon or "") not in K.NGUON_KHONG_GIAM_HANG}
	si = frappe.db.get_value("Sales Invoice", don, ["name", "docstatus", "is_return", "vgb_huy", "vgb_tam_tinh", "custom_nguon",
		"vgb_pt_thanh_toan", "customer", "creation", "custom_pancake_id", "vgb_quay"], as_dict=True)
	if not si or cint(si.is_return):
		return None
	if S.la_ma(str(si.custom_pancake_id or "")):
		return nguon(si.custom_pancake_id)  # hoá đơn của đơn ERP: một đơn một quyền, không cấp thêm theo hoá đơn
	from vagabond.ban_hang import KHACH_LE

	khach = si.customer if not str(si.customer or "").startswith(KHACH_LE) else ""
	return {"don": don, "tien": _tien_hd(don) + _da_tra_lai(don), "khach": khach, "luc": si.creation, "huy": bool(cint(si.vgb_huy) or si.docstatus == 2),
		"xong": not khach_si(khach) and not cint(si.vgb_tam_tinh) and (si.vgb_pt_thanh_toan or "") not in ("Hàng tặng", "Công nợ")
			and (si.custom_nguon or "") not in K.NGUON_KHONG_GIAM_HANG and bool(str(si.vgb_quay or "").strip())}  # chỉ hoá đơn lập tại quầy; hoá đơn Pancake kéo về không có mã quầy


def _con_dat(don, muc):
	if H.la_khoa(don):  # quà của Hộ chiếu bánh: không có đơn gốc, đếm lại dấu
		from vagabond import ho_chieu

		return ho_chieu.con_dat(don)
	n = nguon(don)
	return bool(n) and T.don_con_dat(n["tien"], muc, n["huy"])


# ---------------------------------------------------------------- 1. cấp quyền

def cua_don(don):
	return frappe.db.get_value(DT, {"don": don}, COT, as_dict=True)


def cap(don):
	"""Quyền nhận quà của một đơn, tạo khi chưa có và đủ điều kiện. Gọi bao nhiêu lần cũng một quyền. Không tự commit."""
	from vagabond import khuyen_mai as K

	n = nguon(don)
	if not n:
		return None
	cu = cua_don(n["don"])
	if cu or n["huy"] or not n["xong"]:
		return cu
	for ten in _cac_ct():
		km = K._doc_ctkm(ten)
		if flt(n["tien"]) < flt(km.get("qr_don_tu")) or not K._hop_thoi_gian(km, n["luc"])[0] \
				or (km.get("qr_tu_luc") and get_datetime(n["luc"]) < get_datetime(km["qr_tu_luc"])):
			continue
		mon = _mon(km)
		von = _von_phan(mon)
		chay = km["qr_che_do"] == "Tu chay"
		if not con_ngan_sach(ten, km, von, chay):
			continue
		hom = getdate(nowdate())
		han = add_days(hom, cint(km.get("qr_quet_ngay")) or 30)
		if km.get("den_ngay"):
			han = min(getdate(han), getdate(km["den_ngay"]))
		tt = T.MO_PHONG if not chay else T.DOI_CHUNG if T.la_doi_chung(ten, n["khach"] or n["don"], km.get("qr_doi_chung")) else T.CHO_NHAN
		try:
			frappe.db.savepoint("vgb_cap_qua_qr")
			frappe.get_doc({"doctype": DT, "ctkm": ten, "ten_ctkm": km.get("ten"), "don": n["don"], "ma": secrets.token_urlsafe(18), "trang_thai": tt,
				"luc": now_datetime(), "kiem_luc": now_datetime(), "han_quet": han, "cau_qua": T.cau_qua(mon)[:140], "mon_hua": K.ghi_hua(mon), "so_mon": sum(m["sl"] for m in mon),
				"gia_von_uoc": von, "muc_don": km.get("qr_don_tu"), "khach_goc": n["khach"]}).insert(ignore_permissions=True)
		except frappe.UniqueValidationError:
			frappe.db.rollback(save_point="vgb_cap_qua_qr")  # lượt chạy cùng lúc đã cấp cho đơn này
			frappe.clear_messages()
		# Đọc có khoá: thua lượt chạy cùng lúc thì ảnh chụp giao dịch chưa thấy quyền kia vừa ghi.
		return frappe.db.get_value(DT, {"don": n["don"]}, COT, as_dict=True, for_update=True)
	return None


def cap_nen(don):
	"""Việc nền ngay sau khi đơn nhận đủ tiền."""
	try:
		cap(don)
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Quà trên mã QR: chưa cấp được, lượt quét sau sẽ bù", message=frappe.get_traceback())


def xep_cap(don):
	"""Gọi từ nơi đơn vừa nhận đủ tiền. Không có chương trình nào mở thì không xếp việc."""
	try:
		if _cac_ct():
			frappe.enqueue("vagabond.qua_qr.cap_nen", queue="short", enqueue_after_commit=True, don=don)
	except Exception:
		frappe.log_error(title="Quà trên mã QR: chưa xếp được việc cấp", message=frappe.get_traceback())


def link(ma):
	from vagabond.ten_mien import link_gui_khach

	return link_gui_khach("/thanh-vien") + "?mo-qua=" + ma


def cho_khach(don, cap_moi=False):
	"""Khối quà cho bill quầy, trang đơn, biên nhận: {link, qua, han} khi còn chờ người nhận. Lỗi thì không có khối, trang vẫn chạy.
	cap_moi chỉ dùng ở đường POST (in bill), trang khách là GET nên chỉ đọc."""
	from vagabond.zalo_kich_ban import ngay_vn

	try:
		q = cap(don) if cap_moi else cua_don(don)
		if not q or q.trang_thai != T.CHO_NHAN or getdate(q.han_quet) < getdate(nowdate()) or not _con_dat(q.don, q.muc_don):
			return None
		return {"link": link(q.ma), "qua": q.cau_qua, "han": ngay_vn(q.han_quet)}
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		frappe.log_error(title="Quà trên mã QR: chưa đọc được quà của đơn", message=frappe.get_traceback())
		return None


def cho_trang_don(don):
	"""cho_khach kèm chữ của khối quà, lấy cùng nhãn trang biên nhận web dùng (trang/tt.html không nạp bộ nhãn)."""
	q = cho_khach(don)
	if q:
		from vagabond import noi_dung_web

		nhan = noi_dung_web.nhan_cong_khai()
		q["chu"] = {k: nhan["bn1218_" + k] for k in ("qua", "han", "nhan")}
	return q


# ---------------------------------------------------------------- 2. khách mở quà

def _phien():
	"""(số nội địa, khách, lý do) của phiên thành viên đang mở."""
	from vagabond import thanh_vien as tv

	so_ = tv._so_phien()
	if not so_:
		return "", None, "chua_dang_nhap"
	nd = tv._dn()._sdt_noi_dia(so_)
	kh, ly = tv._khach_cua_so(nd)
	return nd, kh, ly


def _quyen(ma, khoa=False):
	ma = str(ma or "").strip()
	if not RE_MA.match(ma):
		return None
	return frappe.db.get_value(DT, {"ma": ma}, COT, as_dict=True, for_update=khoa)


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=60, seconds=600)
def xem(ma=None):
	"""Trang mở quà trước khi đăng nhập: chỉ tên món, hạn. Không mã đơn, không tên hay số của ai."""
	from vagabond.thanh_vien import _khong_cache
	from vagabond.zalo_kich_ban import ngay_vn

	_khong_cache()
	q = _quyen(ma)
	if not q or q.trang_thai in (T.MO_PHONG, T.DOI_CHUNG):
		return {"ok": 0, "ly_do": "qua_khong_thay"}
	if q.trang_thai == T.CHO_NHAN:
		if getdate(q.han_quet) < getdate(nowdate()):
			return {"ok": 0, "ly_do": "qua_het_han"}
		return {"ok": 1, "qua": q.cau_qua, "han": ngay_vn(q.han_quet)}
	if q.trang_thai == T.THU_HOI or (q.trang_thai == T.HET_HAN and not q.khach):
		return {"ok": 0, "ly_do": "qua_het_han" if q.trang_thai == T.HET_HAN else "qua_thu_hoi"}
	# Đã có người nhận: chính người đó đăng nhập thì thấy lại quà, người khác chỉ biết là đã nhận.
	return {"ok": 1, "qua": q.cau_qua, "da_nhan": 1}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def nhan(ma=None):
	"""Khách đã xác minh số nhận quà vào Ví. Gọi lại (quét lại, mất mạng giữa chừng) trả đúng quà cũ, không cấp thêm."""
	from vagabond import khuyen_mai as K
	from vagabond import thanh_vien as tv
	from vagabond.zalo_kich_ban import ngay_vn

	tv._khong_cache()
	nd, kh, ly = _phien()
	if not nd:
		return {"ok": 0, "ly_do": ly}
	if not _quyen(ma):
		return {"ok": 0, "ly_do": "qua_khong_thay"}
	if K._la_sdt_nhan_vien(nd):
		return {"ok": 0, "ly_do": "qua_nhan_vien"}
	khach = (kh or {}).get("name")
	if not khach:
		khach, ly = tv._khach_hoac_tao("0" + nd[-9:]) if not ly else (None, ly)
		if not khach:
			return {"ok": 0, "ly_do": ly}
	from vagabond.gia_si_don import khach_si

	if khach_si(khach):
		return {"ok": 0, "ly_do": "khach_si"}
	# Hồ sơ khách trước, quyền sau: hai mã của cùng một khách cũng xếp hàng, nên trần mỗi khách không bị lách.
	tv.khoa_ho_so(khach)
	q = _quyen(ma, khoa=True)
	if q.khach and q.khach != khach:
		return {"ok": 0, "ly_do": "qua_nguoi_khac"}
	if q.khach:
		v = frappe.db.get_value(VC, q.voucher, ["han_dung", "trang_thai"], as_dict=True) or {}
		return {"ok": 1, "cu": 1, "qua": q.cau_qua, "ma": q.voucher, "han": ngay_vn(v.get("han_dung")) if v.get("han_dung") else "",
			"trang_thai": tv.trang_thai_voucher(v, tv._hom_nay())}
	if q.trang_thai != T.CHO_NHAN or getdate(q.han_quet) < getdate(nowdate()):
		return {"ok": 0, "ly_do": {T.THU_HOI: "qua_thu_hoi", T.MO_PHONG: "qua_khong_thay", T.DOI_CHUNG: "qua_khong_thay"}.get(q.trang_thai, "qua_het_han")}
	if not _con_dat(q.don, q.muc_don):
		return {"ok": 0, "ly_do": "qua_thu_hoi"}
	km = K._doc_ctkm(q.ctkm)
	han = tv.han_ma_vi(km, tv._hom_nay(), None)
	if not cint(km.get("bat")) or not han:
		return {"ok": 0, "ly_do": "qua_het_han"}
	if not con_luot_khach(km, khach):
		return {"ok": 0, "ly_do": "qua_het_luot"}
	vc = tao_ma(km, khach, nd, han, "Quà trên mã QR", q.mon_hua)
	frappe.db.set_value(DT, q.name, {"trang_thai": T.DA_NHAN, "khach": khach, "nhan_luc": now_datetime(), "voucher": vc})
	frappe.db.commit()
	return {"ok": 1, "cu": 0, "qua": q.cau_qua, "ma": vc, "han": ngay_vn(han), "trang_thai": "dung_duoc"}


# ---------------------------------------------------------------- 3. chọn dùng, tự vào đơn

def chon_duoc(km):
	"""Mã tặng món thì hệ thống tự thêm được món vào đơn. Mã giảm tiền vẫn theo cách cũ."""
	return (km or {}).get("cach_thuc") in T.CACH_TANG and not cint((km or {}).get("can_otp"))


def anh_ten_mon(ctkm, hua=None):
	"""Món quà cho trang khách: [{ma, ten, sl, anh}]. hua: món đã hứa ghi trên mã, có thì chỉ trả các món đó."""
	from vagabond.khuyen_mai import doc_hua

	mon = [frappe._dict(item_code=m, so_luong=sl) for m, sl in doc_hua(hua)] or frappe.get_all("Vagabond CTKM Mon", filters={"parent": ctkm, "parenttype": KM, "vai_tro": ["!=", "Dieu kien"]}, fields=["item_code", "so_luong"],
		order_by="idx asc", limit_page_length=0)
	it = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", [m.item_code for m in mon] or [""]]}, fields=["name", "item_name", "image"], limit_page_length=0)}
	return [{"ma": m.item_code, "ten": (it.get(m.item_code) or {}).get("item_name") or m.item_code, "sl": flt(m.so_luong) or 1, "anh": (it.get(m.item_code) or {}).get("image") or ""} for m in mon]


def con_chon(luc):
	return bool(luc) and get_datetime(luc) >= add_to_date(now_datetime(), hours=-T.CHON_GIO)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=40, seconds=600)
def chon(ma=None, bat=1):
	"""Khách bấm Dùng cho đơn kế tiếp (bat 1) hoặc Để dùng sau (bat 0) ở Ví quà. Mỗi lúc một mã."""
	from vagabond import thanh_vien as tv

	tv._khong_cache()
	nd, kh, ly = _phien()
	if not kh:
		return {"ok": 0, "ly_do": ly or "chua_dang_nhap"}
	ma = str(ma or "").strip().upper()[:20]
	tv.khoa_ho_so(kh["name"])
	v = frappe.db.get_value(VC, ma, ["name", "danh_cho", "trang_thai", "han_dung", "ctkm"], as_dict=True, for_update=True)
	if not v or v.danh_cho != kh["name"]:
		return {"ok": 0, "ly_do": "qua_khong_thay"}
	if v.trang_thai != "Chua dung" or (v.han_dung and getdate(v.han_dung) < getdate(nowdate())):
		return {"ok": 0, "ly_do": "qua_da_dung" if v.trang_thai == "Da dung" else "qua_het_han"}
	if not chon_duoc(frappe.db.get_value(KM, v.ctkm, ["cach_thuc", "can_otp"], as_dict=True)):
		return {"ok": 0, "ly_do": "qua_khong_thay"}
	frappe.db.sql("update `tab%s` set chon_dung = null where danh_cho = %%s and trang_thai = 'Chua dung' and chon_dung is not null" % VC, (kh["name"],))
	if cint(bat):
		frappe.db.set_value(VC, ma, "chon_dung", now_datetime())
	frappe.db.commit()
	return {"ok": 1, "chon": 1 if cint(bat) else 0, "gio": T.CHON_GIO}


def ma_da_chon(khach, khoa_ma=None):
	"""Mã khách đang chọn dùng và còn dùng được, None là không có. khoa_ma: đọc lại đúng mã này dưới khoá, ngay trước khi tiêu."""
	if not khach:
		return None
	r = frappe.db.sql("select name, ctkm, chon_dung, han_dung, trang_thai, gui_cho, chi_nguoi_nhan from `tab%s` where danh_cho = %%s and trang_thai = 'Chua dung' and chon_dung >= %%s "
		"and ifnull(han_dung, '9999-12-31') >= %%s%s order by chon_dung desc limit 1%s" % (VC, " and name = %s" if khoa_ma else "", " for update" if khoa_ma else ""),
		(khach, add_to_date(now_datetime(), hours=-T.CHON_GIO), nowdate()) + ((khoa_ma,) if khoa_ma else ()), as_dict=True)
	if not r:
		return None
	from vagabond import khuyen_mai as K

	km = frappe.db.get_value(KM, r[0].ctkm, ["name", "doi_tuong", "vi_phat", "qr_tu_luc", "hc_tu_ngay"], as_dict=True)
	return r[0] if goc_con_dat(r[0].name) and not K.chan_khach_si(km, khach, r[0]) else None


def goc_con_dat(ma):
	"""Mã trong ví sinh từ mã QR mà đơn gốc vừa huỷ hay hoàn tiền: không cho dùng ngay, không chờ lượt quét thu hồi.
	Mọi cửa tiêu mã đều hỏi hàm này (khuyen_mai._tra_ma và ma_da_chon). Mã thường luôn đạt."""
	q = frappe.db.get_value(DT, {"voucher": ma}, ["don", "muc_don"], as_dict=True)
	return not q or _con_dat(q.don, q.muc_don)


def cho_don(o):
	"""Mã khách đã chọn cho đơn đặt sắp lập. Đơn web phải đúng phiên đăng nhập của số đặt: gõ số người khác không lấy được quà."""
	if o.get("tu_web") and not o.get("khach_phien"):
		return None
	from vagabond.qua_tang_don import _sdt

	return ma_da_chon(_khach_cua_sdt(_sdt(o)))


def con_hang(o, qua):
	"""Món quà còn đủ cho ngày nhận của đơn không: None là hết, còn thì trả phần giữ bánh {ô snapshot: khối} để giu_cho_qua ghi vào đơn web.
	Bánh đọc đúng phép giữ bánh của web (theo phiếu ngày và theo mẻ); món mua về đọc tồn kho."""
	from vagabond import giu_ton_web
	from vagabond.cua_don import _giao_vn

	giao = _giao_vn(o)
	da = {}
	if not o.get("tu_web"):  # đơn web đã giữ phần khách mua từ bước trước
		for x in o.get("items") or []:
			if not x.get("qua_cho"):
				da[x.get("variation_id")] = da.get(x.get("variation_id"), 0) + cint(x.get("quantity"))
	hang = [{"variation_id": m, "quantity": cint(sl) + da.get(m, 0)} for m, sl in qua.items()]
	giu = {}
	for o_giu, ham in ((giu_ton_web.O, giu_ton_web.kiem_va_giu), (giu_ton_web.O_RF, giu_ton_web.kiem_va_giu_refill)) if giao else ():
		thieu, khoi = ham(hang, str(getdate(giao)))
		if thieu:
			return None
		if khoi:
			giu[o_giu] = khoi
	co_phieu = {m for k in giu.values() for m in k.get("dong") or {}}
	return giu if _du_kho({h["variation_id"]: h["quantity"] for h in hang if h["variation_id"] not in co_phieu}) else None


def giu_cho_qua(don_web, giu):
	"""Cộng phần bánh của món quà vào chỗ giữ của đơn web, cùng giao dịch với lúc thêm quà: khách kế tiếp thấy ngay suất đã lấy.
	Đơn web lưu chỗ giữ món khách mua trước khi quà được thêm. Nhịp đếm Kiểm bánh và đổi, huỷ đơn đọc cùng khối này."""
	from vagabond import giu_ton_web as g

	if not giu or not don_web:
		return
	r = frappe.db.sql("select snapshot, ngay_nhan from `tab%s` where name = %%s for update" % g.DT, (don_web,), as_dict=True)
	if not r:
		return
	snap = json.loads(r[0].snapshot or "{}")
	for k, khoi in giu.items():
		cu = snap.setdefault(k, dict(khoi, dong={}))
		for m, sl in khoi["dong"].items():
			cu["dong"][m] = cint(cu["dong"].get(m)) + cint(sl)
	frappe.db.set_value(g.DT, don_web, {"snapshot": json.dumps(snap, ensure_ascii=False), g.O_NGAY: g.ngay_nguon(snap, r[0].ngay_nhan)}, update_modified=False)


def _du_kho(can, kho=None):
	"""Món có theo dõi tồn mà không làm từ công thức thì tổng tồn phải đủ. Bánh làm trong ngày chưa nhập kho nên không xét."""
	for m, sl in can.items():
		if cint(frappe.db.get_value("Item", m, "is_stock_item")) and not frappe.db.exists("BOM", {"item": m, "is_active": 1}):
			loc = "item_code = %s" + (" and warehouse = %s" if kho else "")
			if flt(frappe.db.sql("select sum(actual_qty) from `tabBin` where " + loc, (m, kho) if kho else (m,))[0][0]) < sl:
				return False
	return True


@frappe.whitelist()
def qua_cho_quay(khach=None, sdt=None, quay=None, nguon=None):
	"""Màn tính tiền hỏi ngay khi hoá đơn đã gắn khách: khách này có đang chọn dùng quà không. Thu ngân không gõ mã.
	Trả {ma, ten} hoặc {}. Quà hết hàng thì không áp, ở lại ví của khách."""
	from vagabond import khuyen_mai as K

	K._kiem_quyen()
	khach = str(khach or "").strip() or _khach_cua_sdt(sdt)
	v = ma_da_chon(khach)
	if not v:
		return {}
	km = K.doc_ctkm_cua_ma(v.ctkm, v.name)
	if not cint(km.get("bat")) or not K._hop_thoi_gian(km)[0] or not K._hop_kenh(km, nguon, quay)[0]:
		return {}
	mon = _mon(km)
	if not _du_kho({m["ma"]: m["sl"] for m in mon}):
		return {"het": 1, "ten": T.cau_qua(mon)}
	return {"ma": v.name, "ten": T.cau_qua(mon), "mon": [{"item_code": m["ma"], "ten": m["ten"], "qty": m["sl"], "rate": K._gia_ban(m["ma"])} for m in mon]}


# ---------------------------------------------------------------- 4. đối soát

def _hoa_don_doi(q, v):
	"""(hoá đơn đã đổi quà, mã đơn đặt). Đơn đặt thì tìm hoá đơn còn hiệu lực theo mã đơn, vì hoá đơn có thể đã lập lại."""
	don = frappe.db.get_value("Vagabond CTKM Su Dung", {"voucher": q.voucher, "da_tra": 0}, "don", order_by="creation desc") or ""
	if don:
		hd = frappe.db.get_value("Sales Invoice", {"custom_pancake_id": don, "docstatus": 1, "is_return": 0}, "name", order_by="creation desc")
		return hd or "", don
	return (v or {}).get("hoa_don") or "", ""


def gia_von_that(hd, mon):
	"""(giá vốn thật của phần quà, còn thiếu trừ kho không) đọc trên sổ kho của đúng hoá đơn đó, kể cả phiếu trừ bù."""
	from vagabond import tru_kho_bu

	tru = {}
	for (ma, _kho), sl in (tru_kho_bu.da_tru_nhieu([hd]).get(hd) or {}).items():
		tru[ma] = tru.get(ma, 0) + flt(sl)
	tien = {r[0]: flt(r[1]) for r in frappe.db.sql("""select item_code, sum(t) from (
			select item_code, -stock_value_difference t from `tabStock Ledger Entry` where voucher_type = 'Sales Invoice' and voucher_no = %(hd)s and is_cancelled = 0
			union all select sle.item_code, -sle.stock_value_difference from `tabStock Ledger Entry` sle join `tabStock Entry` s on s.name = sle.voucher_no
				where sle.voucher_type = 'Stock Entry' and s.vgb_hd_tru_bu = %(hd)s and s.docstatus = 1 and sle.is_cancelled = 0) x group by item_code""", {"hd": hd})}
	von, thieu = 0.0, False
	for m in mon:
		if not cint(frappe.db.get_value("Item", m["ma"], "is_stock_item")):
			continue
		if tru.get(m["ma"], 0) + 0.0001 < m["sl"]:
			thieu = True
		if tru.get(m["ma"], 0) > 0:
			von += tien.get(m["ma"], 0) / tru[m["ma"]] * m["sl"]
	return von, thieu


def soat(ten):
	"""Đưa một quyền về đúng trạng thái theo đơn gốc, mã trong ví, hoá đơn và sổ kho. Chạy lại không đổi gì thêm. Không tự commit."""
	q = frappe.db.get_value(DT, ten, COT, as_dict=True, for_update=True)
	if not q or q.trang_thai in (T.MO_PHONG, T.DOI_CHUNG):
		return None
	v = frappe.db.get_value(VC, q.voucher, ["name", "trang_thai", "han_dung", "hoa_don"], as_dict=True, for_update=True) if q.voucher else None
	hc = H.la_khoa(q.don)
	tt, huy_ma, loi = T.buoc_tiep(q, v, _con_dat(q.don, q.muc_don), nowdate())
	if loi and hc:
		loi = "Khách trả bánh sau khi dùng quà hộ chiếu, không còn đủ hành tinh"
	if huy_ma:
		frappe.db.set_value(VC, q.voucher, {"trang_thai": "Da huy", "ghi_chu": "Khách trả bánh, không còn đủ hành tinh" if hc else "Đơn gốc đã huỷ hoặc hoàn tiền"})
	moi = {"trang_thai": tt, "ngoai_le": loi, "kiem_luc": now_datetime()}
	if tt == T.DA_DUNG:
		from vagabond import khuyen_mai as K

		hd, don = _hoa_don_doi(q, v)
		moi.update(hoa_don_doi=hd or None, don_doi=don)
		h = frappe.db.get_value("Sales Invoice", hd, ["docstatus", "vgb_huy", "posting_date"], as_dict=True) if hd else None
		if h and (cint(h.vgb_huy) or h.docstatus == 2):
			moi["ngoai_le"] = loi or "Hoá đơn đổi quà đã huỷ mà mã chưa trả về ví"
		elif h and h.docstatus == 1:
			moi["gia_von_that"], thieu = gia_von_that(hd, _mon(K.doc_ctkm_cua_ma(q.ctkm, q.voucher)))
			if thieu and getdate(h.posting_date) < getdate(add_days(nowdate(), -SO_NGAY_KHO)):
				moi["ngoai_le"] = loi or "Món quà chưa trừ đủ kho trên hoá đơn đổi quà"
	frappe.db.set_value(DT, ten, moi)
	return tt


def _bu_don(chi=None):
	"""Đơn đã trả tiền mà chưa có quyền (việc nền hỏng, máy tắt giữa chừng)."""
	ct = _cac_ct()
	if not ct:
		return 0
	muc = min(flt(x) for x in frappe.get_all(KM, filters={"name": ["in", ct]}, pluck="qr_don_tu", limit_page_length=0))
	n = 0
	for don in frappe.db.sql("""select d.name from `tab%s` d left join `tab%s` q on q.don = d.name where q.name is null and d.modified >= %%s
			and d.phai_tra >= %%s and d.trang_thai not in (4, 5, 6, 7) and d.name >= 'A' and (d.da_tra >= d.phai_tra - 0.5 or d.trang_thai = 3)%s order by d.creation"""
			% (S.DT, DT, " and d.name in %s" if chi is not None else ""),
			(add_days(nowdate(), -SO_NGAY_BU), muc) + ((tuple(chi) or ("",),) if chi is not None else ()), pluck=True):
		n += 1 if _an_toan(cap, don) else 0
	return n


def _can_soat():
	"""Quyền cần xem lại: đang chờ hết hạn, mã trong ví vừa đổi, đơn gốc hay hoá đơn của đơn vừa đổi hoặc vừa có hoá đơn trả, hoá đơn đổi quà chưa có giá vốn."""
	loc, gt = "", {"nay": nowdate(), "tu": add_days(nowdate(), -SO_NGAY_THEO), "mo": (T.CHO_NHAN, T.DA_NHAN, T.DA_DUNG)}
	if _chi() is not None:
		loc, gt["chi"] = " and q.ctkm in %(chi)s", tuple(_chi()) or ("",)
	return frappe.db.sql("""select distinct q.name from `tab%s` q left join `tab%s` v on v.name = q.voucher left join `tab%s` d on d.name = q.don
		left join `tabSales Invoice` s on s.name = q.don left join `tabSales Invoice` e on e.custom_pancake_id = q.don
		left join `tabSales Invoice` tr on tr.return_against = ifnull(e.name, q.don) and tr.is_return = 1
		left join `tabSales Invoice` hd on hd.name = q.hoa_don_doi
		where q.trang_thai in %%(mo)s and (q.luc >= %%(tu)s or q.trang_thai != 'Da dung' or v.trang_thai != 'Da dung')%s and ((q.trang_thai = 'Cho nhan' and q.han_quet < %%(nay)s)
			or (q.trang_thai = 'Da nhan' and (v.trang_thai != 'Chua dung' or v.han_dung < %%(nay)s)) or (q.trang_thai = 'Da dung'
				and (ifnull(q.gia_von_that, 0) = 0 or ifnull(q.ngoai_le, '') != '' or v.trang_thai != 'Da dung' or hd.modified > q.kiem_luc))
			or d.modified > q.kiem_luc or s.modified > q.kiem_luc or e.modified > q.kiem_luc or tr.modified > q.kiem_luc
			or (left(q.don, 3) = 'HC:' and exists (select 1 from `tabSales Invoice` x where x.customer = q.khach_goc and x.modified > q.kiem_luc
				and (x.is_return = 1 or x.docstatus = 2 or x.vgb_huy = 1))))""" % (DT, VC, S.DT, loc), gt, pluck=True)


def _an_toan(ham, x):
	"""Mỗi bản ghi một giao dịch: một dòng hỏng không chặn các dòng sau."""
	try:
		ra = ham(x)
		frappe.db.commit()
		return ra
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Quà trên mã QR: chưa soát được %s" % x, message=frappe.get_traceback())
		return None


def quet(chi=None):
	"""15 phút một lần. chi: mã đơn của ca kiểm."""
	bu = _bu_don(chi)
	ds = _can_soat()
	for ten in ds:
		_an_toan(soat, ten)
	return {"bu": bu, "soat": len(ds)}


# ---------------------------------------------------------------- 5. số liệu trên phiếu chương trình

def _nhom_30(ds):
	"""{khach, quay_lai, lai} trong 30 ngày sau đơn gốc của các khách biết danh tính. Lãi đã bù trả hàng, đã trừ giá vốn món quà (lai_khach)."""
	from vagabond import lai_khach

	dau = {}
	for r in ds:
		if r.khach_goc and (r.khach_goc not in dau or r.luc < dau[r.khach_goc]):
			dau[r.khach_goc] = r.luc
	hd = [x for x in lai_khach.hoa_don(dau, min(dau.values())) if add_to_date(dau[x["khach"]], hours=1) < x["luc"] <= add_days(dau[x["khach"]], 30)] if dau else []
	return {"khach": len(dau), "quay_lai": len({x["khach"] for x in hd}), "lai": sum(x["lai"] for x in hd)}


@frappe.whitelist()
def so_lieu(ctkm=None):
	"""Số cấp, nhận, đổi, ngoại lệ, giá vốn, khách quay lại của một chương trình. Chỉ đọc."""
	from vagabond import khuyen_mai as K

	K._kiem_quyen_sua()
	ds = frappe.get_all(DT, filters={"ctkm": ctkm}, fields=["name", "don", "trang_thai", "luc", "khach_goc", "gia_von_uoc", "gia_von_that", "ngoai_le", "hoa_don_doi"],
		order_by="luc desc", limit_page_length=0)
	dem = {}
	for r in ds:
		dem[r.trang_thai] = dem.get(r.trang_thai, 0) + 1
	le = [r for r in ds if r.ngoai_le]
	ra = T.tom_tat(dem, len(le))
	giu = [r for r in ds if r.trang_thai in T.GIU_TIEN]
	that = [r for r in ds if r.trang_thai == T.DA_DUNG]
	ra.update(giu_ngan_sach=sum(flt(r.gia_von_uoc) for r in giu), von_doi=sum(flt(r.gia_von_that) or flt(r.gia_von_uoc) for r in that),
		von_mo_phong=sum(flt(r.gia_von_uoc) for r in ds if r.trang_thai == T.MO_PHONG),
		cac_le=[{"don": frappe.db.get_value("Customer", r.khach_goc, "customer_name") if H.la_khoa(r.don) else r.don, "hoa_don": r.hoa_don_doi or "", "ly_do": r.ngoai_le} for r in le[:20]])
	cu = [r for r in ds if get_datetime(r.luc) <= add_days(now_datetime(), -30)]
	co = [r for r in cu if r.trang_thai not in (T.MO_PHONG, T.DOI_CHUNG)]
	ra["so_sanh"] = T.so_sanh(_nhom_30(co), _nhom_30([r for r in cu if r.trang_thai == T.DOI_CHUNG])) if co else None
	if ctkm and not ds:
		km = K._doc_ctkm(ctkm)
		ra["thieu_von"] = 1 if (T.dang_mo(km) or H.dang_mo(km)) and not _von_phan(_mon(km)) else 0
	return ra
