# -*- coding: utf-8 -*-
"""Quầy thu hộ tiền đơn đặt bánh web cho Sales (v801, anh Việt chọn hướng A 13/12/2026).

Vì sao có tệp này
-----------------
Khách tới quầy, nhân viên hướng dẫn đặt bánh trên web (để được ưu đãi đơn đầu
50.000 đ), khách chọn một cách trả online nhưng lại đưa tiền mặt hoặc quẹt máy
thẻ của quầy. Đơn đặt bánh thuộc Sales: đơn đi Pancake, hoá đơn lập ở Sales
Online. Trước bản này:

  - Két quầy THỪA đúng số tiền đó, vì không có tờ hoá đơn quầy nào.
  - Ca Sales Online THIẾU đúng số đó: hoá đơn Sales ghi Tiền mặt mà Sales không
    cầm đồng nào. Cuối ngày các bạn gõ tay lý do lệch "D1 giữ tiền mặt".

Cách làm (hướng A)
------------------
Quầy bấm "Thu tiền đơn web", chọn đơn, chọn Tiền mặt hoặc quẹt thẻ, bấm xác
nhận. Máy ghi khoản thu hộ lên chính bản ghi Vagabond Don Web (năm ô vgb_thq_*),
KHÔNG lập chứng từ kế toán nào. Một khoản tiền, ba chỗ đọc, cùng một nguồn:

  1. Ca của quầy (ca_quay._doanh_thu_he_thong): cộng khoản thu hộ vào đúng
     phương thức, theo giờ thu, để két quầy khớp. Không có tờ hoá đơn quầy nào
     nên doanh thu quầy (báo cáo theo hoá đơn) không đổi.
  2. Hoá đơn Sales đồng bộ từ Pancake (ban_hang qua thanh_toan_web.pt_hoa_don):
     phương thức lấy theo cách quầy đã thu, như Sales vẫn chọn tay hôm nay.
  3. Ca Sales Online: phần hoá đơn đó chuyển sang dòng "Quầy thu hộ", nằm NGOÀI
     két (ca_quay._ngoai_ket), nên Sales hết bị đòi một khoản mình không cầm.

Tiền chỉ vào két đúng MỘT lần, ở ca của quầy đã thu. Đây là bất biến của ca kiểm.

Không ghi sổ mới: hoá đơn Sales vẫn ghi sổ như mọi đơn Pancake khác, chỉ đổi
phương thức theo đúng cách tiền đã vào (trước đây Sales chọn tay đúng phương
thức này). Vì vậy tệp không có đường ghi GL nào, xem bàn giao PR.

Phần THUẦN ở trên dòng "chạm Frappe", kiểm ở khung/kiem_thu/thu_thu_ho_quay_800.py.
"""

import json
import re

from vagabond import gia_pancake
from vagabond import thanh_toan_web_thuan as ttt

DT = "Vagabond Don Web"
# v1010: khoản thu hộ của đơn Pancake không qua trang web, cùng tên ô (thu_ho_pancake).
DT_PC = "Vagabond Thu Ho Don"

# Năm ô trên Don Web, cùng một nguồn cho mọi chỗ đọc.
O_QUAY = "vgb_thq_quay"
O_PT = "vgb_thq_pt"
O_SO = "vgb_thq_so"
O_LUC = "vgb_thq_luc"
O_BOI = "vgb_thq_boi"
O_MA = "vgb_thq_ma"
# Nhật ký thu và huỷ thu (JSON), để biết ai đã gỡ một khoản và vì sao.
O_NK = "vgb_thq_nhat_ky"
O_THU = (O_QUAY, O_PT, O_SO, O_LUC, O_BOI, O_MA)
# Ô phải đọc kèm vgb_tt_trang_thai để tt_thu_gop biết quầy đã thu hộ.
TRUONG_TT = (O_SO,)

# Dòng ngoài két trên ca Sales Online: tiền của hoá đơn Sales mà quầy đã cầm.
PT_NGOAI_KET = "Quầy thu hộ"
TIEN_MAT = "Tiền mặt"
KENH_QUAY = "WEBORDER"

TT_CHUA = "chua_thu"
TT_THIEU = "thieu"
TT_QUAY = "quay_da_thu"
TT_ONLINE = "da_tra_online"
TT_HUY = "da_huy"
# v1010: Sales đã tự ghi tiền mặt hay cà thẻ trên Pancake, quầy chưa nhận là mình cầm.
TT_SALES = "sales_ghi"
# Chữ chip trên màn quầy, mỗi trạng thái một chữ (2b.3: màu luôn kèm chữ).
NHAN_TT = {
	TT_CHUA: "Chưa thu",
	TT_THIEU: "Còn thiếu",
	TT_QUAY: "Quầy đã thu",
	TT_ONLINE: "Đã trả online",
	TT_HUY: "Đã huỷ",
	TT_SALES: "Sales ghi đã trả",
}
KHOANG = ("dat1", "nhan0", "nhan7")
TIEN_TOI_THIEU = 1000


def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def _lay(r, k):
	r = r or {}
	return r.get(k) if hasattr(r, "get") else getattr(r, k, None)


def trang_thai(rec):
	"""Trạng thái thu của một đơn đặt bánh web, nhìn từ quầy. THUẦN."""
	if _lay(rec, "trang_thai") == "Da huy":
		return TT_HUY
	if _so(_lay(rec, O_SO)) > 0.5:
		return TT_QUAY
	tt = _lay(rec, "vgb_tt_trang_thai") or ""
	if tt == ttt.TT_DA_THU:
		return TT_ONLINE
	if tt == ttt.TT_THIEU:
		return TT_THIEU
	return TT_CHUA


def con_phai_thu(rec, snap):
	"""Số khách còn phải trả cho đơn: MỘT phép cho màn quầy, cửa thu, biên nhận và
	cổng thẻ (thanh_toan_web._con). Đã huỷ, đã trả online đủ hay quầy đã thu thì 0.

	Lấy đúng số thu online (ttt.so_tien_online): phí giao chưa rõ thì chỉ phần
	tiền bánh sau ưu đãi, phí giao khách trả khi nhận như cũ. THUẦN."""
	if trang_thai(rec) in (TT_HUY, TT_QUAY, TT_ONLINE):
		return 0.0
	return max(0.0, float(ttt.so_tien_online(rec, snap)) - _so(_lay(rec, "vgb_tt_da_thu")))


def pt_duoc_thu(ds_pt):
	"""Cách quầy được thu hộ: tiền mặt và quẹt thẻ, có ở quầy VÀ ở đơn online (hoá
	đơn Sales phải mang được phương thức đó), tiền vào ngay. Chuyển khoản, OnePay
	khách tự trả trên web nên không có ở đây. THUẦN."""
	ra = []
	for d in ds_pt or []:
		ten = str((d or {}).get("ten") or "").strip()
		if not ten or not d.get("quay") or not d.get("online") or (d.get("tien_ve") or "ngay") != "ngay":
			continue
		if ten == TIEN_MAT or ten.startswith("Thẻ"):
			ra.append(ten)
	return ra


def chuan_ma(ma):
	"""Mã chuẩn chi trên bill quẹt thẻ: bỏ khoảng trắng, in hoa. THUẦN."""
	return re.sub(r"\s+", "", str(ma or "")).upper()


def loi_thu(rec, snap, pt, ds_pt, so_bao, ma="", hd_da_ghi_so=False):
	"""Câu chặn khi quầy bấm thu, rỗng là thu được. Đọc SAU khoá hàng Don Web.

	`so_bao` là số màn quầy đang hiện: khác số máy chủ vừa tính là màn đã cũ
	(khách vừa trả online, Sales vừa đổi đơn), bắt tải lại chứ không thu theo
	số cũ. THUẦN."""
	if (_lay(rec, "vgb_kenh") or "") == KENH_QUAY:
		return "Đơn giao của quầy thu online ở màn Đơn giao của quầy, không thu hộ ở đây."
	return loi_chung(rec, trang_thai(rec), con_phai_thu(rec, snap), pt, ds_pt, so_bao, ma, hd_da_ghi_so)


def loi_chung(rec, tt, con, pt, ds_pt, so_bao, ma="", hd_da_ghi_so=False):
	"""Các chốt chung của đơn web và đơn Pancake lên tay (v1010). THUẦN."""
	if tt == TT_HUY:
		return "Đơn %s đã huỷ, không thu tiền." % _lay(rec, "name")
	if tt == TT_QUAY:
		return "Quầy %s đã thu %s cho đơn này lúc %s. Không thu lần hai." % (
			_lay(rec, O_QUAY) or "", ttt.dinh_tien(_so(_lay(rec, O_SO))), str(_lay(rec, O_LUC) or "")[11:16])
	if tt == TT_ONLINE:
		return "Khách đã trả online đủ cho đơn này. Không thu thêm tại quầy."
	if hd_da_ghi_so:
		return "Hoá đơn của đơn này đã ghi sổ. Báo Sales đổi phương thức trên hoá đơn, quầy không thu hộ."
	duoc = pt_duoc_thu(ds_pt)
	if pt not in duoc:
		return "Chọn một cách thu tại quầy: %s." % ", ".join(duoc or [TIEN_MAT])
	if con < TIEN_TOI_THIEU:
		return "Đơn này không còn số tiền nào phải thu."
	if abs(con - _so(so_bao)) > 0.5:
		return "Số tiền trên màn đã cũ (máy tính còn phải thu %s). Bấm Tải lại rồi thu theo số mới." % ttt.dinh_tien(con)
	mau = next((d.get("mau") for d in ds_pt or [] if (d or {}).get("ten") == pt), "")
	if pt != TIEN_MAT and mau:
		ma = chuan_ma(ma)
		if not ma:
			return "Gõ mã chuẩn chi in trên bill quẹt thẻ, để cuối tháng đối soát được với ngân hàng."
		if not re.match(mau, ma):
			loi = next((d.get("loi") for d in ds_pt or [] if (d or {}).get("ten") == pt), "")
			return loi or "Mã trên bill quẹt thẻ chưa đúng dạng."
	return ""


def gia_tri_thu(quay, pt, so, ma, nguoi, luc, nk_cu=None):
	"""Các ô ghi lên Don Web khi quầy thu. THUẦN."""
	nk = doc_nhat_ky(nk_cu)
	nk.append({"viec": "thu", "quay": quay, "pt": pt, "so": so, "ma": chuan_ma(ma) if pt != TIEN_MAT else "",
		"boi": nguoi, "luc": str(luc)[:19]})
	return {O_QUAY: quay, O_PT: pt, O_SO: so, O_MA: chuan_ma(ma) if pt != TIEN_MAT else "",
		O_BOI: nguoi, O_LUC: luc, O_NK: json.dumps(nk, ensure_ascii=False)}


def gia_tri_huy(rec, ly_do, nguoi, luc):
	"""Các ô khi gỡ một khoản thu hộ bấm nhầm: xoá năm ô, giữ dấu trong nhật ký. THUẦN."""
	nk = doc_nhat_ky(_lay(rec, O_NK))
	nk.append({"viec": "huy", "quay": _lay(rec, O_QUAY), "pt": _lay(rec, O_PT), "so": _so(_lay(rec, O_SO)),
		"ly_do": str(ly_do or "").strip()[:200], "boi": nguoi, "luc": str(luc)[:19]})
	ra = {k: None for k in O_THU}
	ra[O_SO] = 0
	ra[O_NK] = json.dumps(nk, ensure_ascii=False)
	return ra


def doc_nhat_ky(chuoi):
	try:
		v = json.loads(chuoi or "[]")
		return v if isinstance(v, list) else []
	except (TypeError, ValueError):
		return []


def gom_theo_pt(rows):
	"""Khoản thu hộ của một quầy trong ca, gom {phương thức: số}. THUẦN."""
	ra = {}
	for r in rows or []:
		so = _so(_lay(r, O_SO))
		if so <= 0.5:
			continue
		pt = str(_lay(r, O_PT) or "").strip() or "Chưa rõ"
		ra[pt] = ra.get(pt, 0.0) + so
	return ra


def chuyen_khoi_ket(pt, tach, pt_thq, so_thq):
	"""Ca Sales Online: dời phần hoá đơn quầy đã cầm từ dòng phương thức sang dòng
	PT_NGOAI_KET. Chỉ dời tối đa số hoá đơn ghi ở đúng phương thức quầy đã thu:
	Sales đổi tay sang phương thức khác thì để nguyên cho lộ ra. Trả số đã dời.
	`pt` là bảng của cả ca (sửa tại chỗ), `tach` là phần của một tờ. THUẦN."""
	so = min(_so((tach or {}).get(pt_thq)), _so(so_thq))
	if so <= 0.5:
		return 0.0
	pt[pt_thq] = _so(pt.get(pt_thq)) - so
	pt[PT_NGOAI_KET] = _so(pt.get(PT_NGOAI_KET)) + so
	return so


def dieu_chinh_tien_mat_ngay(rows, thu_ho_hd, dong_quay):
	"""Phiếu nộp quỹ đường NGÀY (nop_quy.doanh_thu_diem) đọc tiền mặt theo hoá đơn.
	Cùng luật với ca: hoá đơn Sales mà quầy đã thu hộ bằng tiền mặt thì bớt phần
	đó (Sales không cầm), khoản quầy thu hộ tiền mặt thì thêm vào ngày thu của
	quầy. `thu_ho_hd` là cua_hoa_don, `dong_quay` là [{ngay, pt, so}]. THUẦN."""
	ra = []
	for r in rows or []:
		r = dict(r)
		q = (thu_ho_hd or {}).get(r.get("name"))
		if q and q[0] == TIEN_MAT and (r.get("vgb_pt_thanh_toan") or "").strip() == TIEN_MAT:
			con = _so(r.get("grand_total")) - min(_so(r.get("grand_total")), _so(q[1]))
			if con <= 0.5:
				continue
			r["grand_total"] = con
		ra.append(r)
	for d in dong_quay or []:
		if (d.get("pt") or "") == TIEN_MAT and _so(d.get("so")) > 0.5:
			ra.append({"name": "", "posting_date": str(d.get("ngay") or "")[:10], "grand_total": _so(d.get("so")),
				"vgb_pt_thanh_toan": TIEN_MAT, "vgb_tam_tinh": 0, "vgb_huy": 0})
	return ra


def pt_hoa_don(rec):
	"""(phương thức, mã tham chiếu) cho hoá đơn Sales đồng bộ của đơn quầy đã thu
	hộ; None khi quầy chưa thu (đi đường online như cũ). Đơn vừa trả online một
	phần vừa thu hộ, hay phí giao trả khi nhận, thì để Sales chọn như đơn nhiều
	cách trả: trả ("", ""). THUẦN."""
	if trang_thai(rec) != TT_QUAY:
		return None
	if _so(_lay(rec, "vgb_tt_da_thu")) > 0.5 or _lay(rec, "phi_sau"):
		return "", ""
	return str(_lay(rec, O_PT) or ""), str(_lay(rec, O_MA) or "")


def tt_thu_gop(rec):
	"""Trạng thái thu kiểu thanh_toan_web_thuan (Da thu, Thieu...) có tính khoản quầy
	thu hộ: quầy đã thu phần còn lại thì đơn đã trả đủ. MỘT phép cho mọi chỗ ngoài
	màn quầy đọc "đơn web đã trả chưa" (Chat tư vấn, Quản lý đơn hàng đặt trước,
	tin xác nhận đơn). Bản ghi phải có ô O_SO (thêm TRUONG_TT vào câu đọc). THUẦN."""
	if trang_thai(rec) == TT_QUAY:
		return ttt.TT_DA_THU
	return str(_lay(rec, "vgb_tt_trang_thai") or "")


def khoi_bien_nhan(k, rec):
	"""Biên nhận khách: quầy đã thu đủ thì hiện ĐÃ THANH TOÁN, ẩn nút trả online. THUẦN."""
	if trang_thai(rec) != TT_QUAY or (k or {}).get("trang_thai") == "huy":
		return k
	k = dict(k or {})
	da = _so(_lay(rec, O_SO)) + _so(_lay(rec, "vgb_tt_da_thu"))
	k.update({"trang_thai": "da_thu", "con": 0, "con_chu": ttt.dinh_tien(0), "da_thu_chu": ttt.dinh_tien(da),
		"cach_thu": ("Tiền mặt tại cửa hàng" if _lay(rec, O_PT) == TIEN_MAT else "Quẹt thẻ tại cửa hàng")})
	for x in ("ck", "the", "the_tat"):
		k.pop(x, None)
	return k


def the_don(r, snap, anh=None):
	"""Một dòng màn Thu tiền đơn web. THUẦN (anh: {mã món: ảnh})."""
	tt = trang_thai(r)
	tien = ttt.tien_ban_ghi(r, snap)
	nn = (snap or {}).get("nguoi_nhan") or {}
	return {
		"ma": _lay(r, "name"), "pc": _lay(r, "pancake_display_id") or "", "tt": tt, "tt_chu": NHAN_TT[tt],
		"luc": str(_lay(r, "creation") or "")[:16], "nhan": str(_lay(r, "ngay_nhan") or "")[:16],
		"ten": _lay(r, "ho_ten") or "", "sdt": _lay(r, "dien_thoai") or "",
		"nguoi_nhan": nn.get("ho_ten") or "",
		"tu_lay": 1 if _lay(r, "tu_lay") else 0,
		"noi": ((snap or {}).get("diem_lay_ten") or "") if _lay(r, "tu_lay") else ((snap or {}).get("dia_chi") or ""),
		"mon": [{"ten": m.get("ten") or m.get("ma"), "sl": int(m.get("sl") or 0), "anh": (anh or {}).get(m.get("ma")) or ""}
			for m in (snap or {}).get("mon") or [] if int(m.get("sl") or 0) > 0],
		"tong": tien["tong"] if tien["tong"] is not None else tien["online"], "phi_sau": 1 if tien["phi_sau"] else 0,
		"giam": tien["giam"], "da_online": int(_so(_lay(r, "vgb_tt_da_thu"))),
		"cach_chon": ttt.nhan_pt(_lay(r, "thanh_toan")),
		"con": int(round(con_phai_thu(r, snap))),
		"quay": _lay(r, O_QUAY) or "", "pt": _lay(r, O_PT) or "", "so": int(_so(_lay(r, O_SO))),
		"thu_luc": str(_lay(r, O_LUC) or "")[:16], "ma_the": _lay(r, O_MA) or "",
	}


# ------------------------------------------------------------ chạm Frappe

import frappe  # noqa: E402

TRUONG_MOI = {
	DT: [
		{"fieldname": "vgb_sec_thq", "label": "Quầy thu hộ cho Sales", "fieldtype": "Section Break",
			"insert_after": "vgb_zxn_loi", "collapsible": 1},
		{"fieldname": O_QUAY, "label": "Quầy đã thu", "fieldtype": "Data", "insert_after": "vgb_sec_thq",
			"read_only": 1, "no_copy": 1, "in_standard_filter": 1,
			"description": "Khách đặt trên web nhưng trả tại quầy: mã quầy đã cầm tiền. Tiền vào két quầy, hoá đơn vẫn của Sales."},
		{"fieldname": O_PT, "label": "Cách quầy thu", "fieldtype": "Link", "options": "Mode of Payment",
			"insert_after": O_QUAY, "read_only": 1, "no_copy": 1},
		{"fieldname": O_SO, "label": "Số quầy thu hộ", "fieldtype": "Currency", "insert_after": O_PT,
			"read_only": 1, "no_copy": 1},
		{"fieldname": "vgb_cb_thq", "fieldtype": "Column Break", "insert_after": O_SO},
		{"fieldname": O_LUC, "label": "Quầy thu lúc", "fieldtype": "Datetime", "insert_after": "vgb_cb_thq",
			"read_only": 1, "no_copy": 1},
		{"fieldname": O_BOI, "label": "Người thu ở quầy", "fieldtype": "Data", "insert_after": O_LUC,
			"read_only": 1, "no_copy": 1},
		{"fieldname": O_MA, "label": "Mã chuẩn chi bill thẻ", "fieldtype": "Data", "insert_after": O_BOI,
			"read_only": 1, "no_copy": 1},
		{"fieldname": O_NK, "label": "Nhật ký thu hộ", "fieldtype": "Small Text", "insert_after": O_MA,
			"read_only": 1, "no_copy": 1, "hidden": 1},
	],
}

F_DOC = ["name", "creation", "trang_thai", "thanh_toan", "tien_banh", "trang_thai_phi", "snapshot", "ngay_nhan",
	"tu_lay", "ho_ten", "dien_thoai", "pancake_id", "pancake_display_id", "sales_invoice", "vgb_kenh",
	"vgb_tt_trang_thai", "vgb_tt_da_thu", "vgb_tt_cach"] + list(O_THU) + [O_NK]


def _snap(r):
	try:
		return json.loads(_lay(r, "snapshot") or "{}")
	except (TypeError, ValueError):
		return {}


def _kiem_quyen():
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()


def _ds_pt():
	from vagabond import pt_thanh_toan

	return pt_thanh_toan.ds(chi_dung=True)


def _cac_diem():
	from vagabond import bien_tap_menu

	return [{"ma": x["ma"], "ten": x.get("ten_ngan") or x["ten"]} for x in bien_tap_menu._diem_co_quay()]


def _ca_mo(quay):
	from vagabond import ca_quay

	return ca_quay._ca_dang_mo(quay)


def _khoang_loc(khoang):
	"""Bộ lọc thời gian theo chip khoảng ngày trên màn."""
	from frappe.utils import add_days, getdate, now_datetime, nowdate

	if khoang == "nhan0":
		return {"ngay_nhan": ["between", ["%s 00:00:00" % nowdate(), "%s 23:59:59" % nowdate()]]}
	if khoang == "nhan7":
		return {"ngay_nhan": ["between", ["%s 00:00:00" % nowdate(), "%s 23:59:59" % getdate(add_days(nowdate(), 7))]]}
	return {"creation": [">=", add_days(now_datetime(), -1)]}


def _tim_ma(tim):
	"""Chữ tìm là mã đơn web (DW-2612-09565), số đơn Pancake (99976) hay mã sổ đơn ERP
	(VGB2612E0001, v1024): tìm cả ngoài khoảng ngày đang chọn. Không phải mã thì rỗng."""
	t = str(tim or "").strip().upper()
	ten = ttt.ten_dw(re.sub(r"[^A-Z0-9]", "", t)) if t.startswith("DW") else ""
	if ten:
		return {"name": ten}
	if _ma_pancake(t):
		return {"pancake_display_id": t}
	return None


def _ma_pancake(tim):
	"""Chữ tìm là số đơn Pancake hay mã sổ đơn ERP thì trả mã đó."""
	from vagabond import cua_don

	t = str(tim or "").strip().upper()
	return t if re.fullmatch(r"[0-9]{5,7}", t) or cua_don.la_ma(t) else ""


def con_them(x, con_that):
	"""Phần khách còn nợ mà số `con` trên màn chưa gồm: đơn tăng tiền sau khi quầy thu, sau khi khách trả online.
	`con_that` là số Vận đơn tính ngay lúc này, None là chưa biết. THUẦN."""
	if con_that is None:
		return None
	return 0 if x.get("tt") == TT_HUY else int(round(max(0.0, _so(con_that) - _so(x.get("con")))))


def khong_thu(x, da_ghi_so, con_that=None):
	"""Đơn mà số trên Pancake, đơn web còn ghi nợ nhưng quầy không được thu: hoá đơn đã ghi sổ (cửa thu sẽ chặn,
	mà lúc đó khách đã trả tiền rồi), hoặc theo hoá đơn khách không còn nợ. Sửa dòng `x` tại chỗ. THUẦN."""
	if x.get("tt") not in (TT_CHUA, TT_THIEU, TT_SALES):
		return x
	if da_ghi_so:
		chu, cau = "Đã ghi sổ", "Hoá đơn của đơn này đã ghi sổ. Không thu ở đây."
	elif x["tt"] != TT_SALES and con_that is not None and _so(con_that) < TIEN_TOI_THIEU:
		chu, cau = "Đã trả", "Theo hoá đơn, khách đã trả bằng cách khác. Không thu thêm; khách nói chưa trả thì hỏi Sales."
	else:
		return x
	x.update({"tt": TT_ONLINE, "tt_chu": chu, "con": 0, "khong_thu": cau})
	return x


def trao_banh(d, hom_nay):
	"""Phần trao bánh của một vận đơn cho thẻ Thu tại quầy (v1298, anh Việt 31/12/2026): đơn nào có nút Khách đã lấy
	là theo đúng luật của màn Đơn hàng (so_don_thuan.nhom_viec), không tự suy ở đây. None là đơn không trao tại quầy.
	`toi` là đã tới ngày nhận, để đơn của ngày sau không có nút tô đậm. THUẦN."""
	from vagabond import so_don_thuan as t

	hen = t.hen_tu_lay(d)
	nhom = t.nhom_viec({"tt": t.tt_van_don(d.get("trang_thai")), "vdo": t.khoi_van_don(d), "tu_lay": hen, "nguon": "web"})
	if nhom == "xong" and (hen or d.get("diem_pickup")):
		return {"vd": d.get("name"), "da": 1, "luc": str(d.get("giao_luc") or "")[:16]}
	if nhom == "lay" or (nhom == "gan" and hen):
		return {"vd": d.get("name"), "da": 0, "toi": 1 if str(d.get("ngay_giao") or "")[:10] <= str(hom_nay) else 0}
	return None


def gop_trao_banh(ds):
	"""Kết quả chung của mọi vận đơn còn hiệu lực trong một đơn. Còn cái nào chờ khách lấy thì nút dành cho cái đó,
	`con` là số cái còn chờ khi nhiều hơn một. Chỉ ghi khách đã lấy khi mọi cái đều đã lấy. THUẦN."""
	cho = [k for k in ds if k and not k["da"]]
	if cho:
		return dict(cho[0], con=len(cho)) if len(cho) > 1 else cho[0]
	return ds[0] if ds and all(ds) else None


def _gan_trao_banh(the, ma_vd):
	"""Gắn ô `lay` cho các dòng của màn. ma_vd: {mã dòng: mã đơn trên vận đơn}. Một lượt đọc cho cả danh sách."""
	from frappe.utils import nowdate

	from vagabond import van_don
	from vagabond.so_don_thuan import O_VAN_DON

	cac = sorted({m for m in ma_vd.values() if m})
	if not cac:
		return
	loc = van_don.loc_don_khach({"pancake_id": ["in", cac], "trang_thai": ["!=", "Huỷ"]})
	theo = {}
	for d in frappe.get_all("Van Don", filters=loc, fields=sorted(set(O_VAN_DON) | {"name", "pancake_id", "ngay_giao", "giao_luc"}),
			order_by="modified desc", limit_page_length=0):
		theo.setdefault(str(d.pancake_id).upper(), []).append(trao_banh(d, nowdate()))
	for x in the:
		k = gop_trao_banh(theo.get(ma_vd.get(x["ma"]) or "") or [])
		if k:
			x["lay"] = k


def _anh_mon(cac_ma):
	try:
		from vagabond import goi_mon_ban

		return goi_mon_ban._anh_mon(sorted(cac_ma))
	except Exception:
		return {}


@frappe.whitelist()
def danh_sach(diem=None, khoang="dat1", tim=""):
	"""Màn Thu tiền đơn web: đơn đặt bánh web (không phải đơn giao của quầy)
	theo khoảng ngày, mỗi đơn một trạng thái thu. Không giới hạn số dòng (sổ
	mẫu lỗi loại 2): một ngày chỉ vài chục đơn."""
	_kiem_quyen()
	khoang = khoang if khoang in KHOANG else "dat1"
	cac = _cac_diem()
	ma_diem = {x["ma"] for x in cac}
	diem = str(diem or "").strip().upper()
	if diem not in ma_diem:
		diem = cac[0]["ma"] if cac else ""
	loc = _tim_ma(tim) or _khoang_loc(khoang)
	ds = frappe.get_all(DT, filters=loc, fields=F_DOC, order_by="creation desc", limit_page_length=0)
	ds = [r for r in ds if (r.get("vgb_kenh") or "") != KENH_QUAY]
	snaps = [(r, _snap(r)) for r in ds]
	anh = _anh_mon({m.get("ma") for _, sn in snaps for m in sn.get("mon") or [] if m.get("ma")})
	the = [the_don(r, sn, anh) for r, sn in snaps]
	# v1010: đơn Sales lên tay trên Pancake. Tìm đúng một mã đơn web thì thôi hỏi Pancake.
	ma_pc = _ma_pancake(tim)
	pc, pc_loi = [], ""
	if ma_pc or not _tim_ma(tim):
		from vagabond import thu_ho_pancake

		pc, pc_loi = ([], "") if (ma_pc and the) else thu_ho_pancake.dong_man(khoang, ma_pc)
	the = sorted(the + pc, key=lambda x: x["luc"], reverse=True)
	da_ghi = _don_da_ghi_so({**{x["ma"]: {"pancake_id": x["pc"]} for x in pc}, **{r["name"]: r for r in ds}})
	if ma_pc:
		# Tìm đúng một đơn (vận đơn khách tự lấy, ô tìm mã): đọc lại số còn nợ theo đơn lúc này.
		from vagabond import van_don

		for x in the:
			that = van_don.con_phai_thu_luc_nay(x["pc"] or ma_pc)
			khong_thu(x, x["ma"] in da_ghi, that)
			x["con_them"] = con_them(x, that)
	else:
		for x in the:
			khong_thu(x, x["ma"] in da_ghi)
	_gan_trao_banh(the, {**{x["ma"]: str(x["pc"] or "").upper() for x in pc},
		**{r["name"]: str(r.get("pancake_id") or r.get("pancake_display_id") or "").strip().upper() for r in ds}})
	return {"ds": the, "pc_loi": pc_loi, "diem": diem, "cac_diem": cac, "khoang": khoang, "ca_mo": 1 if (diem and _ca_mo(diem)) else 0,
		"pt": [{"ten": d["ten"], "can_ma": 1 if (d["ten"] != TIEN_MAT and d.get("mau")) else 0,
			"nhan": d.get("nhan") or "", "vd": d.get("vd") or "", "lg": d.get("lg") or ""}
			for d in _ds_pt() if d["ten"] in pt_duoc_thu(_ds_pt())]}


@frappe.whitelist()
def thu(ma, quay, pt, so, ma_the=""):
	"""Quầy thu hộ tiền một đơn đặt bánh web. Khoá hàng Don Web, đọc lại SAU khoá,
	rồi mới xét (sổ mẫu lỗi loại 1 và 4: hai máy cùng bấm, bấm hai lần)."""
	from frappe.utils import now_datetime

	_kiem_quyen()
	quay = str(quay or "").strip().upper()
	if quay not in {x["ma"] for x in _cac_diem()}:
		frappe.throw("Chọn đúng điểm bán có quầy đang thu tiền.")
	if not _ca_mo(quay):
		frappe.throw("Quầy %s chưa mở ca. Mở ca ở màn Tính tiền rồi mới thu tại quầy, để tiền vào đúng ca." % quay)
	from vagabond import thu_ho_pancake as thp

	ten = str(ma or "").strip()
	pid = thp.ma_tu(ten)
	if pid:
		web = thp.don_web_cua(pid)
		if not web:
			return thp.thu(pid, quay, str(pt or "").strip(), so, ma_the)
		ten = web
	if not ten or not frappe.db.exists(DT, ten):
		frappe.throw("Không tìm thấy đơn %s." % ten)
	r = frappe.db.get_value(DT, ten, F_DOC, as_dict=True, for_update=True)
	ds_pt = _ds_pt()
	da_ghi = _hd_da_ghi_so(r)
	loi = loi_thu(r, _snap(r), str(pt or "").strip(), ds_pt, so, ma_the, da_ghi)
	if loi:
		frappe.throw(loi)
	con = con_phai_thu(r, _snap(r))
	luc = now_datetime()
	frappe.db.set_value(DT, ten, gia_tri_thu(quay, str(pt).strip(), con, ma_the, frappe.session.user, luc, r.get(O_NK)),
		update_modified=False)
	_bao_sales(ten, r, quay, pt, con)
	frappe.db.commit()
	return {"ok": 1, "ma": ten, "so": con, "pt": pt, "quay": quay}


def _hd_da_ghi_so(r):
	"""Hoá đơn của đơn này đã ghi sổ chưa."""
	return bool(_don_da_ghi_so({"": r}))


def _don_da_ghi_so(cac_don):
	"""Trong các đơn này (mã: đơn), đơn nào có hoá đơn đã ghi sổ. Danh sách và cửa thu cùng hỏi ở đây. Don Web chỉ
	nhận số hoá đơn qua hook ghi sổ nên xét cả hai mã Pancake lẫn số hoá đơn. Một lượt đọc cho cả danh sách."""
	def lay(r, *cot):
		return {str(r.get(c) or "").strip() for c in cot} - {""}
	ma = {k: lay(r, "pancake_id", "pancake_display_id") for k, r in cac_don.items()}
	hd = {k: lay(r, "sales_invoice") for k, r in cac_don.items()}

	def doc(cot, gia_tri, **them):
		return set(frappe.get_all("Sales Invoice", filters={cot: ["in", sorted(gia_tri)], "docstatus": 1, **them},
			pluck=cot, limit_page_length=0)) if gia_tri else set()
	co_ma = doc("custom_pancake_id", set().union(*ma.values()), is_return=0)
	co_hd = doc("name", set().union(*hd.values()))
	return {k for k in cac_don if ma[k] & co_ma or hd[k] & co_hd}


def _bao_sales(ten, r, quay, pt, so, dt=DT):
	"""Báo nhóm Sales: đơn của mình đã được quầy thu hộ. Ghi tin trước commit."""
	try:
		from vagabond import bao_du_tien
		from vagabond.kenh_zalo import bao

		bao("thong_bao", "don_web", "Đơn %s: quầy %s đã thu hộ %s" % (r.get("pancake_display_id") or ten, quay, ttt.dinh_tien(so)), [
			"Khách trả %s tại quầy %s." % ("tiền mặt" if pt == TIEN_MAT else "quẹt thẻ (%s)" % pt, quay),
			"Hoá đơn Sales của đơn này sẽ mang phương thức %s; tiền nằm ở két quầy, không ở Sales." % pt,
			"Không cần ghi tay lý do lệch ca Sales cho đơn này.",
		], khoa="don-web-thu-ho:%s" % ten, link=frappe.utils.get_url(bao_du_tien.link_don_web(r.get("pancake_display_id"), "", ten)), ma_tin="bh_don_web_da_tra")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "thu_ho_quay: báo Sales %s" % ten)


VAI_HUY = {"System Manager", "Accounts Manager", "Sales Manager"}


@frappe.whitelist()
def huy(ma, ly_do=""):
	"""Gỡ một khoản thu hộ bấm nhầm. Chỉ quản lý cửa hàng, Sales Manager, kế toán;
	chỉ khi ca của quầy đã thu vẫn còn mở (ca chốt rồi thì biên bản đã cố định)
	và hoá đơn Sales chưa ghi sổ."""
	from frappe.utils import get_datetime, now_datetime

	from vagabond.vai_cua_hang import VAI_QLCH

	_kiem_quyen()
	if not (VAI_HUY | {VAI_QLCH}) & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý cửa hàng, quản lý Sales hoặc kế toán được gỡ khoản thu hộ.")
	if len(str(ly_do or "").strip()) < 4:
		frappe.throw("Gõ lý do gỡ khoản thu (ví dụ: bấm nhầm đơn, khách đổi sang chuyển khoản).")
	from vagabond import thu_ho_pancake as thp

	ten = str(ma or "").strip()
	pid = thp.ma_tu(ten)
	dt, ten = (DT_PC, pid) if pid else (DT, ten)
	if not ten or not frappe.db.exists(dt, ten):
		frappe.throw("Không tìm thấy khoản thu của đơn %s." % ten)
	r = frappe.db.get_value(dt, ten, thp.F_DOC if pid else F_DOC, as_dict=True, for_update=True)
	if (_so(r.get(O_SO)) <= 0.5) if pid else (trang_thai(r) != TT_QUAY):
		frappe.throw("Đơn này chưa có khoản quầy thu hộ nào để gỡ.")
	ca = _ca_mo(r.get(O_QUAY))
	mo_luc = frappe.db.get_value("Vagabond Ca Quay", ca, "mo_luc") if ca else None
	if not ca or get_datetime(r.get(O_LUC)) < get_datetime(mo_luc):
		frappe.throw("Ca của quầy %s lúc thu khoản này đã chốt. Báo kế toán xử lý, không gỡ ở đây." % (r.get(O_QUAY) or ""))
	if _hd_da_ghi_so(r):
		frappe.throw("Hoá đơn của đơn này đã ghi sổ. Báo kế toán xử lý, không gỡ ở đây.")
	frappe.db.set_value(dt, ten, gia_tri_huy(r, ly_do, frappe.session.user, now_datetime()), update_modified=False)
	frappe.db.commit()
	return {"ok": 1, "ma": ten}


def _doc_thu(loc, cot):
	"""Khoản thu hộ ở cả hai bảng (đơn web, đơn Pancake lên tay). MỘT chỗ cho ca quầy và phiếu nộp quỹ."""
	return [r for dt in (DT, DT_PC) for r in frappe.get_all(dt, filters=loc, fields=cot, limit_page_length=0)]


def da_thu_theo_don(cac_ma):
	"""{mã đơn Pancake: khoản quầy đã thu hộ} cho đơn web lẫn đơn lên tay. MỘT phép cho Vận đơn (tiền nhân
	viên giao hàng phải thu), Chat tư vấn, Quản lý đơn đặt trước.

	Mỗi khoản là {so, moc, tay_truoc, web, pt, luc}. `moc` là tổng khách đã trả tính tới lúc quầy thu: đơn tăng tiền
	sau đó thì có khoản thu KHÔNG còn nghĩa là đã trả đủ."""
	ma = sorted({str(x).strip().upper() for x in cac_ma or [] if str(x or "").strip()})
	if not ma:
		return {}
	ra = {}
	for dt, cot, o_so, them in ((DT, ("pancake_id", "pancake_display_id"), "vgb_tt_da_thu, vgb_tt_da_thu as tay_truoc", " and trang_thai != 'Da huy'"),
			(DT_PC, ("pancake_id",), "tong, tay_truoc", "")):
		for r in frappe.db.sql("select %s, %s, vgb_thq_so, vgb_thq_pt, vgb_thq_luc from `tab%s` where vgb_thq_so > 0%s and (%s)" % (
				", ".join(cot), o_so, dt, them, " or ".join("%s in %%(ma)s" % c for c in cot)),
				{"ma": tuple(ma)}, as_dict=True):
			web = dt == DT
			so = _so(r.get(O_SO))
			moc = so + _so(r.get("vgb_tt_da_thu")) if web else max(so, _so(r.get("tong")))
			k = {"so": so, "moc": moc, "tay_truoc": _so(r.get("tay_truoc")), "web": web,
				"pt": str(r.get(O_PT) or ""), "luc": str(r.get(O_LUC) or "")}
			for c in cot:
				if r.get(c):
					ra[str(r.get(c)).upper()] = k
	return ra


def ghi_tay(o):
	"""Tiền mặt và cà thẻ Sales ghi trên đơn mà không có giao dịch nào chứng minh. THUẦN.

	Giao dịch thành công trong lịch sử giải thích các kênh khác trước (cọc chuyển khoản), còn dư mới tính là
	chứng từ của ô tiền mặt, cà thẻ. Có lịch sử không có nghĩa là mọi ô đều đã có chứng từ."""
	co = sum(g["tien"] for g in gia_pancake.lich_su_thanh_toan(o))
	tay = max(0.0, _so(o.get("cash"))) + max(0.0, _so(o.get("charged_by_card")))
	return max(0.0, tay - max(0.0, co - gia_pancake.tra_kenh_khac(o)))


def con_sau_quay(o, thu):
	"""Khách còn phải trả theo đơn Pancake hiện tại sau khi trừ khoản quầy đã thu. THUẦN.

	Sales có thể ghi lại chính khoản đó vào ô tiền mặt hay cà thẻ của đơn, nên phần ghi tay THÊM so với lúc
	quầy thu chỉ tính một lần; khoản cọc ghi tay có từ trước (`tay_truoc`) là tiền khác. Đơn web: `tay_truoc` là
	số trả online, đã thấy đủ ở kênh khác thì không nằm lẫn trong ô tiền mặt; và khoản online không chắc có mặt
	trong `prepaid`, nên khách đã trả ít nhất bằng `moc`."""
	so, da_tra = _so(thu.get("so")), gia_pancake.da_tra(o)
	truoc = _so(thu.get("tay_truoc"))
	if thu.get("web") and gia_pancake.tra_kenh_khac(o) >= truoc:
		truoc = 0.0
	tay_them = max(0.0, ghi_tay(o) - truoc)
	da_tra += so - min(so, tay_them, da_tra)
	if thu.get("web"):
		da_tra = max(da_tra, _so(thu.get("moc")))
	return max(0.0, gia_pancake.tong_khach_tra(o) - da_tra)


def cua_quay(quay, tu_luc, den_luc, theo_ngay=False):
	"""Khoản thu hộ quầy đã cầm trong khoảng ca, {phương thức: số}. Cùng mốc với
	ca_quay._doanh_thu_he_thong: điểm có quầy theo giờ thu."""
	from frappe.utils import getdate

	quay = str(quay or "").strip().upper()
	if not quay:
		return {}
	loc = {O_QUAY: quay, O_SO: [">", 0]}
	if theo_ngay:
		loc[O_LUC] = ["between", ["%s 00:00:00" % getdate(tu_luc), "%s 23:59:59" % getdate(den_luc)]]
	else:
		loc[O_LUC] = ["between", [str(tu_luc), str(den_luc)]]
	return gom_theo_pt(_doc_thu(loc, [O_PT, O_SO]))


def dong_quay_theo_ngay(quay, tu_ngay, den_ngay):
	"""[{ngay, pt, so}] khoản quầy thu hộ theo ngày thu, cho phiếu nộp quỹ đường NGÀY."""
	quay = str(quay or "").strip().upper()
	if not quay:
		return []
	ds = _doc_thu({O_QUAY: quay, O_SO: [">", 0],
		O_LUC: ["between", ["%s 00:00:00" % tu_ngay, "%s 23:59:59" % den_ngay]]}, [O_PT, O_SO, O_LUC])
	return [{"ngay": str(d.get(O_LUC) or "")[:10], "pt": d.get(O_PT), "so": _so(d.get(O_SO))} for d in ds]


def cua_hoa_don(rows):
	"""{tên hoá đơn: (phương thức quầy thu, số)} cho các hoá đơn Sales (có mã Pancake)
	mà quầy đã thu hộ. Một câu đọc cho cả danh sách."""
	theo = {}
	for r in rows or []:
		for k in ("custom_pancake_id", "custom_pancake_display_id"):
			v = str(r.get(k) or "").strip()
			if v:
				theo.setdefault(v, r.get("name"))
	if not theo:
		return {}
	ma = sorted(theo)
	ds = frappe.get_all(DT, filters={O_SO: [">", 0], "trang_thai": ["!=", "Da huy"]},
		or_filters={"pancake_id": ["in", ma], "pancake_display_id": ["in", ma]},
		fields=["pancake_id", "pancake_display_id", O_PT, O_SO], limit_page_length=0)
	ds += frappe.get_all(DT_PC, filters={O_SO: [">", 0], "pancake_id": ["in", ma]},
		fields=["pancake_id", O_PT, O_SO], limit_page_length=0)
	ra = {}
	for d in ds:
		si = theo.get(str(d.get("pancake_display_id") or "")) or theo.get(str(d.get("pancake_id") or ""))
		if si and si not in ra:
			ra[si] = (d.get(O_PT) or "", _so(d.get(O_SO)))
	return ra
