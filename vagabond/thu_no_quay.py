# -*- coding: utf-8 -*-
"""Cà thẻ tại quầy (POS) cho bill còn nợ (#761, v806).

Vì sao có tệp này
-----------------
Khách công nợ (hoặc khách trả một phần, phần còn lại ghi nợ) quay lại cửa
hàng trả nốt bằng thẻ. Trước bản này quầy không có đường nào ghi khoản đó:
màn bill quầy chỉ báo "Đã ghi sổ", màn Công nợ chỉ có chuyển khoản và OnePay.
Thu ngân cà thẻ xong thì tiền vào máy thẻ mà sổ cái vẫn ghi khách nợ.

Cách làm
--------
Quầy mở bill còn nợ, bấm "Cà thẻ tại quầy (POS)". Màn bày tờ bill, tổng, đã
thu, còn nợ và số sẽ thu. Thu ngân cà thẻ trên máy thẻ rời (app KHÔNG điều
khiển máy), chỉ khi máy in bill THÀNH CÔNG mới tích "Máy thẻ đã báo thành
công" và gõ mã chuẩn chi in trên bill, rồi bấm xác nhận.

Máy chủ khoá hàng hoá đơn, đọc lại số còn nợ SAU khoá, kiểm quyền, ca, khách,
pháp nhân, chứng từ, rồi đi ĐÚNG lõi thu tiền đang có: `thu_tien.ghi_thu_tien`
lập một Payment Entry (Receive) đã ghi sổ, Nợ tài khoản khai cho hình thức thẻ
đó (Mode of Payment Account, ví dụ "Phải thu đối tác - Shinhan"), Có phải thu
khách, trỏ đúng hoá đơn, ngày thu là hôm nay. Không đụng tờ hoá đơn, không lập
lại đơn, doanh thu, xuất kho hay hoá đơn điện tử, không cộng tiền mặt.

Chống thu trùng
---------------
Khoá chống trùng của lõi (`thu_tien.khoa_chong_trung`) nằm trong ô
reference_no của phiếu thu và mang mã chuẩn chi:

    THU:<hoá đơn>:POS:<quầy>:<mã chuẩn chi>|<hình thức thẻ>

  - Bấm hai lần, mạng chập chờn, tải lại trang: cùng khoá, lõi không lập thêm,
    cửa này trả lại đúng phiếu đã có (`da_co`).
  - Mất phản hồi sau khi bấm: màn giữ lần thu đang chờ, mở lại thì hỏi
    `kiem_lan_thu` trước, KHÔNG bao giờ bảo cà lại.
  - Cùng một mã chuẩn chi đã ghi cho HOÁ ĐƠN KHÁC thì chặn.
  - Hai máy cùng thu một tờ: khoá hàng Sales Invoice, máy sau đọc số còn nợ
    mới và bị chặn vì số trên màn đã cũ.

Tiền vào ca và đối soát
-----------------------
  - Ca quầy (`ca_quay._doanh_thu_he_thong`) cộng phiếu thu POS của quầy theo
    GIỜ TẠO phiếu, vào đúng dòng hình thức thẻ (`cua_quay`). Không có tờ hoá
    đơn quầy mới nên doanh thu không đổi.
  - Đối soát báo cáo thẻ (`doi_soat_vendor._ung_vien_hd`) thấy khoản thu này
    là một ứng viên theo mã chuẩn chi (`ung_vien_doi_soat`). Đối soát chỉ nối
    dòng, không lập chứng từ, nên không ghi thu lần hai.

Phần THUẦN ở trên dòng "chạm Frappe", kiểm ở khung/kiem_thu/thu_thu_no_quay_806.py.
Ca bench ở khung/kiem_that/thu_thu_no_quay_806.py.
"""

import re

# Tiền tố nguồn trong khoá chống trùng của lõi thu tiền.
NGUON = "POS"
TIEN_TOI_THIEU = 1000
# Hai số tiền lệch dưới mức này là bằng nhau (làm tròn của ERPNext).
LECH = 0.5
# Mã chuẩn chi trùng trên hoá đơn khác chỉ dò trong ngần này ngày.
NGAY_DO_TRUNG = 120


def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def chuan_ma(ma):
	"""Mã chuẩn chi trên bill cà thẻ: bỏ khoảng trắng, in hoa. THUẦN."""
	return re.sub(r"\s+", "", str(ma or "")).upper()


def chuan_quay(quay):
	return re.sub(r"[^A-Z0-9_-]", "", str(quay or "").strip().upper())


def pt_the_quay(ds_pt):
	"""Hình thức cà thẻ dùng được tại quầy: tên bắt đầu "Thẻ - ", bật ở quầy,
	tiền vào ngay. OnePay (link online), chuyển khoản, tiền mặt không có ở đây.
	THUẦN."""
	ra = []
	for d in ds_pt or []:
		d = d or {}
		ten = str(d.get("ten") or "").strip()
		if not ten.startswith("Thẻ - ") or not d.get("quay"):
			continue
		if d.get("dung") is not None and not d.get("dung"):
			continue
		if (d.get("tien_ve") or "ngay") != "ngay":
			continue
		ra.append(ten)
	return ra


def nguon_cua(quay, ma):
	"""Phần nguồn trong khoá chống trùng. THUẦN."""
	return "%s:%s:%s" % (NGUON, chuan_quay(quay), chuan_ma(ma))


def khoa(si, quay, pt, ma):
	"""Đúng khoá lõi thu tiền ghi vào reference_no cho lần thu này. THUẦN.

	Phải trùng từng ký tự với khoá `thu_tien.ghi_thu_tien` tự tính, không thì
	`kiem_lan_thu` không bao giờ thấy phiếu đã lập."""
	from vagabond.thu_tien import khoa_chong_trung

	return khoa_chong_trung(si, "%s|%s" % (nguon_cua(quay, ma), str(pt or "").strip()))


_MAU_KHOA = re.compile(r"^THU:(?P<si>.+?):" + NGUON + r":(?P<quay>[A-Z0-9_-]+):(?P<ma>[A-Z0-9]+)\|(?P<pt>.+)$")


def doc_khoa(ref):
	"""Tách khoá của phiếu thu POS ra (hoá đơn, quầy, mã, hình thức); không phải
	phiếu thu POS thì None. THUẦN."""
	m = _MAU_KHOA.match(str(ref or ""))
	if not m:
		return None
	return {"si": m.group("si"), "quay": m.group("quay"), "ma": m.group("ma"), "pt": m.group("pt")}


def mau_like_quay(quay):
	"""Mẫu LIKE đọc mọi phiếu thu POS của một quầy. THUẦN."""
	return "THU:%%:%s:%s:%%" % (NGUON, chuan_quay(quay))


def mau_like_ma(pt, ma):
	"""Mẫu LIKE đọc mọi phiếu thu POS mang mã chuẩn chi này của hình thức này. THUẦN."""
	return "THU:%%:%s:%%:%s|%s" % (NGUON, chuan_ma(ma), str(pt or "").strip())


def loi_thu(hd, tom, pt, ds_the, so, con_bao, ma, mau, loi_mau, may_ok, cong_ty_quay=None, phieu_doi=None,
		ma_tren_hd_khac=None):
	"""Câu chặn khi quầy bấm thu; rỗng là thu được. Đọc SAU khoá hoá đơn. THUẦN.

	`hd` là các ô hoá đơn, `tom` là `thu_tien.tom_tat_thu` (một nguồn cho số còn
	nợ). `con_bao` là số còn nợ màn đang hiện: khác số máy chủ vừa tính là màn
	đã cũ (một giao dịch khác vừa thu tờ này), bắt tải lại."""
	hd = hd or {}
	ten = hd.get("name") or ""
	if not ten:
		return "Không tìm thấy hoá đơn."
	if int(hd.get("docstatus") or 0) != 1:
		return "Hoá đơn %s chưa ghi sổ. Chỉ thu nợ cho hoá đơn đã ghi sổ; bill nháp thì chốt ở màn Tính tiền." % ten
	if int(hd.get("is_return") or 0):
		return "Đây là hoá đơn trả hàng, không thu tiền."
	if int(hd.get("vgb_huy") or 0):
		return "Hoá đơn %s đã huỷ, không thu tiền." % ten
	if not (hd.get("customer") or "").strip():
		return "Hoá đơn %s chưa có khách hàng, không biết ghi trả nợ cho ai. Báo kế toán." % ten
	if cong_ty_quay and hd.get("company") and hd.get("company") != cong_ty_quay:
		return "Hoá đơn %s thuộc pháp nhân khác với máy thẻ của quầy. Báo kế toán thu qua màn Công nợ." % ten
	if phieu_doi:
		return ("Hoá đơn %s đang nằm trong phiếu đòi nợ %s chưa thu xong (khách có thể đang chuyển khoản theo phiếu). "
			"Báo Sales hoặc kế toán gỡ hoá đơn khỏi phiếu trước, rồi mới cà thẻ." % (ten, phieu_doi))
	if pt not in (ds_the or []):
		if not ds_the:
			return "Chưa có hình thức cà thẻ nào bật ở quầy. Nhờ quản lý bật ở Cài đặt, Phương thức thanh toán."
		return "Chọn đúng máy thẻ: %s." % ", ".join(ds_the)
	con = _so((tom or {}).get("con_no"))
	if con < TIEN_TOI_THIEU:
		return "Hoá đơn %s không còn nợ. Không cà thẻ." % ten
	if abs(con - _so(con_bao)) > LECH:
		return "Số còn nợ trên màn đã cũ (máy tính còn nợ %s đ). Bấm Tải lại rồi thu theo số mới, CHƯA cà thẻ." % _vnd(con)
	so = _so(so)
	if so < TIEN_TOI_THIEU:
		return "Số tiền thu phải từ %s đ." % _vnd(TIEN_TOI_THIEU)
	if so > con + LECH:
		return "Số thu %s đ lớn hơn số còn nợ %s đ. Chỉ cà đúng hoặc ít hơn số còn nợ." % (_vnd(so), _vnd(con))
	if not may_ok:
		return "Chỉ xác nhận khi máy thẻ đã in bill GIAO DỊCH THÀNH CÔNG. Máy báo lỗi, huỷ hay chưa rõ thì không ghi."
	m = chuan_ma(ma)
	if not m:
		return "Gõ mã chuẩn chi in trên bill cà thẻ, để đối soát được với ngân hàng."
	if mau and not re.match(mau, m):
		return loi_mau or "Mã trên bill cà thẻ chưa đúng dạng."
	if ma_tren_hd_khac:
		return ("Mã chuẩn chi %s của %s đã ghi cho hoá đơn %s. Kiểm lại bill cà thẻ; nếu đúng là hai giao dịch "
			"khác nhau thì báo kế toán." % (m, pt, ma_tren_hd_khac))
	return ""


def _vnd(so):
	return "{:,.0f}".format(_so(so)).replace(",", ".")


def gom_theo_pt(rows):
	"""Cộng phiếu thu POS theo hình thức (mode_of_payment, paid_amount). THUẦN."""
	ra = {}
	for r in rows or []:
		pt = str((r or {}).get("mode_of_payment") or "").strip() or "Chưa rõ"
		ra[pt] = ra.get(pt, 0.0) + _so((r or {}).get("paid_amount"))
	return ra


def ung_vien_tu_phieu(rows, da_co=(), tien_to=""):
	"""Ứng viên đối soát thẻ từ phiếu thu POS: mỗi hoá đơn một ứng viên (đối soát
	nối một đối một theo hoá đơn), ngày là NGÀY THU, tiền là số cà thẻ, mã là
	mã chuẩn chi. Hoá đơn đã là ứng viên (bill trả thẻ lúc bán) thì bỏ qua.
	THUẦN."""
	da = set(da_co or ())
	ra = []
	for r in sorted(rows or [], key=lambda x: (str(x.get("ngay") or ""), str(x.get("name") or ""))):
		k = doc_khoa(r.get("reference_no"))
		if not k or k["si"] in da:
			continue
		da.add(k["si"])
		ra.append(dict(name=k["si"], ngay=str(r.get("ngay") or ""), tien=int(round(_so(r.get("paid_amount")))),
			ma=[k["ma"]], tien_to=tien_to, quay=k["quay"]))
	return ra


# ============================================================ chạm Frappe

import frappe  # noqa: E402
from frappe.utils import add_days, flt, nowdate  # noqa: E402

SI = "Sales Invoice"
PE = "Payment Entry"
F_HD = ["name", "docstatus", "is_return", "company", "customer", "customer_name", "grand_total",
	"outstanding_amount", "vgb_pt_thanh_toan", "posting_date"]


def _kiem_quyen():
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()


def _ds_pt():
	from vagabond import pt_thanh_toan

	return pt_thanh_toan.ds(chi_dung=True)


def _cac_quay():
	from vagabond import bien_tap_menu

	return {x["ma"] for x in bien_tap_menu._diem_co_quay()}


def _ca_mo(quay):
	from vagabond import ca_quay

	return ca_quay._ca_dang_mo(quay)


def _cong_ty():
	from vagabond.ban_hang import _cong_ty as ct

	return ct()


def _hd(si, khoa_hang=False):
	cot = list(F_HD)
	if frappe.get_meta(SI).has_field("vgb_huy"):
		cot.append("vgb_huy")
	if khoa_hang:
		# Sổ mẫu lỗi loại 1: khoá hàng hoá đơn TRƯỚC khi đọc số còn nợ.
		frappe.db.sql("select name from `tabSales Invoice` where name=%s for update", (si,))
	return frappe.db.get_value(SI, si, cot, as_dict=True)


def _phieu_doi_mo(si):
	"""Phiếu đòi nợ chưa thu xong đang giữ hoá đơn này (cùng điều kiện cong_no._hd_da_gom)."""
	if not frappe.db.table_exists("Vagabond Cong No Dong"):
		return ""
	r = frappe.db.sql("""select p.name, p.ma_phieu from `tabVagabond Cong No Dong` d
		inner join `tabVagabond Cong No` p on p.name = d.parent
		where d.hoa_don = %s and p.trang_thai in ('Cho thu', 'Thu thieu') limit 1""", (si,), as_dict=True)
	return (r[0].get("ma_phieu") or r[0].get("name")) if r else ""


def _phieu_theo_khoa(k):
	return frappe.db.get_value(PE, {"reference_no": k, "docstatus": ["<", 2]},
		["name", "docstatus", "paid_amount", "mode_of_payment", "posting_date", "creation"], as_dict=True)


def _ma_tren_hd_khac(si, pt, ma):
	"""Hoá đơn KHÁC đã có phiếu thu POS mang cùng mã chuẩn chi, cùng máy thẻ."""
	if not chuan_ma(ma):
		return ""
	for r in frappe.get_all(PE, filters={"reference_no": ["like", mau_like_ma(pt, ma)], "docstatus": ["<", 2],
			"posting_date": [">=", add_days(nowdate(), -NGAY_DO_TRUNG)]}, fields=["reference_no"], limit_page_length=0):
		k = doc_khoa(r.reference_no)
		if k and k["si"] != si and k["ma"] == chuan_ma(ma) and k["pt"] == pt:
			return k["si"]
	return ""


def _thong_tin_pt(ds_pt, pt):
	return next((d for d in ds_pt or [] if (d or {}).get("ten") == pt), {}) or {}


def _da_thu_pos(si):
	"""Các lần đã cà thẻ tại quầy cho tờ này (để màn bày lại, không cà trùng)."""
	ra = []
	for r in frappe.get_all(PE, filters={"reference_no": ["like", "THU:%s:%s:%%" % (si, NGUON)], "docstatus": 1},
			fields=["name", "reference_no", "paid_amount", "mode_of_payment", "creation"], order_by="creation asc",
			limit_page_length=0):
		k = doc_khoa(r.reference_no)
		if k and k["si"] == si:
			ra.append({"pe": r.name, "pt": r.mode_of_payment, "so": flt(r.paid_amount), "ma": k["ma"], "quay": k["quay"],
				"luc": str(r.creation or "")[:16]})
	return ra


@frappe.whitelist()
def xem_truoc(si=None, quay=None):
	"""Màn quầy: tờ bill, tổng, đã thu, còn nợ, các máy thẻ dùng được, và mọi
	điều đang chặn (để nút chỉ hiện khi thu được). CHỈ ĐỌC."""
	from vagabond import thu_tien

	_kiem_quyen()
	si = str(si or "").strip()
	hd = _hd(si) if si and frappe.db.exists(SI, si) else None
	if not hd:
		frappe.throw("Không tìm thấy hoá đơn %s." % si)
	tom = thu_tien.tom_tat_thu(si) or {}
	ds_pt = _ds_pt()
	the = pt_the_quay(ds_pt)
	quay = chuan_quay(quay)
	chan = ""
	if quay and quay not in _cac_quay():
		chan = "Điểm %s không có quầy thu tiền." % quay
	elif quay and not _ca_mo(quay):
		chan = "Quầy %s chưa mở ca. Mở ca ở màn Tính tiền rồi mới cà thẻ thu nợ, để tiền vào đúng ca." % quay
	thieu_tk = [p for p in the if not thu_tien.tk_tien_thu(hd.company, p)[0]]
	return {
		"si": si, "ten_khach": hd.customer_name or hd.customer or "", "ngay": str(hd.posting_date or ""),
		"tong": flt(tom.get("tong_don")), "da_thu": flt(tom.get("da_thu")), "con_no": flt(tom.get("con_no")),
		"trang_thai": tom.get("trang_thai") or "", "quay": quay, "chan": chan,
		"phieu_doi": _phieu_doi_mo(si),
		"pt": [{"ten": p, "nhan": _thong_tin_pt(ds_pt, p).get("nhan") or "Mã chuẩn chi trên bill cà thẻ",
			"vd": _thong_tin_pt(ds_pt, p).get("vd") or "", "lg": _thong_tin_pt(ds_pt, p).get("lg") or "",
			"chua_khai_tk": 1 if p in thieu_tk else 0} for p in the],
		"da_thu_pos": _da_thu_pos(si),
		"duoc_thu": 1 if (hd.docstatus == 1 and flt(tom.get("con_no")) >= TIEN_TOI_THIEU and not chan) else 0,
	}


@frappe.whitelist()
def kiem_lan_thu(si=None, quay=None, pt=None, ma=None):
	"""Mất phản hồi sau khi bấm: lần thu này đã có phiếu chưa. CHỈ ĐỌC.
	Trả {"co": 1, "pe": ...} nếu đã ghi; {"co": 0} nếu chưa (khi đó bấm xác nhận
	lại với CÙNG mã chuẩn chi, không cà thẻ lần nữa)."""
	_kiem_quyen()
	si = str(si or "").strip()
	if not si or not frappe.has_permission(SI, "read", doc=si):
		frappe.throw("Không có quyền xem hoá đơn này.")
	p = _phieu_theo_khoa(khoa(si, quay, str(pt or "").strip(), ma))
	if not p:
		return {"co": 0}
	return {"co": 1, "pe": p.name, "so": flt(p.paid_amount), "pt": p.mode_of_payment, "da_ghi_so": 1 if p.docstatus == 1 else 0}


@frappe.whitelist()
def thu(si=None, quay=None, pt=None, so=None, con_bao=None, ma=None, may_ok=None):
	"""Ghi khoản cà thẻ tại quầy cho bill còn nợ. Gọi lại cùng mã thì trả lại
	phiếu đã có, không lập thêm."""
	from vagabond import thu_tien

	_kiem_quyen()
	si = str(si or "").strip()
	quay = chuan_quay(quay)
	pt = str(pt or "").strip()
	ma = chuan_ma(ma)
	if quay not in _cac_quay():
		frappe.throw("Chọn đúng điểm bán có quầy đang thu tiền.")
	if not _ca_mo(quay):
		frappe.throw("Quầy %s chưa mở ca. Mở ca ở màn Tính tiền rồi mới cà thẻ thu nợ, để tiền vào đúng ca." % quay)
	if not si or not frappe.db.exists(SI, si):
		frappe.throw("Không tìm thấy hoá đơn %s." % si)
	hd = _hd(si, khoa_hang=True)
	k = khoa(si, quay, pt, ma)
	cu = _phieu_theo_khoa(k) if ma else None
	if cu:
		# Bấm lại sau khi mất phản hồi: đã ghi rồi, trả lại đúng phiếu đó.
		return {"ok": 1, "da_co": 1, "pe": cu.name, "so": flt(cu.paid_amount), "pt": cu.mode_of_payment}
	ds_pt = _ds_pt()
	tt_pt = _thong_tin_pt(ds_pt, pt)
	tom = thu_tien.tom_tat_thu(si) or {}
	loi = loi_thu(hd, tom, pt, pt_the_quay(ds_pt), so, con_bao, ma, tt_pt.get("mau"), tt_pt.get("loi"),
		str(may_ok or "").strip() in ("1", "true", "True"), _cong_ty(), _phieu_doi_mo(si), _ma_tren_hd_khac(si, pt, ma))
	if loi:
		frappe.throw(loi)
	tk = thu_tien.tk_tien_thu(hd.company, pt)[0]
	if not tk:
		frappe.throw(thu_tien.loi_chua_khai_tk(pt))
	so = flt(so)
	ra = thu_tien.ghi_thu_tien(si, [{"pt": pt, "so_tien": so}], nguon=nguon_cua(quay, ma),
		ghi_chu="Cà thẻ tại quầy %s, mã chuẩn chi %s." % (quay, ma))
	if not ra:
		# Lõi bỏ qua vì khoá đã có (một lượt khác vừa ghi xong): đọc lại.
		cu = _phieu_theo_khoa(k)
		if cu:
			return {"ok": 1, "da_co": 1, "pe": cu.name, "so": flt(cu.paid_amount), "pt": cu.mode_of_payment}
		frappe.throw("Chưa ghi được khoản thu. Bấm Kiểm tra lại, KHÔNG cà thẻ lần nữa.")
	pe = ra[0]
	_ghi_vet(si, "Cà thẻ tại quầy %s: %s %s đ, mã chuẩn chi %s, phiếu thu %s" % (quay, pt, _vnd(so), ma, pe))
	frappe.db.commit()
	return {"ok": 1, "da_co": 0, "pe": pe, "so": so, "pt": pt,
		"con_no": flt((thu_tien.tom_tat_thu(si) or {}).get("con_no"))}


def _ghi_vet(si, viec):
	try:
		from vagabond.ban_hang import _ghi_vet as gv

		gv(si, viec, "cà thẻ tại quầy")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "thu_no_quay: ghi vet")


def cua_quay(quay, tu_luc, den_luc, theo_ngay=False):
	"""Tiền cà thẻ thu nợ tại quầy trong ca, theo hình thức. Đọc theo GIỜ TẠO
	phiếu thu (ca có thể vắt qua nửa đêm), hoặc theo ngày thu khi theo_ngay."""
	f = {"payment_type": "Receive", "docstatus": 1, "reference_no": ["like", mau_like_quay(quay)]}
	if theo_ngay:
		from frappe.utils import get_datetime

		f["posting_date"] = ["between", [str(get_datetime(tu_luc).date()), str(get_datetime(den_luc).date())]]
	else:
		f["creation"] = ["between", [str(tu_luc), str(den_luc)]]
	rows = frappe.get_all(PE, filters=f, fields=["reference_no", "mode_of_payment", "paid_amount"], limit_page_length=0)
	q = chuan_quay(quay)
	return gom_theo_pt([r for r in rows if (doc_khoa(r.reference_no) or {}).get("quay") == q])


def ung_vien_doi_soat(ds_pt, tu, den, cong_ty, da_co=(), tien_to=""):
	"""Ứng viên đối soát thẻ (doi_soat_vendor._ung_vien_hd) từ phiếu thu POS của
	các hình thức này, theo ngày thu. Đọc đủ, không giới hạn số dòng."""
	if not ds_pt:
		return []
	rows = frappe.get_all(PE, filters={"payment_type": "Receive", "docstatus": 1, "company": cong_ty,
		"mode_of_payment": ["in", list(ds_pt)], "posting_date": ["between", [str(tu), str(den)]],
		"reference_no": ["like", "THU:%%:%s:%%" % NGUON]},
		fields=["name", "reference_no", "paid_amount", "posting_date"], limit_page_length=0)
	rows = [dict(r, ngay=r.get("posting_date")) for r in rows if (doc_khoa(r.reference_no) or {}).get("pt") in ds_pt]
	return ung_vien_tu_phieu(rows, da_co, tien_to)
