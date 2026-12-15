# -*- coding: utf-8 -*-
"""Cà thẻ tại quầy (POS) cho bill còn nợ (#761, v808).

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

Một lượt cà mỗi tờ, chống thu trùng
-----------------------------------
  - Bấm "Bắt đầu cà": máy chủ khoá hàng hoá đơn, kiểm mọi điều biết trước
    (quyền, ca, khách, pháp nhân, phiếu đòi nợ, máy thẻ, số còn nợ mới nhất),
    rồi GIỮ một lượt cà trên chính tờ hoá đơn (ô vgb_tnq_cho) và commit ngay.
    Màn chỉ hiện "Cà X trên máy" SAU khi giữ được lượt. Tờ đã có lượt đang xử
    lý thì quầy khác (máy khác, tải lại trang) chỉ thấy lượt đó để ghi tiếp
    hoặc bỏ, không có hướng dẫn cà thêm. Không giữ khoá cơ sở dữ liệu trong
    lúc thu ngân thao tác máy thẻ.
  - Lượt chỉ hết khi đã ghi phiếu thu (`thu`) hoặc thu ngân xác nhận máy báo
    không thành công, đã huỷ (`bo_cho`, ghi vết). Không tự hết giờ.
  - Khoá chống trùng của lõi (`thu_tien.khoa_chong_trung`) nằm trong ô
    reference_no của phiếu thu và mang mã chuẩn chi:

        THU:<hoá đơn>:POS:<quầy>:<mã chuẩn chi>|<hình thức thẻ>

    Bấm hai lần, mạng chập chờn: cùng mã thì trả lại đúng phiếu đã có.
  - Cùng một mã chuẩn chi đã ghi cho HOÁ ĐƠN KHÁC thì chặn.

Tiền vào ca và đối soát
-----------------------
  - Ca quầy (`ca_quay._doanh_thu_he_thong`) cộng phiếu thu POS của quầy theo
    GIỜ TẠO phiếu, vào đúng dòng hình thức thẻ (`cua_quay`). Không có tờ hoá
    đơn quầy mới nên doanh thu không đổi.
  - Đối soát báo cáo thẻ (`doi_soat_vendor._ung_vien_hd`) thấy khoản thu này
    là một ứng viên theo mã chuẩn chi (`ung_vien_doi_soat`), mỗi lần cà một
    ứng viên, khoá theo phiếu thu. Đối soát chỉ nối dòng, không lập chứng từ,
    nên không ghi thu lần hai.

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


def loi_hd(hd, tom, cong_ty_quay=None):
	"""Câu chặn ở mức TỜ HOÁ ĐƠN (chưa cần máy thẻ, số thu); rỗng là tờ thu
	được. Màn xem trước dùng đúng phép này để không bao giờ bảo cà thẻ cho một
	tờ mà lúc ghi mới bị chặn (Codex #768). THUẦN."""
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
	# v816 (anh Việt 14/12): hoá đơn đang nằm trong phiếu đòi nợ vẫn cà thẻ được;
	# cà xong máy trừ số đã cà vào phiếu (tru_vao_phieu) để phiếu không đòi lại.
	if _so((tom or {}).get("con_no")) < TIEN_TOI_THIEU:
		return "Hoá đơn %s không còn nợ. Không cà thẻ." % ten
	return ""


def loi_phieu_con(so, phieu):
	"""Tờ trong phiếu đòi nợ: không cà quá số PHIẾU còn phải thu (đã trừ tiền
	SePay mang mã phiếu đã về mà chưa khớp, cùng phép con_phai_thu_phieu),
	để khách đã chuyển một phần theo phiếu không trả dư (Codex #780). THUẦN.
	`phieu` là {"ma", "con"} hoặc None (tờ ngoài phiếu, hay đọc phiếu hỏng)."""
	if not phieu or phieu.get("con") is None:
		return ""
	con = _so(phieu.get("con"))
	if con < TIEN_TOI_THIEU:
		if _so(phieu.get("giu")) >= TIEN_TOI_THIEU:
			return ("Bill khác của phiếu đòi nợ %s đang giữ lượt cà đủ số phiếu còn phải thu. "
				"Không cà thêm; xử lý xong lượt kia trước." % phieu.get("ma"))
		return ("Phiếu đòi nợ %s đã nhận đủ tiền (khách chuyển theo phiếu, chờ kế toán khớp). "
			"Không cà thẻ; báo kế toán." % phieu.get("ma"))
	if _so(so) > con + LECH:
		giu = _so(phieu.get("giu"))
		vi_sao = ("bill khác của phiếu đang giữ lượt cà %s đ" % _vnd(giu)) if giu >= TIEN_TOI_THIEU \
			else "khách đã chuyển một phần theo phiếu"
		return ("Phiếu đòi nợ %s chỉ còn được cà %s đ (%s). "
			"Chỉ cà đúng hoặc ít hơn số này." % (phieu.get("ma"), _vnd(con), vi_sao))
	return ""


def loi_bat_dau(hd, tom, pt, ds_the, so, con_bao, cong_ty_quay=None, phieu=None):
	"""Câu chặn khi quầy bấm "Bắt đầu cà": mọi điều biết được TRƯỚC khi khách
	bị trừ tiền. Rỗng là được giữ lượt cà. Đọc SAU khoá hoá đơn. THUẦN."""
	loi = loi_hd(hd, tom, cong_ty_quay)
	if loi:
		return loi
	if pt not in (ds_the or []):
		if not ds_the:
			return "Chưa có hình thức cà thẻ nào bật ở quầy. Nhờ quản lý bật ở Cài đặt, Phương thức thanh toán."
		return "Chọn đúng máy thẻ: %s." % ", ".join(ds_the)
	con = _so((tom or {}).get("con_no"))
	if abs(con - _so(con_bao)) > LECH:
		return "Số còn nợ trên màn đã cũ (máy tính còn nợ %s đ). Bấm Tải lại rồi thu theo số mới, CHƯA cà thẻ." % _vnd(con)
	so = _so(so)
	if so < TIEN_TOI_THIEU:
		return "Số tiền thu phải từ %s đ." % _vnd(TIEN_TOI_THIEU)
	if so > con + LECH:
		return "Số thu %s đ lớn hơn số còn nợ %s đ. Chỉ cà đúng hoặc ít hơn số còn nợ." % (_vnd(so), _vnd(con))
	return loi_phieu_con(so, phieu)


def loi_thu(hd, tom, pt, ds_the, so, con_bao, ma, mau, loi_mau, may_ok, cong_ty_quay=None, ma_tren_hd_khac=None):
	"""Câu chặn khi ghi lần cà đã giữ; rỗng là ghi được. Đọc SAU khoá hoá đơn.
	THUẦN. `con_bao` là số còn nợ lúc giữ lượt: khác số máy chủ vừa tính là
	tờ vừa được thu ở đường khác (chuyển khoản, Công nợ) trong lúc cà."""
	# Không chặn theo số phiếu còn phải thu ở đây: lúc ghi thì máy đã trừ tiền
	# khách, phải ghi phiếu thu; phần vượt phiếu do _tru_vao_phieu báo kế toán.
	loi = loi_bat_dau(hd, tom, pt, ds_the, so, con_bao, cong_ty_quay)
	if loi:
		return loi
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


# ------------------------------------------------------------ lượt cà đang xử lý
# Mỗi hoá đơn chỉ có MỘT lượt cà thẻ đang xử lý, máy chủ giữ trên chính tờ hoá
# đơn (ô O_CHO). Màn chỉ hiện "Cà X trên máy" SAU khi máy chủ đã giữ lượt
# (bat_dau), nên hai quầy mở cùng tờ thì chỉ một quầy được bảo cà. Lượt chỉ hết
# khi đã ghi phiếu thu (thu) hoặc thu ngân xác nhận máy báo không thành công,
# đã huỷ (bo_cho). Không tự hết giờ: chưa rõ kết quả thì vẫn giữ.

O_CHO = "vgb_tnq_cho"
LY_DO_BO = {
	"khong_thanh_cong": "Máy thẻ báo KHÔNG thành công",
	"da_huy": "Đã huỷ giao dịch trên máy thẻ",
}
TRUONG_MOI = {
	"Sales Invoice": [
		dict(fieldname=O_CHO, label="Lượt cà thẻ tại quầy đang xử lý", fieldtype="Small Text", insert_after="remarks",
			read_only=1, hidden=1, no_copy=1, allow_on_submit=1, print_hide=1,
			description="Máy ghi. Lượt cà thẻ tại quầy đang xử lý của tờ này (quầy, máy thẻ, số, người, giờ). "
				"Hết khi đã ghi phiếu thu hoặc thu ngân xác nhận máy báo không thành công."),
	],
}


def doc_cho(s):
	"""Đọc ô lượt đang xử lý ra dict; rỗng, hỏng thì None. THUẦN."""
	import json

	if not s:
		return None
	try:
		x = json.loads(s) if isinstance(s, str) else dict(s)
	except (TypeError, ValueError):
		return None
	if not isinstance(x, dict) or not x.get("phien"):
		return None
	return x


def lap_cho(phien, quay, pt, so, con, nguoi, luc, xong=None):
	"""Nội dung ô lượt đang xử lý, kèm các lượt đã ghi xong trước đó. THUẦN."""
	import json

	x = {"phien": str(phien), "quay": chuan_quay(quay), "pt": str(pt or "").strip(), "so": _so(so),
		"con": _so(con), "nguoi": str(nguoi or ""), "luc": str(luc or "")[:19]}
	if xong:
		x["xong"] = list(xong)[-SO_LUOT_XONG:]
	return json.dumps(x, ensure_ascii=False, sort_keys=True)


SO_LUOT_XONG = 10


def xong_cua(s):
	"""Các lượt đã ghi xong của tờ (phiên nào lập phiếu thu nào), cũ trước. THUẦN.

	Đây là bằng chứng duy nhất nối một phiếu thu với ĐÚNG lượt đã ghi nó: mã chuẩn
	chi không đủ, vì thu ngân có thể gõ nhầm mã của lần cà trước (Codex #768)."""
	import json

	if not s:
		return []
	try:
		x = json.loads(s) if isinstance(s, str) else dict(s)
	except (TypeError, ValueError):
		return []
	ds = x.get("xong") if isinstance(x, dict) else None
	return [d for d in ds or [] if isinstance(d, dict) and d.get("phien") and d.get("pe")]


def phieu_cua_luot(s, phien):
	"""Phiếu thu mà lượt `phien` đã ghi; chưa ghi thì chuỗi rỗng. THUẦN."""
	return next((d["pe"] for d in reversed(xong_cua(s)) if str(d["phien"]) == str(phien or "")), "") if phien else ""


def ghi_xong(s, phien, pe):
	"""Ô lượt sau khi lượt `phien` ghi xong phiếu `pe`: hết lượt đang giữ, nhớ
	thêm một lượt đã xong. THUẦN."""
	import json

	ds = [d for d in xong_cua(s) if str(d["phien"]) != str(phien)] + [{"phien": str(phien), "pe": str(pe)}]
	return json.dumps({"xong": ds[-SO_LUOT_XONG:]}, ensure_ascii=False, sort_keys=True)


def bo_luot(s):
	"""Ô lượt sau khi bỏ lượt đang giữ: chỉ còn các lượt đã xong (không có thì rỗng). THUẦN."""
	import json

	ds = xong_cua(s)
	return json.dumps({"xong": ds}, ensure_ascii=False, sort_keys=True) if ds else None


def loi_dung_cho(cho, phien):
	"""Lượt màn gửi có còn là lượt đang giữ không. THUẦN."""
	if not cho:
		return ("Tờ này không có lượt cà thẻ nào đang chờ ghi (đã ghi xong hoặc đã bỏ). Tải lại bill để xem; "
			"KHÔNG cà thẻ lại.")
	if str(phien or "") != str(cho.get("phien") or ""):
		return ("Lượt cà thẻ trên màn này đã cũ. Tờ đang có lượt khác (%s đ, quầy %s). Tải lại bill; KHÔNG cà thẻ lại."
			% (_vnd(cho.get("so")), cho.get("quay") or ""))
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


def ung_vien_tu_phieu(rows, tien_to=""):
	"""Ứng viên đối soát thẻ từ phiếu thu POS: MỖI LẦN CÀ một ứng viên (Codex
	#768: hai lần cà cùng tờ là hai giao dịch trên báo cáo thẻ). `name` vẫn là
	hoá đơn (dòng đối soát trỏ về hoá đơn), `pe` là phiếu thu của lần cà đó và
	là khoá một đối một của đối soát (doi_soat_khop.khoa_ung_vien). Ngày là
	NGÀY THU, tiền là số cà, mã là mã chuẩn chi. THUẦN."""
	ra = []
	for r in sorted(rows or [], key=lambda x: (str(x.get("ngay") or ""), str(x.get("name") or ""))):
		k = doc_khoa(r.get("reference_no"))
		if not k or not r.get("name"):
			continue
		ra.append(dict(name=k["si"], pe=r.get("name"), ngay=str(r.get("ngay") or ""),
			tien=int(round(_so(r.get("paid_amount")))), ma=[k["ma"]], tien_to=tien_to, quay=k["quay"]))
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


def _hd(si, khoa_hang=False, khoa_phieu=None):
	cot = list(F_HD)
	if frappe.get_meta(SI).has_field("vgb_huy"):
		cot.append("vgb_huy")
	if khoa_hang:
		# Sổ mẫu lỗi loại 1: khoá hàng hoá đơn TRƯỚC khi đọc số còn nợ và lượt.
		# REPEATABLE READ: phép đọc thường thấy ảnh chụp lấy từ phép đọc ĐẦU TIÊN của
		# giao dịch, kể cả khi ảnh đó có trước lúc người kia commit (Codex #768).
		# Kết thúc giao dịch chỉ-đọc trước khi chờ khoá, để mọi phép đọc thường sau
		# khoá (số còn nợ, phiếu thu đã có) mở ảnh chụp MỚI, sau lượt của người kia.
		# Mọi cửa gọi tới đây chưa ghi gì trước dòng này.
		frappe.db.commit()
		if khoa_phieu:
			# Phiếu đòi nợ khoá TRƯỚC hoá đơn, cùng thứ tự cong_no (khớp tay, OnePay).
			frappe.db.sql("select name from `tabVagabond Cong No` where name=%s for update", (khoa_phieu,))
		frappe.db.sql("select name from `tabSales Invoice` where name=%s for update", (si,))
	return frappe.db.get_value(SI, si, cot, as_dict=True)


def _phieu_doi_mo(si):
	"""Phiếu đòi nợ chưa thu xong đang giữ hoá đơn này (cùng điều kiện
	cong_no._hd_da_gom): {"name", "ma_phieu"} hoặc None."""
	if not frappe.db.table_exists("Vagabond Cong No Dong"):
		return None
	r = frappe.db.sql("""select p.name, p.ma_phieu from `tabVagabond Cong No Dong` d
		inner join `tabVagabond Cong No` p on p.name = d.parent
		where d.hoa_don = %s and p.trang_thai in ('Cho thu', 'Thu thieu') order by p.creation limit 1""", (si,), as_dict=True)
	return r[0] if r else None


def tinh_tru_phieu(tong, da_thu, so):
	"""Phiếu đòi nợ sau khi quầy cà thẻ `so` cho một hoá đơn trong phiếu: số đã
	thu mới (không vượt tổng phiếu), trạng thái, số thật sự trừ. THUẦN.
	Cùng luật với cong_no.ghi_nhan_the (khách trả thẻ OnePay theo phiếu)."""
	tong, da = _so(tong), _so(da_thu)
	moi = min(tong, da + max(0.0, _so(so)))
	return {"da_thu": moi, "tru": moi - da, "trang_thai": "Da thu du" if moi >= tong - 1 else "Thu thieu",
		"con": max(0.0, tong - moi)}


def _tru_vao_phieu(ten_phieu, si, pe, so, quay, ma):
	"""Cà thẻ tại quầy cho hoá đơn đang nằm trong phiếu đòi nợ: trừ số đã cà vào
	phiếu (Đã thu, trạng thái), ghi vết trên phiếu, báo nhóm Công nợ. Gọi SAU khi
	đã khoá phiếu (khoá trước hoá đơn, cùng thứ tự cong_no) và đã ghi phiếu thu.
	Trả câu báo cho màn."""
	doc = frappe.get_doc("Vagabond Cong No", ten_phieu)
	if doc.trang_thai not in ("Cho thu", "Thu thieu"):
		return ""
	t = tinh_tru_phieu(doc.tong_tien, doc.da_thu, so)
	truoc = doc.trang_thai
	doc.da_thu, doc.trang_thai = t["da_thu"], t["trang_thai"]
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	ma_phieu = doc.ma_phieu or doc.name
	# Số còn phải thu báo ra là ĐÚNG phép màn phiếu (đã trừ tiền SePay theo mã
	# phiếu chưa khớp), không tự tính tong - da_thu (Codex #780).
	con = _con_phieu(doc.name)
	con = t["con"] if con is None else con
	cau = "Quầy %s cà thẻ %s đ cho hoá đơn %s (mã chuẩn chi %s, phiếu thu %s). Phiếu còn phải thu %s đ." % (
		quay, _vnd(so), si, ma, pe, _vnd(con))
	if t["tru"] < _so(so) - 1:
		cau += " Phiếu chỉ còn %s đ nên chỉ trừ chừng đó; kế toán xem lại phiếu." % _vnd(t["tru"])
	doc.add_comment("Comment", cau)
	try:
		from vagabond.kenh_zalo import bao

		bao("thong_bao", "cong_no", "Quầy cà thẻ cho hoá đơn trong phiếu %s" % ma_phieu, [
			"Khách: %s" % (doc.ten_khach or doc.khach), cau], khoa="tnq:%s" % pe, ma_tin="kt_tnq_phieu")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "thu_no_quay: báo tin trừ phiếu")
	if t["trang_thai"] == "Da thu du" and truoc != "Da thu du":
		# Thư báo nhận tiền chỉ xếp SAU commit (thu_tien.xep_gui_thu), cùng cách bo_sao_ke_thu.
		from vagabond import thu_tien

		cac_hd = [d.hoa_don for d in doc.dong if d.hoa_don]
		frappe.db.after_commit.add(lambda: thu_tien.xep_gui_thu(cac_hd))
	return "Đã trừ vào phiếu đòi nợ %s, phiếu còn phải thu %s đ." % (ma_phieu, _vnd(con))


def _phieu_theo_khoa(k):
	return frappe.db.get_value(PE, {"reference_no": k, "docstatus": ["<", 2]},
		["name", "docstatus", "paid_amount", "mode_of_payment", "posting_date", "creation"], as_dict=True)


def _phieu_theo_ma(si, ma):
	"""Phiếu thu POS của tờ này mang mã chuẩn chi này (mọi quầy, mọi máy)."""
	if not chuan_ma(ma):
		return None
	for r in frappe.get_all(PE, filters={"reference_no": ["like", "THU:%s:%s:%%" % (si, NGUON)], "docstatus": ["<", 2]},
			fields=["name", "docstatus", "reference_no", "paid_amount", "mode_of_payment"], limit_page_length=0):
		k = doc_khoa(r.reference_no)
		if k and k["si"] == si and k["ma"] == chuan_ma(ma):
			return r
	return None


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


def _co_o_cho():
	return frappe.get_meta(SI).has_field(O_CHO)


def _doc_o(si, khoa=False):
	"""Nội dung thô của ô lượt. `khoa`: đọc hiện hành có khoá (for update), dùng
	SAU khoá hàng ở mọi cửa sắp ghi, không đọc ảnh chụp cũ."""
	if not _co_o_cho():
		return None
	if khoa:
		r = frappe.db.sql("select `%s` from `tabSales Invoice` where name=%%s for update" % O_CHO, (si,))
		return r[0][0] if r else None
	return frappe.db.get_value(SI, si, O_CHO)


def _doc_cho(si, khoa=False):
	"""Lượt đang xử lý của tờ."""
	return doc_cho(_doc_o(si, khoa))


def _dat_cho(si, gia_tri):
	frappe.db.set_value(SI, si, O_CHO, gia_tri or None, update_modified=False)


def _cho_cho_man(cho):
	"""Lượt đang xử lý, phần màn được xem (mọi quầy có quyền bán hàng)."""
	if not cho:
		return None
	return {"phien": cho.get("phien"), "quay": cho.get("quay") or "", "pt": cho.get("pt") or "", "so": flt(cho.get("so")),
		"nguoi": _ten_nguoi(cho.get("nguoi")), "luc": cho.get("luc") or ""}


def _ten_nguoi(u):
	if not u:
		return ""
	try:
		return frappe.db.get_value("User", u, "full_name") or u
	except Exception:
		return u


def _kiem_quay_ca(quay):
	if quay not in _cac_quay():
		frappe.throw("Chọn đúng điểm bán có quầy đang thu tiền.")
	if not _ca_mo(quay):
		frappe.throw("Quầy %s chưa mở ca. Mở ca ở màn Tính tiền rồi mới cà thẻ thu nợ, để tiền vào đúng ca." % quay)


def _kiem_hd_ton_tai(si):
	if not si or not frappe.db.exists(SI, si):
		frappe.throw("Không tìm thấy hoá đơn %s." % si)


@frappe.whitelist()
def xem_truoc(si=None, quay=None):
	"""Màn quầy: tờ bill, tổng, đã thu, còn nợ, các máy thẻ dùng được, lượt cà
	đang xử lý, và mọi điều đang chặn (để nút chỉ hiện khi thu được). CHỈ ĐỌC."""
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
	phieu = _phieu_va_con(si)
	phieu_doi = phieu["ma"] if phieu else ""
	con_no = flt(tom.get("con_no"))
	# Codex #780: số được cà tối đa là số nhỏ hơn giữa nợ của tờ và số PHIẾU còn
	# phải thu (cùng phép lúc giữ lượt), để khách đã chuyển theo phiếu không trả dư.
	toi_da = min(con_no, phieu["con"]) if phieu and phieu["con"] is not None else con_no
	chan = ""
	if quay and quay not in _cac_quay():
		chan = "Điểm %s không có quầy thu tiền." % quay
	elif quay and not _ca_mo(quay):
		chan = "Quầy %s chưa mở ca. Mở ca ở màn Tính tiền rồi mới cà thẻ thu nợ, để tiền vào đúng ca." % quay
	# Codex #768: mọi điều biết trước ở mức tờ (phiếu đòi nợ, pháp nhân, khách...)
	# chặn ngay ở đây, cùng một phép với lúc ghi, để màn không bao giờ bảo cà.
	loi = loi_hd(hd, tom, _cong_ty())
	if loi and con_no >= TIEN_TOI_THIEU:
		chan = chan or loi
	if not chan and not loi and phieu and toi_da < TIEN_TOI_THIEU:
		chan = loi_phieu_con(TIEN_TOI_THIEU, phieu)
	thieu_tk = [p for p in the if not thu_tien.tk_tien_thu(hd.company, p)[0]]
	if not chan and not loi and the and len(thieu_tk) == len(the):
		chan = "Máy thẻ của quầy chưa khai tài khoản tiền (%s). Báo kế toán khai ở Phương thức thanh toán." % ", ".join(the)
	elif not chan and not loi and not the:
		chan = "Chưa có hình thức cà thẻ nào bật ở quầy. Nhờ quản lý bật ở Cài đặt, Phương thức thanh toán."
	cho = _doc_cho(si)
	return {
		"si": si, "ten_khach": hd.customer_name or hd.customer or "", "ngay": str(hd.posting_date or ""),
		"tong": flt(tom.get("tong_don")), "da_thu": flt(tom.get("da_thu")), "con_no": flt(tom.get("con_no")),
		"trang_thai": tom.get("trang_thai") or "", "quay": quay, "chan": chan,
		"phieu_doi": phieu_doi,
		"phieu_con": flt(phieu["con"]) if phieu and phieu["con"] is not None else 0.0, "toi_da": toi_da,
		"pt": [{"ten": p, "nhan": _thong_tin_pt(ds_pt, p).get("nhan") or "Mã chuẩn chi trên bill cà thẻ",
			"vd": _thong_tin_pt(ds_pt, p).get("vd") or "", "lg": _thong_tin_pt(ds_pt, p).get("lg") or "",
			"chua_khai_tk": 1 if p in thieu_tk else 0} for p in the],
		"da_thu_pos": _da_thu_pos(si),
		"cho": _cho_cho_man(cho),
		"duoc_thu": 1 if (not loi and not chan and not cho) else 0,
	}


@frappe.whitelist()
def bat_dau(si=None, quay=None, pt=None, so=None, con_bao=None):
	"""Giữ MỘT lượt cà thẻ cho tờ này TRƯỚC khi màn bảo thu ngân cà. Tờ đã có
	lượt đang xử lý thì không giữ thêm, trả lượt đó về để màn chỉ xem và tra
	lại. Không giữ khoá cơ sở dữ liệu trong lúc thu ngân thao tác máy thẻ:
	khoá hàng chỉ trong lời gọi này, ghi lượt rồi commit ngay."""
	from vagabond import thu_tien

	_kiem_quyen()
	si = str(si or "").strip()
	quay = chuan_quay(quay)
	pt = str(pt or "").strip()
	_kiem_quay_ca(quay)
	_kiem_hd_ton_tai(si)
	if not _co_o_cho():
		frappe.throw("Site chưa có ô giữ lượt cà thẻ. Báo kỹ thuật chạy cập nhật (Migrate) rồi mới thu.")
	# Codex #780: tờ trong phiếu đòi nợ thì khoá PHIẾU trước tờ (cùng thứ tự
	# cong_no, cùng thu): hai bill cùng phiếu xin lượt nối nhau, bill sau thấy
	# lượt bill trước đang giữ và không được cà quá số phiếu còn.
	pd = _phieu_doi_mo(si)
	hd = _hd(si, khoa_hang=True, khoa_phieu=pd and pd.get("name"))
	if pd:
		pd = _phieu_doi_mo(si)
	o = _doc_o(si, khoa=True)
	cho = doc_cho(o)
	if cho:
		return {"ok": 0, "cho": _cho_cho_man(cho)}
	ds_pt = _ds_pt()
	tom = thu_tien.tom_tat_thu(si) or {}
	loi = loi_bat_dau(hd, tom, pt, pt_the_quay(ds_pt), so, con_bao, _cong_ty(), _phieu_va_con(si, pd) if pd else None)
	if loi:
		frappe.throw(loi)
	if not thu_tien.tk_tien_thu(hd.company, pt)[0]:
		frappe.throw(thu_tien.loi_chua_khai_tk(pt))
	from frappe.utils import now_datetime

	phien = frappe.generate_hash(length=12)
	_dat_cho(si, lap_cho(phien, quay, pt, so, tom.get("con_no"), frappe.session.user, now_datetime(), xong_cua(o)))
	_ghi_vet(si, "Bắt đầu cà thẻ tại quầy %s: %s %s đ" % (quay, pt, _vnd(so)))
	frappe.db.commit()
	return {"ok": 1, "cho": _cho_cho_man(_doc_cho(si))}


@frappe.whitelist()
def kiem_lan_thu(si=None, ma=None, phien=None):
	"""Mất phản hồi sau khi bấm ghi: lượt `phien` với mã này đã có phiếu chưa. CHỈ
	ĐỌC. Trả {"co": 1, "pe": ...} nếu chính lượt đó đã ghi; {"co": 0, "cho": lượt
	đang giữ} nếu chưa (khi đó gửi lại xác nhận với CÙNG mã, không cà thẻ lần
	nữa); mã đã thuộc phiếu của lần cà KHÁC thì kèm "ma_khac" (không gửi lại)."""
	_kiem_quyen()
	si = str(si or "").strip()
	if not si or not frappe.has_permission(SI, "read", doc=si):
		frappe.throw("Không có quyền xem hoá đơn này.")
	p = _phieu_theo_ma(si, ma)
	o = _doc_o(si)
	if not p:
		return {"co": 0, "cho": _cho_cho_man(doc_cho(o))}
	if phien and phieu_cua_luot(o, phien) != p.name:
		return {"co": 0, "cho": _cho_cho_man(doc_cho(o)), "ma_khac": p.name}
	return {"co": 1, "pe": p.name, "so": flt(p.paid_amount), "pt": p.mode_of_payment, "da_ghi_so": 1 if p.docstatus == 1 else 0}


@frappe.whitelist()
def thu(si=None, phien=None, ma=None, may_ok=None):
	"""Ghi lượt cà thẻ đang giữ của tờ này. Quầy, máy thẻ, số lấy từ lượt máy
	chủ đã giữ, không lấy từ màn. Gọi lại cùng mã thì trả lại phiếu đã có,
	không lập thêm."""
	from vagabond import thu_tien

	_kiem_quyen()
	si = str(si or "").strip()
	ma = chuan_ma(ma)
	_kiem_hd_ton_tai(si)
	pd = _phieu_doi_mo(si)
	hd = _hd(si, khoa_hang=True, khoa_phieu=pd and pd.get("name"))
	if pd:
		# Đọc lại SAU khoá: phiếu có thể vừa thu xong hoặc bị huỷ.
		pd = _phieu_doi_mo(si)
	o = _doc_o(si, khoa=True)
	cho = doc_cho(o)
	cu = _phieu_theo_ma(si, ma) if ma else None
	if cu:
		# Bấm lại sau khi mất phản hồi: CHÍNH lượt này đã ghi phiếu đó thì trả lại.
		# Mã trùng phiếu của lần cà KHÁC (gõ nhầm mã lần trước) thì chặn, giữ lượt.
		if phieu_cua_luot(o, phien) == cu.name:
			return {"ok": 1, "da_co": 1, "pe": cu.name, "so": flt(cu.paid_amount), "pt": cu.mode_of_payment}
		frappe.throw(("Mã chuẩn chi %s đã ghi cho một lần cà khác của tờ này (phiếu thu %s). Xem lại mã trên bill "
			"máy thẻ của lần cà này rồi gõ lại; lượt cà vẫn giữ, KHÔNG cà thẻ lại.") % (ma, cu.name))
	loi = loi_dung_cho(cho, phien)
	if loi:
		frappe.throw(loi)
	quay, pt, so = cho.get("quay"), cho.get("pt"), flt(cho.get("so"))
	_kiem_quay_ca(quay)
	ds_pt = _ds_pt()
	tt_pt = _thong_tin_pt(ds_pt, pt)
	tom = thu_tien.tom_tat_thu(si) or {}
	loi = loi_thu(hd, tom, pt, pt_the_quay(ds_pt), so, cho.get("con"), ma, tt_pt.get("mau"), tt_pt.get("loi"),
		str(may_ok or "").strip() in ("1", "true", "True"), _cong_ty(), _ma_tren_hd_khac(si, pt, ma))
	if loi:
		frappe.throw(loi)
	tk = thu_tien.tk_tien_thu(hd.company, pt)[0]
	if not tk:
		frappe.throw(thu_tien.loi_chua_khai_tk(pt))
	k = khoa(si, quay, pt, ma)
	ra = thu_tien.ghi_thu_tien(si, [{"pt": pt, "so_tien": so}], nguon=nguon_cua(quay, ma),
		ghi_chu="Cà thẻ tại quầy %s, mã chuẩn chi %s." % (quay, ma))
	if not ra:
		# Lõi bỏ qua vì khoá đã có mà không thuộc lượt này (đã dò mã ở trên, sau
		# khoá): không nhận phiếu đó làm của lượt này, lượt vẫn giữ.
		cu = _phieu_theo_khoa(k)
		frappe.throw("Chưa ghi được khoản thu%s. Bấm Kiểm tra lại, KHÔNG cà thẻ lần nữa."
			% ((" (khoá trùng phiếu %s)" % cu.name) if cu else ""))
	pe = ra[0]
	_dat_cho(si, ghi_xong(o, phien, pe))
	_ghi_vet(si, "Cà thẻ tại quầy %s: %s %s đ, mã chuẩn chi %s, phiếu thu %s" % (quay, pt, _vnd(so), ma, pe))
	bao_phieu = ""
	if pd:
		# Tiền đã thu thật: lỗi trừ phiếu không được làm mất phiếu thu. Lùi riêng
		# phần phiếu, báo kế toán trừ tay.
		frappe.db.savepoint("tnq_phieu")
		try:
			bao_phieu = _tru_vao_phieu(pd["name"], si, pe, so, quay, ma)
		except Exception as e:
			from vagabond.loi_csdl import chet_giao_dich

			if chet_giao_dich(e):
				raise
			frappe.db.rollback(save_point="tnq_phieu")
			frappe.log_error(frappe.get_traceback(), "thu_no_quay: trừ vào phiếu đòi nợ")
			bao_phieu = ("Chưa trừ được vào phiếu đòi nợ %s; đã báo lỗi kỹ thuật, kế toán xem lại phiếu."
				% (pd.get("ma_phieu") or pd["name"]))
	frappe.db.commit()
	return {"ok": 1, "da_co": 0, "pe": pe, "so": so, "pt": pt, "bao_phieu": bao_phieu,
		"con_no": flt((thu_tien.tom_tat_thu(si) or {}).get("con_no"))}


def _con_phieu(ten_phieu):
	"""Số phiếu đòi nợ còn phải thu, MỘT phép với màn phiếu (đã trừ tiền SePay
	mang mã phiếu đã về mà chưa khớp). None khi đọc hỏng: không chặn theo phiếu."""
	try:
		from vagabond.cong_no import con_phai_thu_phieu

		return flt(con_phai_thu_phieu(ten_phieu))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "thu_no_quay: đọc phiếu đòi nợ còn phải thu")
		return None


def con_kha_dung(con_phieu, dang_giu):
	"""Số phiếu đòi nợ còn được cà ở quầy: số phiếu còn phải thu trừ các lượt
	cà đang giữ trên TỜ KHÁC của cùng phiếu (chưa ghi nên chưa trừ vào phiếu).
	None khi đọc phiếu hỏng. THUẦN (Codex #780)."""
	if con_phieu is None:
		return None
	return max(0.0, _so(con_phieu) - sum(_so(x) for x in (dang_giu or [])))


def _giu_tren_phieu(ten_phieu, tru_si):
	"""Số tiền các lượt cà ĐANG GIỮ trên những tờ khác cùng phiếu."""
	if not _co_o_cho():
		return []
	r = frappe.db.sql("""select si.`%s` from `tabVagabond Cong No Dong` d
		inner join `tabSales Invoice` si on si.name = d.hoa_don
		where d.parent = %%s and d.hoa_don != %%s""" % O_CHO, (ten_phieu, tru_si))
	return [c["so"] for c in (doc_cho(x[0]) for x in r) if c]


def _phieu_va_con(si, pd=None):
	"""{"ma", "con", "giu"} của phiếu đòi nợ đang giữ tờ; "con" là số còn được
	cà (đã trừ lượt đang giữ trên tờ khác cùng phiếu). None khi tờ ngoài phiếu."""
	pd = pd or _phieu_doi_mo(si)
	if not pd:
		return None
	giu = _giu_tren_phieu(pd["name"], si)
	return {"ma": pd.get("ma_phieu") or pd.get("name"), "con": con_kha_dung(_con_phieu(pd["name"]), giu),
		"giu": sum(_so(x) for x in giu)}


@frappe.whitelist()
def bo_cho(si=None, phien=None, ly_do=None):
	"""Thu ngân xác nhận máy thẻ báo KHÔNG thành công hoặc đã huỷ giao dịch:
	bỏ lượt đang giữ, không ghi gì. Ghi vết người bấm và lý do."""
	_kiem_quyen()
	si = str(si or "").strip()
	_kiem_hd_ton_tai(si)
	if ly_do not in LY_DO_BO:
		frappe.throw("Chọn đúng lý do: máy báo không thành công, hoặc đã huỷ giao dịch trên máy.")
	_hd(si, khoa_hang=True)
	o = _doc_o(si, khoa=True)
	cho = doc_cho(o)
	loi = loi_dung_cho(cho, phien)
	if loi:
		frappe.throw(loi)
	_dat_cho(si, bo_luot(o))
	_ghi_vet(si, "Bỏ lượt cà thẻ tại quầy %s (%s %s đ): %s" % (cho.get("quay"), cho.get("pt"), _vnd(cho.get("so")),
		LY_DO_BO[ly_do]))
	frappe.db.commit()
	return {"ok": 1}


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


def ung_vien_doi_soat(ds_pt, tu, den, cong_ty, tien_to="", chi_phieu=None):
	"""Ứng viên đối soát thẻ (doi_soat_vendor._ung_vien_hd) từ phiếu thu POS của
	các hình thức này, theo ngày thu, mỗi lần cà một ứng viên. Đọc đủ, không
	giới hạn số dòng. `chi_phieu`: chỉ đọc đúng các phiếu này (ca kiểm truyền
	phiếu của ca, không đọc phiếu thật)."""
	if not ds_pt:
		return []
	f = {"payment_type": "Receive", "docstatus": 1, "company": cong_ty,
		"mode_of_payment": ["in", list(ds_pt)], "posting_date": ["between", [str(tu), str(den)]],
		"reference_no": ["like", "THU:%%:%s:%%" % NGUON]}
	if chi_phieu is not None:
		if not chi_phieu:
			return []
		f["name"] = ["in", list(chi_phieu)]
	rows = frappe.get_all(PE, filters=f, fields=["name", "reference_no", "paid_amount", "posting_date"], limit_page_length=0)
	rows = [dict(r, ngay=r.get("posting_date")) for r in rows if (doc_khoa(r.reference_no) or {}).get("pt") in ds_pt]
	return ung_vien_tu_phieu(rows, tien_to)
